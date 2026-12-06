#!/usr/bin/env python3
"""Build a ranked list of likely-seller farmsteads and acreages from county tax-parcel records.

Public data (same sources as county_parcel_match.py), rural townships only:
  Rice    the county's TaxParcels service (MN class codes, deed/stated acres, sale date)
  Steele  the statewide opt-in parcels layer (coarse class names, polygon acres, NO sale dates)
Goodhue and Le Sueur publish no parcel data, so they are not covered.

A parcel is kept when ALL of these hold:
  - it is in a township (not a city)
  - it has a house: building value >= MIN_BLDG
  - it is a FARMSTEAD   Rice: class 2AHGA (house/garage/acre of an ag homestead)
                        Steele: class Agriculture
    or an ACREAGE       Rice: residential homestead class 1A / 1B;  Steele: Residential\\single Unit
                        and at least --min-acres (Rice: deed acres, else stated acres; Steele: polygon acres)
  - the owner lives there (homesteaded) -- OR the owner is an estate / trust / "et al", which are kept
    even when not homesteaded (Rice 4BB2 / 4BB1 non-homestead farmhouse and house classes count then)
  - the owner is not a business, church or government body
  - the county has a usable owner mailing address
Absentee owners (not homesteaded, not an estate/trust) are left out on purpose.

Score (higher = more likely to sell; see WEIGHTS) -- ranked separately per county, because Steele
has no sale dates to measure how long the owner has been there:
  estate / trust / et al owner, years since the last sale (Rice), farmstead, lot size
Parcels sharing one owner mailing address become one row (best score kept, parcel count noted).

Owner names become a label line + letter greeting (label_name / salutation): middle initials dropped,
trusts and 'et al' addressed to the people named ('Dennis & Karen Trcka'), a cut-off Steele spouse
('Sisler Dennis E &') -> first person only, no first name -> 'The X Family', too long for one 5160 line
-> first person only. Anything unparseable is left blank with name_review = yes.

--client-id drops the client's existing contacts and do-not-mail (see Suppression) into
<out>.suppressed.csv. --load upserts the list into contacts as stage = prospect, source = county_parcels
(DRY RUN unless --apply); print them with make_labels.py --stage prospect. The CSV contains owner names
and addresses: keep it outside the repo.
Usage:
  python3 scripts/prospect_list.py --cache-dir DIR --out prospects.csv [--county Rice] [--min-acres 5]
  python3 scripts/prospect_list.py --cache-dir DIR --out prospects.csv --client-id <uuid> --load [--apply]
"""
import argparse
import csv
import datetime
import json
import os
import re
import sys
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from county_parcel_match import fetch, name_tokens, parse_owner_address, person_match, site_keys  # noqa: E402
from clean_contacts import BUSINESS, canon_first, canon_last, clean, norm_street, title_name  # noqa: E402

TOWNSHIP = " AND ".join(["{f} IS NOT NULL", "({f} LIKE '%Township%' OR {f} LIKE '%Twp%' OR {f} LIKE '%Twn%')"])
SOURCES = {
    "Rice": {
        "url": "https://asr-arcgis01.ricecountymn.gov/arcgis/rest/services/Maps/TaxParcels/MapServer/1/query",
        "where": TOWNSHIP.format(f="CTU_NAME"), "order": "OBJECTID",
        "fields": ["OWNER_NAME", "OWNER_MORE", "OWN_ADD_L1", "OWN_ADD_L2", "OWN_ADD_L3", "OWN_ADD_L4",
                   "SiteAddrFull", "CTU_NAME", "HOMESTEAD", "USECLASS1", "USECLASS2", "USECLASS3", "USECLASS4",
                   "ACRES_DEED", "StatedArea", "StatedAreaUnit", "EMV_BLDG", "EMV_TOTAL", "SALE_DATE",
                   "COUNTY_PIN"],
    },
    "Steele": {
        "url": "https://enterprise.gisdata.mn.gov/aghost/rest/services/us_mn_state_mngeo/plan_parcels_open/FeatureServer/0/query",
        "where": "co_name='Steele' AND " + TOWNSHIP.format(f="ctu_name"), "order": "objectid",
        "fields": ["owner_name", "owner_more", "own_add_l1", "own_add_l2", "own_add_l3", "own_add_l4",
                   "anumber", "anumbersuf", "st_pre_dir", "st_pre_typ", "st_name", "st_pos_typ", "st_pos_dir",
                   "ctu_name", "homestead", "useclass1", "useclass2", "useclass3", "useclass4",
                   "acres_poly", "emv_bldg", "emv_total", "county_pin"],
    },
}
ACRES_UNIT = 109402  # Rice StatedAreaUnit code for acres
MIN_BLDG = 50000
WEIGHTS = {"estate": 40, "trust": 25, "et_al": 15,
           "owned_30y": 30, "owned_20y": 20, "owned_10y": 10, "owned_under_5y": -10,
           "farmstead": 10, "acres_20": 10, "acres_10": 5}

ENTITY = re.compile(r"\b(COMPANY|CO OP|COOP|COOPERATIVE|ASSN|ASSOC|ASSOCIATION|HOMEOWNERS|OWNERS|FARMS?|DAIRY|"
                    r"ENTERPRISES?|PROPERTIES|HOLDINGS|INVESTMENTS?|GROUP|MGT|MANAGEMENT|(?<!VON )BANK|CHURCH|"
                    r"CONGREGATION|MINISTR(Y|IES)|DIOCESE|CEMETERY|SCHOOL|DISTRICT|UNIVERS\w*|CITY OF|COUNTY|"
                    r"STATE OF|TOWNSHIP|TWP|USA|UNITED STATES|DNR|AUTHORITY|FOUNDATION)\b")
ESTATE = re.compile(r"\b(ESTATE|EST OF|DECEASED|DECD|HEIRS)\b")
TRUST = re.compile(r"\b(TRUST|TRST|TRUSTEES?|TRS|REV TR|LIV TR)\b")
ET_AL = re.compile(r"\bET ?AL\b")


def owner_kind(owner):
    """'entity' (excluded), 'estate', 'trust', 'et_al' or 'person'.
    A business suffix always means entity ('SMITH FARMS LLC', 'X REAL ESTATE TRUST LLC'); otherwise an
    estate/trust beats entity words ('SMITH FAMILY FARM TRUST'); 'REAL ESTATE' is never an estate."""
    o = re.sub(r"[.,]", " ", (owner or "").upper())
    if BUSINESS.search(o):
        return "entity"
    if ESTATE.search(o.replace("REAL ESTATE", "")):
        return "estate"
    if TRUST.search(o):
        return "trust"
    if ENTITY.search(o):
        return "entity"
    return "et_al" if ET_AL.search(o) else "person"


FILLER = re.compile(r"\b(TRUST [A-Z] OF|REVOCABLE|IRREVOCABLE|REV|LIVING|LIV|FAMILY|TRUSTS?|TRUSTEES?|TRST|TRS|"
                    r"TR|AS|BY|OF|ET ?AL|ETUX|ET UX|LIFE ESTATE|THE)\b")
SUFFIX = {"JR", "SR", "II", "III", "IV"}
LABEL_MAX = 30  # characters that fit on one Avery 5160 line


def parse_people(owner, county):
    """Owner string -> [(first, last)] in label order, or None when it has symbols/digits we can't trust.
    Rice and Steele trusts ('EUGENE & AUDREY LARSON TRUST') are first-name-first; other Steele names are
    last-name-first ('Yetzer Edward G & Rita M'). Middle initials are dropped; a person with no last name
    of their own takes the shared one; initials only ('K M OLSON') -> [('', 'OLSON')] (family name)."""
    o = re.sub(r"\bC/O\b.*|\bDTD\b.*|\bDATED\b.*|\bU/A\b.*", "", (owner or "").upper())
    last_first = county == "Steele" and not re.search(r"\bTRUST\b", o)
    o = FILLER.sub(" ", re.sub(r"[.,]", " ", o))
    parts = [p.split() for p in re.split(r"&|\bAND\b", o)]
    if any(not re.fullmatch(r"[A-Z][A-Z'-]*", t) for p in parts for t in p):
        return None
    parts = [p for p in parts if p]
    if not parts:
        return None
    people = []
    if last_first:
        last = parts[0][0]
        for p in [parts[0][1:]] + parts[1:]:
            names = [t for t in p if len(t) > 1 and t not in SUFFIX]
            if names:
                people.append((names[0], last))
        return people or [("", last)]
    shared = None
    for i, p in enumerate(parts):
        sfx = [t for t in p if t in SUFFIX]
        names = [t for t in p if len(t) > 1 and t not in SUFFIX]
        if not names:
            continue
        if len(names) >= 2:  # 'JOEL SCHNEIDER & ...' / '... SHARON CIMINO': has their own last name
            people.append((names[0], " ".join([names[-1]] + sfx)))
            if i == len(parts) - 1:
                shared = people[-1][1]
        elif i == len(parts) - 1:  # 'K M OLSON' / '& M HOLMBLAD' / '& SMITH': a lone name at the end is the surname
            shared = " ".join(names + sfx)
        else:
            people.append((names[0], None))
    people = [(f, l or shared) for f, l in people if (l or shared)]
    return people or ([("", shared)] if shared else None)


def label_name(owner, county):
    """(label_name, salutation, needs_review). 'Ryan & Margaret Flicek' / 'Ryan & Margaret'."""
    people = parse_people(owner, county)
    if not people:
        return "", "", True
    people = [(title_name(f), title_name(l)) for f, l in people]
    if not people[0][0]:
        return f"The {people[0][1]} Family", f"{people[0][1]} Family", False
    (f1, l1), rest = people[0], people[1:2]
    if not rest:
        return f"{f1} {l1}", f1, False
    f2, l2 = rest[0]
    name = f"{f1} & {f2} {l1}" if l1 == l2 else f"{f1} {l1} & {f2} {l2}"
    if len(name) > LABEL_MAX:
        return f"{f1} {l1}", f1, False
    return name, f"{f1} & {f2}", False


def to_date(ms):
    if not isinstance(ms, (int, float)):
        return None
    return datetime.date(1970, 1, 1) + datetime.timedelta(milliseconds=ms)


def normalize(county, a):
    if county == "Rice":
        acres = a.get("ACRES_DEED")
        if not acres and a.get("StatedAreaUnit") == ACRES_UNIT:
            acres = a.get("StatedArea")
        owner = " ".join(filter(None, [a.get("OWNER_NAME"), a.get("OWNER_MORE")]))
        classes = [a.get(f"USECLASS{i}") for i in range(1, 5)]
        return {"county": county, "pin": str(a.get("COUNTY_PIN") or ""), "owner": clean(owner),
                "lines": [a.get(f"OWN_ADD_L{i}") for i in range(1, 5)], "site": a.get("SiteAddrFull") or "",
                "township": a.get("CTU_NAME") or "", "homestead": (a.get("HOMESTEAD") or "") == "Yes",
                "classes": [c for c in classes if c], "acres": acres or 0, "bldg": a.get("EMV_BLDG") or 0,
                "value": a.get("EMV_TOTAL") or 0, "sale_date": to_date(a.get("SALE_DATE"))}
    num = f'{a.get("anumber") or ""}{a.get("anumbersuf") or ""}'
    site = " ".join(str(x) for x in [num, a.get("st_pre_dir"), a.get("st_pre_typ"), a.get("st_name"),
                                     a.get("st_pos_typ"), a.get("st_pos_dir")] if x)
    owner = " ".join(filter(None, [a.get("owner_name"), a.get("owner_more")])).replace("/", " ")
    classes = [a.get(f"useclass{i}") for i in range(1, 5)]
    return {"county": county, "pin": str(a.get("county_pin") or ""), "owner": clean(owner),
            "lines": [a.get(f"own_add_l{i}") for i in range(1, 5)], "site": site,
            "township": a.get("ctu_name") or "", "homestead": (a.get("homestead") or "") in ("Yes", "Fractional"),
            "classes": [c for c in classes if c], "acres": a.get("acres_poly") or 0,
            "bldg": a.get("emv_bldg") or 0, "value": a.get("emv_total") or 0, "sale_date": None}


def property_type(p, heir):
    """'farmstead', 'acreage' or None. heir = estate/trust/et al owner (non-homestead classes allowed)."""
    cls = p["classes"]
    if p["county"] == "Rice":
        farm = ("2AHGA",) + (("4BB2",) if heir else ())
        house = ("1A", "1B") + (("4BB1",) if heir else ())
    else:
        farm, house = ("Agriculture",), ("Residential\\single Unit",)
    if any(c.startswith(farm) for c in cls):
        return "farmstead"
    if any(c.startswith(house) for c in cls):
        return "acreage"
    return None


def evaluate(p, min_acres, today):
    """Return (row, None) for a prospect or (None, skip_reason)."""
    kind = owner_kind(p["owner"])
    heir = kind in ("estate", "trust", "et_al")
    if kind == "entity":
        return None, "business_or_public_owner"
    ptype = property_type(p, heir)
    if not ptype:
        return None, "not_farmstead_or_residential"
    if p["bldg"] < MIN_BLDG:
        return None, "no_house"
    if ptype == "acreage" and p["acres"] < min_acres:
        return None, "under_min_acres"
    if not p["homestead"] and not heir:
        return None, "absentee_owner"
    addr = parse_owner_address(p["lines"])
    if not addr:
        return None, "no_owner_mailing_address"

    signals = []
    if heir:
        signals.append(kind)
    years = None
    if p["sale_date"]:
        years = (today - p["sale_date"]).days // 365
        signals.append("owned_30y" if years >= 30 else "owned_20y" if years >= 20 else
                       "owned_10y" if years >= 10 else "owned_under_5y" if years < 5 else None)
    if ptype == "farmstead":
        signals.append("farmstead")
    signals.append("acres_20" if p["acres"] >= 20 else "acres_10" if p["acres"] >= 10 else None)
    signals = [s for s in signals if s]
    name, salutation, review = label_name(p["owner"], p["county"])
    return {"county": p["county"], "score": sum(WEIGHTS[s] for s in signals), "signals": " ".join(signals),
            "type": ptype, "label_name": name, "salutation": salutation, "name_review": "yes" if review else "",
            "owner_raw": p["owner"], "owner_kind": kind, "mail_street": addr["street"],
            "mail_city": addr["city"], "mail_state": addr["state"], "mail_zip": addr["zip"],
            "site_address": norm_street(p["site"]), "township": title_name(p["township"]),
            "acres": round(p["acres"], 1), "years_owned": "" if years is None else years,
            "last_sale": p["sale_date"].isoformat() if p["sale_date"] else "", "market_value": p["value"],
            "pin": p["pin"], "parcels": 1,
            # match keys for suppression (not written to the CSV)
            "_owner_tokens": name_tokens(p["owner"]), "_pins": {p["pin"]}, "_sites": {site_keys(p["site"])[0]},
            "_people": [(title_name(f), title_name(l)) for f, l in parse_people(p["owner"], p["county"]) or [] if f]}, None


def dedupe(rows):
    """One row per owner mailing address; keep the best-scoring parcel, count the rest."""
    best = {}
    for r in rows:
        key = (r["county"], re.sub(r"[^a-z0-9]", "", r["mail_street"].lower()), r["mail_zip"])
        if key not in best:
            best[key] = r
            continue
        keep, other = (r, best[key]) if r["score"] > best[key]["score"] else (best[key], r)
        keep["parcels"] = best[key]["parcels"] + 1
        keep["acres"] = max(keep["acres"], other["acres"])
        keep["_pins"] = keep["_pins"] | other["_pins"]
        keep["_sites"] = keep["_sites"] | other["_sites"]
        best[key] = keep
    return list(best.values())


# ── suppression: the client's existing contacts ──────────────────────────────
CONTACTS = """
SELECT c.id::text, c.display_name, c.stage, c.do_not_mail, c.first_name, c.last_name,
       c.second_first_name, c.second_last_name, c.mail_street, c.mail_zip, c.metadata->>'county_pin',
       COALESCE(array_agg(t.street) FILTER (WHERE t.side = 'Buyer' AND t.deal_status = 'closed'
                                            AND t.street IS NOT NULL), '{}')
FROM contacts c LEFT JOIN contact_transactions t ON t.contact_id = c.id
WHERE c.client_id = %s AND (c.stage <> 'prospect' OR c.do_not_mail)
GROUP BY c.id
"""


NOT_A_SURNAME = {"trust", "trustee", "estate", "llc", "inc", "family"}  # bad contact rows: 'Steven & Rebecca Trust'


class Suppression:
    """Who must not get a cold prospecting letter: every past/active/sphere contact, and any contact
    (prospects included) marked do_not_mail. Matched by, in order: county parcel number, owner mailing
    address, a property they bought with the agent, or every household name on the owner record + same ZIP."""

    def __init__(self, contacts):
        self.by_pin, self.by_mail, self.by_site, self.by_last = {}, {}, {}, {}
        for cid, display, stage, dnm, f1, l1, f2, l2, street, zip_, pin, bought in contacts:
            people = [(canon_first(f), canon_last(l)) for f, l in ((f1, l1), (f2, l2)) if f and l]
            c = {"id": cid, "name": display, "reason": "do_not_mail" if dnm else stage,
                 "people": [p for p in people if p[1] not in NOT_A_SURNAME], "zip": (zip_ or "")[:5]}
            if pin:
                self.by_pin[pin] = c
            if site_keys(street)[0] and c["zip"]:  # PO boxes have no key; never match on ZIP alone
                self.by_mail[(site_keys(street)[0], c["zip"])] = c
            for s in bought:
                if site_keys(s)[0]:
                    self.by_site[site_keys(s)[0]] = c
            for p in c["people"]:
                self.by_last.setdefault(p[1], []).append(c)

    def match(self, row):
        """(contact, how) or (None, None)."""
        for pin in row["_pins"]:
            if pin in self.by_pin:
                return self.by_pin[pin], "parcel"
        key = site_keys(row["mail_street"])[0]
        c = key and self.by_mail.get((key, row["mail_zip"]))
        if c:
            return c, "mailing_address"
        for s in row["_sites"]:  # site keys carry no town, so the buyer must also be on the owner record
            c = self.by_site.get(s) if s else None
            if c and any(person_match(p, row["_owner_tokens"]) for p in c["people"]):
                return c, "bought_with_agent"
        for t in row["_owner_tokens"]:
            for c in self.by_last.get(t, []):
                # every person in the household must be on the owner record: 'James & Annette Thompson'
                # is not 'JAMES W THOMPSON' in the same (large) ZIP
                if c["zip"] == row["mail_zip"] and all(person_match(p, row["_owner_tokens"]) for p in c["people"]):
                    return c, "name_and_zip"
        return None, None


def load_suppression(client_id):
    url = os.environ.get("DATABASE_URL")
    if not url:
        sys.exit("DATABASE_URL is not set (needed for --client-id).")
    import psycopg
    with psycopg.connect(url) as conn:
        return Suppression(conn.execute(CONTACTS, (client_id,)).fetchall())


# ── load into contacts (stage = prospect) ─────────────────────────────────────
UPSERT = """
INSERT INTO contacts (client_id, display_name, first_name, last_name, second_first_name, second_last_name,
                      mail_street, mail_city, mail_state, mail_zip, address_status, address_verified_at,
                      stage, source, source_key, metadata)
VALUES (%(client_id)s, %(display_name)s, %(f1)s, %(l1)s, %(f2)s, %(l2)s, %(street)s, %(city)s, %(state)s,
        %(zip)s, 'county_record', now(), 'prospect', 'county_parcels', %(key)s, %(meta)s::jsonb)
ON CONFLICT (client_id, source, source_key) WHERE source IS NOT NULL AND source_key IS NOT NULL
DO UPDATE SET
  display_name = EXCLUDED.display_name, first_name = EXCLUDED.first_name, last_name = EXCLUDED.last_name,
  second_first_name = EXCLUDED.second_first_name, second_last_name = EXCLUDED.second_last_name,
  mail_street = CASE WHEN contacts.address_status IN ('verified', 'undeliverable') THEN contacts.mail_street ELSE EXCLUDED.mail_street END,
  mail_city   = CASE WHEN contacts.address_status IN ('verified', 'undeliverable') THEN contacts.mail_city   ELSE EXCLUDED.mail_city   END,
  mail_state  = CASE WHEN contacts.address_status IN ('verified', 'undeliverable') THEN contacts.mail_state  ELSE EXCLUDED.mail_state  END,
  mail_zip    = CASE WHEN contacts.address_status IN ('verified', 'undeliverable') THEN contacts.mail_zip    ELSE EXCLUDED.mail_zip    END,
  address_status = CASE WHEN contacts.address_status IN ('verified', 'undeliverable') THEN contacts.address_status ELSE 'county_record' END,
  review_reasons = array_remove(contacts.review_reasons, 'not_on_current_prospect_list'),
  metadata = COALESCE(contacts.metadata, '{}'::jsonb) || EXCLUDED.metadata,
  updated_at = now()
RETURNING (xmax = 0) AS inserted
"""
# stage, do_not_mail and stage_locked are never touched: an opt-out sticks, a prospect who became a client stays one
MARK_STALE = """
UPDATE contacts SET review_reasons = array_append(array_remove(review_reasons, 'not_on_current_prospect_list'),
                                                  'not_on_current_prospect_list'), updated_at = now()
WHERE client_id = %s AND source = 'county_parcels' AND metadata->>'county' = ANY(%s) AND NOT (source_key = ANY(%s))
  AND NOT ('not_on_current_prospect_list' = ANY(review_reasons))
"""


def load_prospects(client_id, rows, counties, apply):
    """Upsert prospects into contacts; prospects no longer on the list (same counties) are flagged, not deleted."""
    import psycopg
    stats, keys = Counter(), []
    today = datetime.date.today().isoformat()
    with psycopg.connect(os.environ["DATABASE_URL"]) as conn:
        for r in rows:
            if r["name_review"]:
                stats["skipped_name_review"] += 1
                continue
            key = f'{r["county"]}:{sorted(r["_pins"])[0]}'
            keys.append(key)
            people = r["_people"] + [("", "")] * 2
            meta = {"county": r["county"], "county_pin": r["pin"], "county_pins": sorted(r["_pins"]),
                    "prospect_rank": r["rank"], "prospect_score": r["score"], "prospect_signals": r["signals"],
                    "property_type": r["type"], "acres": r["acres"], "years_owned": r["years_owned"],
                    "township": r["township"], "site_address": r["site_address"], "owner_raw": r["owner_raw"],
                    "owner_kind": r["owner_kind"], "salutation": r["salutation"], "prospect_list_date": today}
            inserted = conn.execute(UPSERT, {
                "client_id": client_id, "display_name": r["label_name"], "key": key, "meta": json.dumps(meta),
                "f1": people[0][0] or None, "l1": people[0][1] or None, "f2": people[1][0] or None,
                "l2": people[1][1] or None, "street": r["mail_street"], "city": r["mail_city"],
                "state": r["mail_state"], "zip": r["mail_zip"]}).fetchone()[0]
            stats["inserted" if inserted else "updated"] += 1
        stats["flagged_not_on_current_list"] = conn.execute(MARK_STALE, (client_id, counties, keys)).rowcount
        print(("APPLIED: " if apply else "DRY RUN (rolled back): ") + str(dict(stats)))
        conn.commit() if apply else conn.rollback()


FIELDS = ["rank", "county", "score", "signals", "type", "label_name", "salutation", "name_review",
          "owner_raw", "owner_kind", "mail_street", "mail_city",
          "mail_state", "mail_zip", "site_address", "township", "acres", "years_owned", "last_sale",
          "market_value", "parcels", "pin"]
SUPPRESSED_FIELDS = FIELDS[1:] + ["suppressed_because", "matched_by", "contact_id", "contact_name"]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--cache-dir", required=True)
    ap.add_argument("--out", required=True, help="ranked CSV (contains names; keep outside the repo)")
    ap.add_argument("--county", choices=sorted(SOURCES), action="append",
                    help="limit to one county (repeatable; default: all)")
    ap.add_argument("--min-acres", type=float, default=5.0, help="minimum lot size for acreages (default 5)")
    ap.add_argument("--client-id", help="drop the client's existing contacts and do-not-mail (needs DATABASE_URL)")
    ap.add_argument("--load", action="store_true", help="also upsert the list into contacts as stage=prospect "
                                                        "(needs --client-id; dry run unless --apply)")
    ap.add_argument("--apply", action="store_true", help="with --load: write to the database")
    a = ap.parse_args()
    if a.load and not a.client_id:
        sys.exit("--load needs --client-id.")

    suppress = load_suppression(a.client_id) if a.client_id else None
    today = datetime.date.today()
    out, suppressed = [], []
    for county in a.county or SOURCES:
        parcels = [normalize(county, r) for r in fetch(county, a.cache_dir, SOURCES[county], "prospect")]
        rows, skipped = [], Counter()
        for p in parcels:
            row, reason = evaluate(p, a.min_acres, today)
            if row:
                rows.append(row)
            else:
                skipped[reason] += 1
        kept = dedupe(rows)
        if suppress:
            held, clear = [], []
            for r in kept:
                c, how = suppress.match(r)
                if c:
                    held.append({**r, "suppressed_because": c["reason"], "matched_by": how,
                                 "contact_id": c["id"], "contact_name": c["name"]})
                else:
                    clear.append(r)
            kept = clear
            suppressed += held
            print(f"  suppressed (existing contacts / do not mail): {len(held)}  "
                  f"{dict(Counter((h['suppressed_because'], h['matched_by']) for h in held))}")
        kept.sort(key=lambda r: (-r["score"], -r["acres"]))
        for i, r in enumerate(kept, 1):
            r["rank"] = i
        out += kept
        print(f"{county}: {len(parcels)} township parcels -> {len(rows)} prospect parcels -> "
              f"{len(kept)} mailing addresses  {dict(Counter(r['type'] for r in kept))}")
        print(f"  skipped: {dict(skipped.most_common())}")
        print(f"  owner kinds: {dict(Counter(r['owner_kind'] for r in kept))}  "
              f"names needing review: {sum(1 for r in kept if r['name_review'])}")

    with open(a.out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS, extrasaction="ignore")
        w.writeheader()
        w.writerows(out)
    print("prospects file:", a.out)
    if suppress:
        path = os.path.splitext(a.out)[0] + ".suppressed.csv"
        with open(path, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=SUPPRESSED_FIELDS, extrasaction="ignore")
            w.writeheader()
            w.writerows(suppressed)
        print("suppressed file:", path)
    if a.load:
        load_prospects(a.client_id, out, list(a.county or SOURCES), a.apply)


if __name__ == "__main__":
    main()

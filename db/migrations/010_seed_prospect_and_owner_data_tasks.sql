-- db/migrations/010_seed_prospect_and_owner_data_tasks.sql
-- Mission Control: two Weichert/Evan stories that came out of the 2026-11 client meeting.
--   1. Farmstead & acreage prospect lists (mailing labels for rural homeowners)
--   2. Goodhue & Le Sueur owner data (the two counties that do not publish owner names openly)
-- Idempotent: a story is only created if no story with that title exists. Evan's client_id
-- comes from obsidian/clients/evan-knutson-weichert.md; if it is not in `clients`, client_id is NULL.
-- Apply with: psql "$DATABASE_URL" -v ON_ERROR_STOP=1 -f db/migrations/010_seed_prospect_and_owner_data_tasks.sql

DO $$
DECLARE
  evan uuid := (SELECT id FROM clients WHERE id = 'ded234e3-1c78-45c3-8924-6036e1fcaf60');
  s1 uuid;
  s2 uuid;
BEGIN

-- ── Story 1: Farmstead & acreage prospect lists ────────────────────────────────
IF NOT EXISTS (SELECT 1 FROM stories WHERE title = 'Weichert — Farmstead & Acreage Prospect Lists') THEN
  INSERT INTO stories (title, description, outcome, priority, client_id, tags)
  VALUES (
    'Weichert — Farmstead & Acreage Prospect Lists',
    'Evan mails letters/flyers to rural homeowners in Rice, Steele, Goodhue and Le Sueur counties and hand-writes every address. He prefers farmsteads and acreages. Build a list of likely sellers from public county parcel data (owner name + owner mailing address + acreage/class/tenure), rank it, and print it on Avery label sheets with the existing make_labels.py. No scraping of Zillow/Realtor.com (ToS, and they do not carry owner mailing addresses).',
    'A ranked, deduped, mailable list of rural homeowners loaded as contacts.stage = prospect and a label PDF Evan can print; pilot of ~500 Rice County addresses mailed with response/return tracking',
    'medium', evan, ARRAY['weichert','evan','direct-mail','prospecting']
  ) RETURNING id INTO s1;

  INSERT INTO tasks (story_id, title, description, context, output, category, priority, status, seq, client_id, tags) VALUES
  (s1, 'Define the farmstead/acreage filter and "likely seller" signals',
   'Decide what counts as a farmstead or acreage and which signals rank a likely seller.',
   'Candidate signals from the 2026-11 meeting notes: ag/rural-residential property class, acreage above a threshold, homestead flag, long ownership (15+ years since SALE_DATE), absentee owner (owner mailing address differs from site address), age of owner if available. These are proxies, not predictions. Evan prefers farmsteads/acreages but "everything" is acceptable for a first pass. Review the definition with Evan before building the ranking.',
   'One-page spec: filter rules per county (class codes, acreage cutoff), the ranking signals and weights, and what is explicitly excluded (trusts/LLCs/estates, government, commercial)',
   'research', 'high', 'ready', 1, evan, ARRAY['prospecting']),
  (s1, 'Inventory parcel fields for the filter in each county',
   'For Rice and Steele, list which fields exist for class, acreage, homestead, sale date and owner mailing address.',
   'Known so far (docs/lessons-learned.md § Minnesota Parcel Data): Rice TaxParcels MapServer/1 has OWNER_NAME, OWN_ADD_L1..L4, SALE_DATE, HOMESTEAD; Steele is in the statewide plan_parcels_open layer with owner + owner address but no sale date; Waseca has no owner fields; Goodhue and Le Sueur are covered by the separate owner-data story. Still unknown: class/use-code and acreage field names and whether land-use codes distinguish farmsteads.',
   'Field map per county (name, type, populated %) and which filter rules each county can support',
   'research', 'high', 'ready', 2, evan, ARRAY['prospecting','county-data']),
  (s1, 'Build scripts/prospect_list.py (parcel pull -> filtered, ranked CSV)',
   'Pull parcels for Rice and Steele by the agreed filter and write a ranked CSV.',
   'Reuse the download/cache code in scripts/county_parcel_match.py (cache outside the repo, 7-day refresh). Output columns: owner name, owner mailing address (street/city/state/zip), site address, acreage, class, homestead, last sale date, tenure years, score, flags. Normalize owner formats (Rice "FIRST M LAST & FIRST LAST" vs Steele "Last/First M & First2"). Dry-run by default; client data/outputs stay outside the repo.',
   'scripts/prospect_list.py + a results CSV for Rice and Steele with counts printed (no PII in logs)',
   'dev', 'high', 'backlog', 3, evan, ARRAY['prospecting','scripts']),
  (s1, 'Clean owner names and exclude non-individual owners',
   'Turn raw owner strings into mailable names and drop owners that should not get a personal letter.',
   'Handle couples, "ESTATE OF", trusts, LLCs/farm corporations, "ETAL", suffixes (Jr/Sr), and unreadable strings. Decide the salutation fallback ("Current Resident" vs skip) for entities. Use owner MAILING address (where the tax statement goes), not the site address, so owners who live elsewhere are reached. Run the street addresses through the Census batch geocoder (scripts/zip_cleanup.py approach) for ZIPs; CASS/NCOA later if budget allows.',
   'Cleaned display_name + flags (entity, estate, trust) and an excluded-owners report with reasons',
   'dev', 'medium', 'backlog', 4, evan, ARRAY['prospecting']),
  (s1, 'Dedupe against existing contacts and suppress do-not-mail',
   'Never mail a past/active client as a cold prospect; keep a suppression list.',
   'Match prospects to contacts by owner/mailing address and by name (reuse the household matching in scripts/clean_contacts.py). Exclude contacts.do_not_mail and anyone Evan already knows personally if he marks them. Keep the matched-to-client rows out of the prospect file but report the count.',
   'Deduped prospect file + counts of removed (client, do_not_mail, duplicate owner)',
   'dev', 'medium', 'backlog', 5, evan, ARRAY['prospecting']),
  (s1, 'Load prospects into contacts and extend the label tool for them',
   'Load as stage = prospect (source = county_parcels) and print them with make_labels.py --stage prospect.',
   'Check scripts/load_contacts.py stage derivation (migration 008): it only re-derives client stages, but confirm county-sourced prospects with zero deals are left alone and set stage_locked = TRUE for safety. Store acreage/class/tenure/score in contacts.metadata and the parcel id as source_key so reloads are idempotent. Verify make_labels.py handles owner mailing addresses outside the 5 target towns and that its "address_status" filter allows county-sourced addresses (county_record).',
   'Prospect rows in Neon, a label PDF (Avery 5160) and a skipped-list with reasons',
   'dev', 'medium', 'backlog', 6, evan, ARRAY['prospecting','labels']),
  (s1, 'Confirm brokerage mailing rules and opt-out handling',
   'Check Weichert/brokerage and USPS requirements before cold mailing owners.',
   'Questions for Evan/the brokerage: required disclosures or approved templates on the letter/flyer, return address and brokerage name, whether a do-not-solicit list must be honored, and where mail-back opt-outs get recorded (contacts.do_not_mail). Print "Return Service Requested" on mailers so returned pieces carry forwarding addresses back for free. Also decide whether Norr AI handling this list makes us a list processor under any brokerage policy.',
   'Short checklist signed off by Evan, plus the exact line items to print on the mailer',
   'research', 'medium', 'backlog', 7, evan, ARRAY['prospecting','compliance']),
  (s1, 'Pilot: ~500 Rice County addresses, print and track results',
   'Run a small mailing end-to-end and measure it before scaling.',
   'Rice County first (best data). Evan prints labels at 100% on plain paper first to check alignment, mails, and logs returned mail and responses. Capture returns by address so the list improves. Price the work as a Growth add-on, not part of the Starter plan.',
   'Pilot report: pieces mailed, returns, responses, cost per piece, and a go/no-go plus pricing for the service',
   'ops', 'medium', 'backlog', 8, evan, ARRAY['prospecting','pilot']);
END IF;

-- ── Story 2: Goodhue & Le Sueur owner data ─────────────────────────────────────
IF NOT EXISTS (SELECT 1 FROM stories WHERE title = 'Goodhue & Le Sueur — County Owner Data') THEN
  INSERT INTO stories (title, description, outcome, priority, client_id, tags)
  VALUES (
    'Goodhue & Le Sueur — County Owner Data',
    'Rice and Steele counties publish owner names and owner mailing addresses openly (used by county_parcel_match.py); Goodhue and Le Sueur do not. Find a workable source for owner name + owner mailing address in those two counties so address verification and the prospect lists cover Evan''s full territory. Waseca has no owner fields either.',
    'A chosen, tested source (free county data, a data request, or a paid provider) for Goodhue and Le Sueur owner records, integrated into county_parcel_match.py and the prospect list script, with cost per record known',
    'medium', evan, ARRAY['weichert','evan','county-data']
  ) RETURNING id INTO s2;

  INSERT INTO tasks (story_id, title, description, context, output, category, priority, status, seq, client_id, tags) VALUES
  (s2, 'Size the need: how many of Evan''s households are in Goodhue / Le Sueur',
   'Count contacts, deals and prospect-eligible parcels in each county to decide how much to spend.',
   'Query contacts/contact_transactions by city and ZIP for Goodhue County (Cannon Falls, Red Wing, Zumbrota, Goodhue...) and Le Sueur County (Le Sueur, Le Center, Montgomery, Waterville, Kasota...). Include how many of the unresolved no-current-address households fall there. A small count may not justify paid data.',
   'Counts per county: households, deals, unresolved addresses; estimated prospect parcels',
   'analysis', 'high', 'ready', 1, evan, ARRAY['county-data']),
  (s2, 'Check free sources: county GIS, auditor/treasurer search, and the MN statewide compilations',
   'Look for owner names in Goodhue and Le Sueur from free public sources before paying.',
   'Known: the statewide opt-in compilation (plan_parcels_open) does not include Goodhue/Le Sueur; Rice''s owner names are withheld there and come from the county''s own service instead. Check each county''s own ArcGIS/REST parcel service or web viewer (does it expose OWNER_NAME and mailing address, and can it be queried in bulk?), the auditor/treasurer property-tax search, and whether the statewide "all counties" MnGeo compilation (which lists owner/taxpayer fields) is available under its access terms. gis.data.mn.gov is the current host (gisdata.mn.gov redirects); the first cloud session was blocked from it by the network allowlist, so run this from a normal machine.',
   'Per-county findings: where owner data exists, access method, bulk vs one-at-a-time, license/terms, update frequency',
   'research', 'high', 'ready', 2, evan, ARRAY['county-data']),
  (s2, 'Evaluate a data request to the two counties',
   'Ask Goodhue and Le Sueur directly for parcel/owner data and learn cost and format.',
   'Minnesota property ownership and tax records are generally public data, and counties can often provide a parcel/owner export on request, sometimes for a copy fee. Verify the rule and each county''s process with the auditor/assessor/GIS office; record fee, turnaround, file format, field list, and restrictions on commercial or marketing use. Norr AI is the requester on Evan''s behalf; note anything that requires a named requester or purpose statement.',
   'Per-county request outcome: cost, turnaround, format, fields, use restrictions',
   'ops', 'medium', 'backlog', 3, evan, ARRAY['county-data']),
  (s2, 'Compare paid parcel/owner providers for the two counties',
   'Price a fallback: Regrid, ATTOM, PropStream, BatchData, or a mailing-list vendor.',
   'Compare per-record or per-county cost, owner-name and owner-mailing-address coverage for Goodhue and Le Sueur, freshness, licensing for mailing use, and whether an API or CSV export fits the existing scripts. Include landrecords.us only if its source and currency are verifiable (a result from the 2026-11 research claimed owner names for Rice County but its completeness was unverified). Test with a small sample against known addresses before buying.',
   'Comparison table with cost per 1,000 records and a coverage test result, plus a recommendation',
   'research', 'medium', 'backlog', 4, evan, ARRAY['county-data','vendors']),
  (s2, 'Decide the source and integrate it',
   'Pick the source (free, request, or paid) and extend the scripts to use it.',
   'Add an adapter for Goodhue and Le Sueur to scripts/county_parcel_match.py (address verification of existing clients) and to the prospect list script from the farmstead story. Keep owner formats normalized (match on first+last tokens, not string equality), keep the downloaded data outside the repo, dry-run by default. Document the result in docs/lessons-learned.md § Minnesota Parcel Data.',
   'Goodhue and Le Sueur supported in county_parcel_match.py (strong/review tiers like Rice and Steele) with counts printed, and a lessons-learned entry',
   'dev', 'medium', 'backlog', 5, evan, ARRAY['county-data','scripts']);
END IF;

END $$;

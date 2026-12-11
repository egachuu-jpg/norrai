const { test, expect } = require('@playwright/test');

const MOCK_DATA = {
  generated_at: '2026-12-11T12:00:00.000Z',
  stories: [
    {
      id: 'story-1', title: 'Delivery OS pilot', description: 'Pilot the process', outcome: 'Recap filed to Neon',
      status: 'active', priority: 'high', tags: [],
      tasks: [
        { id: 't1', story_id: 'story-1', title: 'Pick a recorder', category: 'ops', priority: 'high', status: 'ready', seq: 1, description: 'Test the phone app', context: 'Fathom is for calls', output: null, tags: [] },
        { id: 't2', story_id: 'story-1', title: 'Review recap skill', category: 'testing', priority: 'high', status: 'review', seq: 2, description: null, context: null, output: null, tags: [] },
        { id: 't3', story_id: 'story-1', title: 'Write plan doc', category: 'dev', priority: 'medium', status: 'done', seq: 3, description: null, context: null, output: null, tags: [] },
      ],
    },
    {
      id: 'story-2', title: '<img src=x onerror="window.__xss=1"> Bad title', description: null, outcome: null,
      status: 'active', priority: 'low', tags: [],
      tasks: [
        { id: 't4', story_id: 'story-2', title: 'Backlog thing', category: 'research', priority: 'low', status: 'backlog', seq: 1, description: '<b>bold</b>', context: null, output: null, tags: [] },
      ],
    },
  ],
  standalone: [
    { id: 't5', title: 'Smoke test B&B workflow', category: 'testing', priority: 'medium', status: 'in_progress', description: null, context: null, output: null, tags: [] },
  ],
};

function mockList(page, response = MOCK_DATA, status = 200) {
  return page.route('**/webhook/mc-tasks', route =>
    route.fulfill({ status, body: JSON.stringify(response), contentType: 'application/json' })
  );
}

test.use({ viewport: { width: 375, height: 700 } });

test('loads with the right title and no console errors', async ({ page }) => {
  const errors = [];
  page.on('pageerror', e => errors.push(e.message));
  await mockList(page);
  await page.goto('/internal/mc-mobile');
  await expect(page).toHaveTitle('Mission Control (mobile) — Norr AI');
  await page.locator('.story').first().waitFor();
  expect(errors).toEqual([]);
});

test('shows stories, standalone tasks and a Needs your review section', async ({ page }) => {
  await mockList(page);
  await page.goto('/internal/mc-mobile');
  await page.locator('.story').first().waitFor();
  await expect(page.locator('.story[data-story]')).toHaveCount(2);
  await expect(page.getByText('Needs your review')).toBeVisible();
  await expect(page.locator('.needs')).toContainText('Review recap skill');
  await expect(page.getByText('Standalone tasks')).toBeVisible();
});

test('story shows done count and expands to reveal tasks', async ({ page }) => {
  await mockList(page);
  await page.goto('/internal/mc-mobile');
  const story = page.locator('.story[data-story="story-1"]');
  await story.waitFor();
  await expect(story).toContainText('1/3 done');
  await expect(story.locator('.story-body')).toBeHidden();
  await story.locator('.story-head').click();
  await expect(story.locator('.story-body')).toBeVisible();
  await expect(story).toContainText('Pick a recorder');
  await expect(story).toContainText('Recap filed to Neon');
});

test('tapping a task shows its description and context', async ({ page }) => {
  await mockList(page);
  await page.goto('/internal/mc-mobile');
  const story = page.locator('.story[data-story="story-1"]');
  await story.locator('.story-head').click();
  await story.locator('.task', { hasText: 'Pick a recorder' }).locator('.task-row').click();
  await expect(story).toContainText('Test the phone app');
  await expect(story).toContainText('Fathom is for calls');
});

test('done tasks are hidden until Show done is tapped', async ({ page }) => {
  await mockList(page);
  await page.goto('/internal/mc-mobile');
  const story = page.locator('.story[data-story="story-1"]');
  await story.locator('.story-head').click();
  await expect(story).not.toContainText('Write plan doc');
  await page.locator('#toggle-done').click();
  await expect(page.locator('.story[data-story="story-1"]')).toContainText('Write plan doc');
});

test('status chip filters tasks', async ({ page }) => {
  await mockList(page);
  await page.goto('/internal/mc-mobile');
  await page.locator('.story').first().waitFor();
  await page.locator('.chip[data-filter="backlog"]').click();
  await expect(page.locator('.chip[data-filter="backlog"]')).toHaveAttribute('aria-pressed', 'true');
  await expect(page.locator('.story[data-story]')).toHaveCount(1);
  await expect(page.locator('main')).toContainText('Backlog thing');
  await expect(page.locator('main')).not.toContainText('Pick a recorder');
});

test('search filters by task title and opens matching stories', async ({ page }) => {
  await mockList(page);
  await page.goto('/internal/mc-mobile');
  await page.locator('.story').first().waitFor();
  await page.locator('#search').fill('recorder');
  await expect(page.locator('.story[data-story]')).toHaveCount(1);
  await expect(page.locator('main')).toContainText('Pick a recorder');
});

test('HTML in titles and descriptions is rendered as text, not executed', async ({ page }) => {
  await mockList(page);
  await page.goto('/internal/mc-mobile');
  await page.locator('.story').first().waitFor();
  expect(await page.evaluate(() => window.__xss)).toBeUndefined();
  await expect(page.locator('main img')).toHaveCount(0);
  await expect(page.locator('main')).toContainText('<img src=x');
  const story = page.locator('.story[data-story="story-2"]');
  await story.locator('.story-head').click();
  await story.locator('.task-row').click();
  await expect(story).toContainText('<b>bold</b>');
  await expect(story.locator('b')).toHaveCount(0);
});

test('read-only: only the list webhook is called, with the token header', async ({ page }) => {
  const calls = [];
  page.on('request', r => { if (r.url().includes('/webhook/')) calls.push({ url: r.url(), method: r.method(), token: r.headers()['x-norr-token'] }); });
  await mockList(page);
  await page.goto('/internal/mc-mobile');
  await page.locator('.story').first().waitFor();
  await page.locator('.story-head').first().click();
  await page.locator('.task-row').first().click();
  expect(calls.length).toBeGreaterThan(0);
  for (const c of calls) {
    expect(c.url).toContain('/webhook/mc-tasks');
    expect(c.method).toBe('GET');
    expect(c.token).toBeTruthy();
  }
  const src = await (await page.request.get('/internal/mc-mobile.html')).text();
  expect(src).not.toContain('mc-mutate');
  expect(src).not.toContain('mc-dispatch');
});

test('shows an error with Retry when the webhook fails, and recovers', async ({ page }) => {
  await mockList(page, { error: 'Unauthorized' }, 401);
  await page.goto('/internal/mc-mobile');
  await expect(page.locator('#error')).toContainText('401');
  await page.unroute('**/webhook/mc-tasks');
  await mockList(page);
  await page.getByRole('button', { name: 'Retry' }).click();
  await expect(page.locator('.story').first()).toBeVisible();
});

test('refresh button reloads data', async ({ page }) => {
  let n = 0;
  await page.route('**/webhook/mc-tasks', route => { n++; route.fulfill({ status: 200, body: JSON.stringify(MOCK_DATA), contentType: 'application/json' }); });
  await page.goto('/internal/mc-mobile');
  await page.locator('.story').first().waitFor();
  const before = n;
  await page.locator('#refresh').click();
  await expect.poll(() => n).toBeGreaterThan(before);
});

test('no horizontal scroll on a 375px phone', async ({ page }) => {
  await mockList(page);
  await page.goto('/internal/mc-mobile');
  await page.locator('.story').first().waitFor();
  const overflow = await page.evaluate(() => document.documentElement.scrollWidth - document.documentElement.clientWidth);
  expect(overflow).toBeLessThanOrEqual(0);
});

test('tap targets are at least 44px tall', async ({ page }) => {
  await mockList(page);
  await page.goto('/internal/mc-mobile');
  await page.locator('.story').first().waitFor();
  for (const sel of ['#refresh', '#search', '.chip', '.story-head']) {
    const box = await page.locator(sel).first().boundingBox();
    expect(box.height, sel).toBeGreaterThanOrEqual(44);
  }
});

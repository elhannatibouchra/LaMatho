import { devices, expect, test } from '@playwright/test';

test.use({ serviceWorkers: 'block' });

async function returnThroughSettings(page) {
  const previous = page.url();
  await page.getByRole('link', { name: 'Paramètres' }).click();
  await expect(page).toHaveURL(/\/settings$/);
  await page.getByRole('button', { name: 'Retour', exact: true }).click();
  await expect(page).toHaveURL(previous);
}

test('settings returns to home, map, lesson, unfinished exercise and profile', async ({ page, baseURL }) => {
  const post = (path, data) => page.request.post('/api/v1' + path, { headers: { Origin: baseURL }, data });
  await page.goto('/');
  await returnThroughSettings(page);
  await expect((await post('/auth/guest')).ok()).toBe(true);
  for (const step of [0, 1, 2, 3]) {
    await expect((await post('/journey', step === 0 ? { step, locale: 'fr' } : { step })).ok()).toBe(true);
  }

  await test.step('world map', async () => {
    await page.goto('/map');
    await expect(page.getByRole('heading', { name: 'Choisis ton monde' })).toBeVisible();
    await returnThroughSettings(page);
    await expect(page.getByRole('heading', { name: 'Choisis ton monde' })).toBeVisible();
  });

  await test.step('lesson keeps the selected concept and stage', async () => {
    await page.goto('/course/N02?view=lesson');
    const concept = page.getByLabel('Notion', { exact: true });
    await concept.selectOption('1.1');
    const indicator = page.locator('.lesson-scene-progress > bdi');
    const first = await indicator.textContent();
    await page.getByRole('button', { name: 'Étape suivante', exact: true }).click();
    await expect(indicator).not.toHaveText(first);
    const current = await indicator.textContent();
    await returnThroughSettings(page);
    await expect(concept).toHaveValue('1.1');
    await expect(indicator).toHaveText(current);
  });

  await test.step('exercise keeps the question, answer and saved settings', async () => {
    const created = await post('/learning/sessions', { course_id: 'N02', level: 1, locale: 'fr' });
    expect(created.status()).toBe(201);
    const { session_id: session } = await created.json();
    let questionRequests = 0;
    page.on('request', request => {
      if (request.url().endsWith(`/${session}/next`)) questionRequests++;
    });
    const path = `/course/N02/play/${session}?level=1`;
    await page.goto(path);
    const answer = page.getByRole('textbox', { name: 'Ta réponse' });
    await answer.fill('123');
    const question = page.locator('.exercise-card h1');
    const prompt = await question.textContent();
    await page.getByRole('link', { name: 'Paramètres' }).click();
    await expect(answer).toBeHidden();
    await page.getByRole('checkbox', { name: 'Réduire les animations' }).check();
    // Pressing the gear a second time should keep the original return destination.
    await page.getByRole('link', { name: 'Paramètres' }).click();
    await page.getByRole('button', { name: 'Retour', exact: true }).click();
    await expect(page).toHaveURL(baseURL + path);
    await expect(question).toHaveText(prompt);
    await expect(answer).toHaveValue('123');
    await expect(page.getByRole('button', { name: 'Valider ma réponse' })).toBeEnabled();
    await expect(page.locator('html')).toHaveAttribute('data-motion', 'reduced');
    expect(questionRequests).toBe(1);
    await page.goForward();
    await expect(page.getByRole('checkbox', { name: 'Réduire les animations' })).toBeChecked();
    await page.goBack();
    await expect(answer).toHaveValue('123');
    expect(questionRequests).toBe(1);
  });

  await test.step('profile opens again at the previous scroll position', async () => {
    await page.goto('/profile');
    await expect(page.getByRole('heading', { name: 'Mon profil', exact: true })).toBeVisible();
    await page.evaluate(() => scrollTo(0, 230));
    const scroll = await page.evaluate(() => scrollY);
    expect(scroll).toBeGreaterThan(0);
    await page.getByRole('link', { name: 'Paramètres' }).dispatchEvent('click');
    await page.getByRole('button', { name: 'Retour', exact: true }).click();
    await expect(page).toHaveURL(baseURL + '/profile');
    await expect.poll(() => page.evaluate(() => scrollY)).toBe(scroll);
  });
});

for (const [device, locale, title, back, arrow] of [
  ['iPad (gen 7)', 'en', 'Settings', 'Back', 'left'],
  ['Pixel 7', 'ar', 'الإعدادات', 'رجوع', 'right'],
]) {
  test(`settings fallback and direction on ${device}`, async ({ browser, baseURL }) => {
    const context = await browser.newContext({ ...devices[device], baseURL, serviceWorkers: 'block' });
    try {
      await context.addInitScript(language => localStorage.setItem('lamatho-language', language), locale);
      const page = await context.newPage();
      await page.goto('/settings');
      await expect(page.getByRole('heading', { name: title })).toBeVisible();
      const button = page.getByRole('button', { name: back, exact: true });
      await expect(button.locator('img')).toHaveAttribute('src', new RegExp(`arrow-${arrow}`));
      await expect(page.locator('html')).toHaveAttribute('dir', locale === 'ar' ? 'rtl' : 'ltr');
      expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBeLessThanOrEqual(page.viewportSize().width);
      await button.tap();
      await expect(page).toHaveURL('/');
      await page.getByRole('link', { name: title }).tap();
      await button.tap();
      await expect(page).toHaveURL('/');
    } finally {
      await context.close();
    }
  });
}

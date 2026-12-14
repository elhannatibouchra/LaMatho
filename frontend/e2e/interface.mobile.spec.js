import { expect, test } from '@playwright/test';

test('arabe RTL, chiffres ASCII, navigation et déplacement tactile', async ({ page }, testInfo) => {
  if (testInfo.project.name === 'Chrome mobile') await page.setViewportSize({width:360,height:800});
  await page.goto('/');
  await page.getByLabel('Langue').selectOption('ar');
  await expect(page.locator('html')).toHaveAttribute('lang', 'ar');
  await expect(page.locator('html')).toHaveAttribute('dir', 'rtl');
  await expect(page.locator('body')).not.toContainText(/[٠-٩۰-۹]/);
  expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBeLessThanOrEqual(page.viewportSize().width);
  if (testInfo.project.name === 'Chrome mobile') {
    await page.screenshot({ path: '../.cache/premium-arabe-mobile.png' });
  }
  await page.getByRole('button', { name: 'وضع الضيف' }).tap();
  await expect(page.getByRole('heading', { name: 'اختر لغتك' })).toBeVisible();
  await page.getByRole('button', { name: 'العربية', exact: true }).tap();
  for (let step = 0; step < 3; step++) await page.getByRole('button', { name: 'تابع', exact: true }).tap();
  const move = page.getByRole('button', { name: 'تحرّك يمينا' });
  const portal = page.getByRole('button', { name: 'افتح البوابة' });
  for (let step = 0; step < 5 && !(await portal.isEnabled()); step++) await move.tap();
  await portal.tap();
  await page.getByRole('button', { name: 'افتح الخريطة' }).tap();
  await page.getByRole('link', { name: /جيومتريا/ }).tap();
  const stage = page.getByLabel('مشهد للاستكشاف');
  const initial = Number(await stage.getAttribute('data-player'));
  await page.getByRole('button', { name: 'تحرّك يمينا' }).tap();
  await expect.poll(async () => Number(await stage.getAttribute('data-player'))).toBeGreaterThan(initial);
  await page.getByRole('link', { name: 'افتح المهمة' }).tap();
  await expect(page.getByRole('heading', { name: 'المربع', level: 1 })).toBeVisible();
  const choices = page.locator('.course-choices');
  await expect(choices.getByRole('link', {name:'الدرس', exact:true})).toBeVisible();
  await choices.getByRole('link', {name:'التمارين', exact:true}).tap();
  await expect(page.getByRole('button', {name: /المستوى 1/})).toBeEnabled();
  await expect(page.getByRole('button', {name: /المستوى 2/})).toBeDisabled();
  await page.getByRole('link', {name: 'العودة إلى اختيار النشاط'}).tap();
  await choices.getByRole('link', {name:'الدرس', exact:true}).tap();
  const lesson = page.locator('.premium-lesson');
  await expect(lesson).toBeVisible();
  const dock = lesson.locator('.companion-trigger');
  await dock.tap();
  await expect(dock).toHaveAttribute('aria-expanded', 'true');
  await expect(lesson.locator('.premium-task')).toBeVisible();
  const panel = lesson.locator('.companion-dialogue');
  await expect(panel).toBeVisible();
  const flow = await panel.evaluate(node => ({
    position: getComputedStyle(node).position,
    overflow: getComputedStyle(node).overflowY,
    afterActivity: node.getBoundingClientRect().top >=
      node.closest('.lesson-scene-grid').querySelector('.premium-task').getBoundingClientRect().bottom,
  }));
  expect(flow).toEqual({position: 'relative', overflow: 'visible', afterActivity: true});
  await panel.getByRole('button', {name:'اشرح هذه الخطوة'}).tap();
  await expect(panel.locator('.coach-turn')).toHaveAttribute('data-coach-action', 'highlight');
  await panel.getByRole('button', {name:'أغلق نافذة الرفيق'}).tap();
  await expect(dock).toHaveAttribute('aria-expanded', 'false');
  expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBeLessThanOrEqual(page.viewportSize().width);
});

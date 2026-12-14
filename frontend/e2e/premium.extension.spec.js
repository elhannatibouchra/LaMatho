import { execFileSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';
import { expect, test } from '@playwright/test';

const courses = ['N01', 'N02', 'N03', 'N04', 'N05', 'G01', 'G02', 'G03', 'G04', 'G05', 'M01', 'M02', 'M03', 'M04', 'M05'];
const root = fileURLToPath(new URL('../../', import.meta.url));
const python = process.platform === 'win32' ? '.venv/Scripts/python.exe' : '.venv/bin/python';

for (const [course, locale, viewport, example] of [
  ['N02', 'fr', {width: 1280, height: 720}, 'Voir un exemple'],
  ['G01', 'en', {width: 820, height: 768}, 'See an example'],
  ['M01', 'ar', {width: 432, height: 768}, 'عرض مثال'],
]) {
  test(`page scroll and companion flow · ${course}`, async ({page, baseURL}, testInfo) => {
    await page.setViewportSize(viewport);
    await page.emulateMedia({reducedMotion: 'reduce'});
    const post = (path, data) => page.request.post('/api/v1' + path, {headers: {Origin: baseURL}, data});
    expect((await post('/auth/guest')).status()).toBe(201);
    for (const step of [0, 1, 2, 3]) expect((await post('/journey', step === 0 ? {step, locale} : {step})).ok()).toBe(true);
    await page.addInitScript(language => {
      localStorage.setItem('lamatho-language', language);
      const voice = {lang: {fr: 'fr-FR', en: 'en-GB', ar: 'ar-SA'}[language], name: 'Local test voice', localService: true};
      Object.defineProperty(window, 'SpeechSynthesisUtterance', {value: class { constructor(text) { this.text = text; } }});
      Object.defineProperty(window, 'speechSynthesis', {value: {getVoices: () => [voice], addEventListener() {}, removeEventListener() {},
        cancel() {}, speak(utterance) { utterance.onstart?.(); }}});
    }, locale);
    const dock = page.locator('.companion-dock');
    const trigger = dock.locator('.companion-trigger');
    const panel = dock.locator('.companion-dialogue');
    const bar = page.locator('.lesson-control-bar');
    const origin = locator => locator.evaluate(node => {
      const {left, top, width} = node.getBoundingClientRect();
      return [left, top + scrollY, width];
    });
    const assertNoOverlap = (first, second) => expect(first.evaluate((node, selector) => {
      const a = node.getBoundingClientRect();
      const b = document.querySelector(selector).getBoundingClientRect();
      return a.bottom <= b.top || b.bottom <= a.top || a.right <= b.left || b.right <= a.left;
    }, second)).resolves.toBe(true);

    async function scrollRoundTrip(requireScroll) {
      await page.evaluate(() => window.scrollTo(0, 0));
      const distance = await page.evaluate(() => document.documentElement.scrollHeight - innerHeight);
      if (!requireScroll && distance <= 1) return;
      expect(distance).toBeGreaterThan(1);
      await page.mouse.move(viewport.width / 2, viewport.height / 2);
      await page.mouse.wheel(0, distance + 300);
      await expect.poll(() => page.evaluate(() => scrollY)).toBeGreaterThanOrEqual(distance - 1);
      if (await panel.isVisible()) {
        expect(await panel.evaluate(node => node.scrollTop)).toBe(0);
        const box = await panel.boundingBox();
        await page.mouse.move(box.x + box.width / 2, Math.max(2, Math.min(viewport.height - 2, box.y + 24)));
      }
      await page.mouse.wheel(0, -distance - 300);
      await expect.poll(() => page.evaluate(() => scrollY)).toBe(0);
    }

    async function openExample(activity, selector, view) {
      await expect(activity).toBeVisible();
      await scrollRoundTrip(false);
      const original = await origin(activity);
      await trigger.click();
      await expect(panel).toHaveCSS('overflow-y', 'visible');
      await expect(panel).toHaveCSS('background-color', 'rgba(0, 0, 0, 0)');
      await expect(dock.locator('.coach-close')).toBeFocused();
      expect(await origin(activity)).toEqual(original);
      await assertNoOverlap(panel, selector);
      await dock.locator('.coach-playback button[aria-pressed="false"]').click();
      await dock.getByRole('button', {name: example, exact: true}).click();
      await expect(dock.locator('.coach-page-caption')).toBeVisible();
      const pages = dock.locator('.coach-pages');
      await expect(dock).toHaveAttribute('data-state', 'speaking');
      if (view === 'cours' || await pages.count()) {
        await expect(pages).toBeVisible();
        const counter = pages.locator('bdi');
        const start = await counter.textContent();
        await pages.locator('button').last().click();
        await expect(counter).not.toHaveText(start);
      }
      await scrollRoundTrip(viewport.width < 1024);
      expect(await page.evaluate(view => {
        const lesson = view === 'cours';
        const body = document.querySelector(lesson ? '.immersive-lesson' : '.exercise-stage');
        const art = getComputedStyle(lesson ? body : body.querySelector('.exercise-land'), lesson ? '::before' : null);
        return {
          fullHeight: Math.abs(parseFloat(art.height) - body.clientHeight) <= 1,
          unobscured: /^url\(/.test(art.backgroundImage) && art.maskImage === 'none',
          repetitions: art.backgroundRepeat,
        };
      }, view)).toEqual({fullHeight: true, unobscured: true, repetitions: 'no-repeat'});
      await assertNoOverlap(panel, selector);
      if (view === 'cours') await assertNoOverlap(bar, selector);
      expect(await origin(activity)).toEqual(original);
      await page.screenshot({path: testInfo.outputPath(`${course}-${view}.png`), fullPage: true, animations: 'disabled'});
      await dock.locator('.coach-close').press('Escape');
      await expect(panel).toBeHidden();
      await expect(trigger).toBeFocused();
      expect(await origin(activity)).toEqual(original);
      await expect.poll(() => page.evaluate(() => document.documentElement.scrollWidth - innerWidth)).toBeLessThanOrEqual(1);
    }

    await page.goto(`/course/${course}?view=lesson`, {waitUntil: 'domcontentloaded'});
    await expect(bar).toHaveCSS('position', 'static');
    const step = bar.locator('.lesson-scene-progress > bdi');
    const first = await step.textContent();
    await bar.locator('[data-control=right]').click();
    await expect(step).not.toHaveText(first);
    await openExample(page.locator('.lesson-scene-board'), '.lesson-scene-board', 'cours');
    await trigger.click();
    await bar.locator('[data-control=left]').click();
    await expect(step).toHaveText(first);
    await expect(panel).toBeVisible();
    await assertNoOverlap(bar, '.lesson-scene-board');
    await assertNoOverlap(panel, '.lesson-scene-board');

    const session = await post('/learning/sessions', {course_id: course, level: 1, locale});
    expect(session.status()).toBe(201);
    await page.goto(`/course/${course}/play/${(await session.json()).session_id}?level=1`, {waitUntil: 'domcontentloaded'});
    await openExample(page.locator('.exercise-card'), '.exercise-card', 'exercice');
  });
}

for (const [locale, example, labels] of [
  ['fr', 'Voir un exemple', /Groq|Accompagnement local|Exercice généré localement|Exercice de référence/i],
  ['en', 'See an example', /Groq|Local tutoring|Locally generated exercise|Reference exercise/i],
  ['ar', 'عرض مثال', /Groq|إرشاد محلي|تم توليد التمرين محليا|تمرين مرجعي/i],
]) {
  test(`technical source stays in the API · ${locale}`, async ({page, baseURL}) => {
    const post = (path, data) => page.request.post('/api/v1' + path, {headers: {Origin: baseURL}, data});
    expect((await post('/auth/guest')).status()).toBe(201);
    for (const step of [0, 1, 2, 3]) expect((await post('/journey', step === 0 ? {step, locale} : {step})).ok()).toBe(true);
    await page.addInitScript(lang => localStorage.setItem('lamatho-language', lang), locale);

    // The test server remains local. Only the provenance in its valid responses is simulated.
    let simulated;
    await page.route(/\/api\/v1\/courses\/[^/]+\/companion$/, async route => {
      const response = await route.fetch();
      const reply = await response.json();
      expect(reply.source).toBe('local');
      await route.fulfill({response, json: {...reply, source: simulated ? 'groq_validated' : 'local'}});
    });
    await page.route(/\/api\/v1\/learning\/sessions\/[^/]+\/next$/, async route => {
      const response = await route.fetch();
      const reply = await response.json();
      expect(reply.exercise.source).toBe('algorithmic');
      await route.fulfill({response, json: {...reply, exercise: {...reply.exercise,
        source: simulated ? 'groq_validated' : 'algorithmic'}}});
    });
    async function checkCompanion(source) {
      const dock = page.locator('.companion-dock');
      await dock.locator('.companion-trigger').click();
      await dock.locator('.coach-playback button[aria-pressed="false"]').click();
      const received = page.waitForResponse(response => response.url().endsWith('/companion') && response.ok());
      await dock.getByRole('button', {name: example, exact: true}).click();
      expect((await (await received).json()).source).toBe(source);
      await expect(dock.locator('.coach-page-caption')).toBeVisible();
      await expect(page.locator('.coach-source, .provenance')).toHaveCount(0);
      await expect(page.locator('main')).not.toContainText(labels);
      await expect.poll(() => page.evaluate(() => document.documentElement.scrollWidth - innerWidth)).toBeLessThanOrEqual(1);
    }
    for (const course of ['N02', 'G02', 'M02']) {
      for (const remote of [false, true]) {
        simulated = remote;
        await page.goto(`/course/${course}?view=lesson`);
        await checkCompanion(remote ? 'groq_validated' : 'local');
        const session = await post('/learning/sessions', {course_id: course, level: 1, locale});
        expect(session.ok()).toBe(true);
        const next = page.waitForResponse(response => response.url().endsWith('/next') && response.ok());
        await page.goto(`/course/${course}/play/${(await session.json()).session_id}?level=1`);
        expect((await (await next).json()).exercise.source).toBe(remote ? 'groq_validated' : 'algorithmic');
        await expect(page.locator('.exercise-card h1')).toBeVisible();
        await expect(page.locator('.exercise-top > *')).toHaveCount(1);
        await checkCompanion(remote ? 'groq_validated' : 'local');
      }
    }
  });
}

for (const locale of ['fr', 'en', 'ar']) {
  test(`final matrix · fifteen courses in ${locale}`, async ({page, baseURL}, testInfo) => {
    test.setTimeout(240_000);
    if (testInfo.project.name === 'Chrome mobile') await page.setViewportSize({width: 432, height: 768});
    const open = path => page.goto(path, {waitUntil: 'domcontentloaded', timeout: 25_000});
    const post = (path, data) => page.request.post('/api/v1' + path, {headers: {Origin: baseURL}, data});
    const guest = await post('/auth/guest');
    expect(guest.status()).toBe(201);
    for (const step of [0, 1, 2, 3]) expect((await post('/journey', step === 0 ? {step, locale} : {step})).ok()).toBe(true);
    await page.addInitScript(lang => localStorage.setItem('lamatho-language', lang), locale);
    for (const course of courses) {
      await test.step(`${course} · ${locale}`, async () => {
        await open(`/course/${course}`);
        await expect(page.locator('.course-choice')).toHaveCount(2);
        await page.locator('.course-choice-lesson').click();
        await expect(page.locator('.lesson-visual-frame')).toBeVisible();
        await expect(page.locator('.lesson-avatar-path [data-stop="current"]')).toHaveCount(1);
        await expect(page.locator('.lesson-avatar-path [data-stop="pending"]').first()).toBeVisible();
        await expect(page.locator('.lesson-scene-board')).toHaveCSS('background-color', 'rgba(0, 0, 0, 0)');
        await expect(page.locator('.lesson-scene-board h3')).not.toHaveCSS('background-color', 'rgba(0, 0, 0, 0)');
        await expect(page.locator('html')).toHaveAttribute('dir', locale === 'ar' ? 'rtl' : 'ltr');
        await expect(page.locator('main')).not.toContainText(/[\u0660-\u0669\u06f0-\u06f9]/);
        await expect.poll(() => page.evaluate(() => document.documentElement.scrollWidth - innerWidth)).toBeLessThanOrEqual(1);
        await open(`/course/${course}?view=exercises`);
        await expect(page.locator('.level-card')).toHaveCount(3);
        await expect(page.locator('.level-card').first()).toBeEnabled();
        await expect(page.locator('.level-card').nth(1)).toBeDisabled();
        await expect(page.locator('.level-card').nth(2)).toBeDisabled();
      });
    }
    // Access all real exercise screens without touching the regular progression or user databases.
    const db = testInfo.config.webServer?.env?.LAMATHO_DB;
    expect(db).toMatch(/^\.cache\/e2e-\d+\.sqlite3$/);
    execFileSync(python, ['-B', '-c', [
      'import sqlite3, sys',
      'with sqlite3.connect("file:" + sys.argv[1] + "?mode=rw", uri=True) as db:',
      '    db.executemany("INSERT INTO progress (user_id, course, level, mastery) VALUES (?, ?, 3, 1)", [(sys.argv[2], course) for course in sys.argv[3:]])',
    ].join('\n'), db, (await guest.json()).user_id, ...courses], {cwd: root});
    const levelLabels = {fr: 'Niveau', en: 'Level', ar: 'المستوى'};
    for (const course of courses) {
      for (const level of [1, 2, 3]) {
        await test.step(`${course} · ${locale} · level ${level}`, async () => {
          const session = await post('/learning/sessions', {course_id: course, level, locale});
          expect(session.status()).toBe(201);
          const next = page.waitForResponse(response => response.url().endsWith('/next') && response.ok());
          await open(`/course/${course}/play/${(await session.json()).session_id}?level=${level}`);
          expect((await (await next).json()).exercise).toMatchObject({level, source: 'algorithmic'});
          const card = page.locator('.exercise-card');
          await expect(card.locator('.exercise-top')).toContainText(levelLabels[locale] + ' ' + level);
          await expect(card.locator('h1')).toBeVisible();
          await expect(card).toHaveCSS('background-color', 'rgba(0, 0, 0, 0)');
          await expect(card.locator('form :is(.choice, input)').first()).toBeVisible();
          await expect(page.locator('main')).not.toContainText(/[\u0660-\u0669\u06f0-\u06f9]/);
          await expect.poll(() => page.evaluate(() => document.documentElement.scrollWidth - innerWidth)).toBeLessThanOrEqual(1);
        });
      }
    }
  });
}

for (const [course, locale, action, clicks] of [
  ['G02', 'fr', 'inspect_shape', 1], ['G03', 'en', 'inspect_shape', 1], ['G04', 'ar', 'inspect_shape', 1],
  ['G05', 'fr', 'inspect_shape', 1], ['M02', 'en', 'move_unit', 5], ['M03', 'ar', 'move_unit', 5],
  ['M04', 'fr', 'move_unit', 5], ['M05', 'en', 'fill_grid', 3],
]) {
  test(`${course} manipulates a narrated scene and opens exercises independently`, async ({page, baseURL}) => {
    const post = (path, data) => page.request.post('/api/v1' + path, {headers: {Origin: baseURL}, data});
    expect((await post('/auth/guest')).status()).toBe(201);
    for (const step of [0, 1, 2, 3]) expect((await post('/journey', step === 0 ? {step, locale} : {step})).ok()).toBe(true);
    await page.addInitScript(language => {
      localStorage.setItem('lamatho-language', language);
      window.narrated = [];
      const voice = {lang: {fr: 'fr-FR', en: 'en-GB', ar: 'ar-SA'}[language], name: 'Test voice', localService: true};
      Object.defineProperty(window, 'SpeechSynthesisUtterance', {value: class { constructor(text) { this.text = text; } }});
      Object.defineProperty(window, 'speechSynthesis', {value: {getVoices: () => [voice], addEventListener() {}, removeEventListener() {},
        cancel() {}, speak(utterance) { window.narrated.push(utterance.text); utterance.onstart?.(); setTimeout(() => utterance.onend?.(), 5); }}});
    }, locale);
    await page.goto('/course/' + course);
    await expect(page.locator('.course-choice')).toHaveCount(2);
    await page.locator('.course-choice-lesson').click();
    const scene = page.locator(`.lesson-visual-frame [data-course-model="${course}"]`);
    await expect(scene.locator('svg')).toBeVisible();
    const controls = page.locator('.lesson-control-bar');
    await controls.locator('button').nth(2).click();
    await expect.poll(() => page.evaluate(() => window.narrated.length)).toBeGreaterThan(0);
    const next = controls.locator('button').nth(1);
    await next.click();
    await expect(scene).toHaveAttribute('data-action', action);
    await expect(next).toBeDisabled();
    const original = await scene.locator('svg').innerHTML();
    for (let n = 0; n < clicks; n++) await scene.locator('.extended-controls button').first().click();
    await expect(next).toBeEnabled();
    expect(await scene.locator('svg').innerHTML()).not.toBe(original);
    await expect(page.locator('.lesson-avatar-path [data-stop="current"]')).toHaveCount(1);
    await expect.poll(() => page.evaluate(() => document.documentElement.scrollWidth - innerWidth)).toBeLessThanOrEqual(1);
    if (locale === 'ar') await expect(page.locator('html')).toHaveAttribute('dir', 'rtl');
    await page.goto('/course/' + course + '?view=exercises');
    await expect(page.locator('.level-card').first()).toBeEnabled();
    await expect(page.locator('.level-card').nth(1)).toBeDisabled();
    await page.locator('.level-card').first().click();
    await expect(page).toHaveURL(/\/play\//);
    await expect(page.locator(`[data-course-model="${course}"] svg`)).toBeVisible();
  });
}

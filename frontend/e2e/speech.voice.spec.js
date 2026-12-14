import { execFileSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';
import { expect, test } from '@playwright/test';

const root = fileURLToPath(new URL('../../', import.meta.url));
const python = process.platform === 'win32' ? '.venv/Scripts/python.exe' : '.venv/bin/python';
const answers = JSON.parse(execFileSync(python, ['-B', '-c',
  "import json; from backend.app import premium; print(json.dumps({k: premium.stable_exercise(p, 1)['answer'] for (c,k), (_,_,p) in premium.load()[1].items() if c == 'M01' and k.startswith('1')}))",
], {cwd: root, encoding: 'utf8'}));

async function speechDriver(page, {locale = 'fr', pack = null, prefixed = false, storedConsent = false, localError = '', delayCapture = false, installed = false} = {}) {
  await page.addInitScript(({locale, pack, prefixed, storedConsent, localError, delayCapture, installed}) => {
    localStorage.setItem('lamatho-language', locale);
    if (storedConsent) localStorage.setItem('lamatho-settings', JSON.stringify({remote: true}));
    const state = {calls: [], installs: [], hardware: 0, installed, engine: null};
    window.speechFixture = state;
    if (navigator.mediaDevices) navigator.mediaDevices.getUserMedia = async () => { state.hardware++; throw new Error('Unexpected hardware probe'); };
    class BrowserRecognition {
      start() {
        state.calls.push({lang: this.lang, local: this.processLocally === true});
        const error = this.processLocally && localError;
        if (error) {
          queueMicrotask(() => { this.onerror?.({error}); this.onend?.(); });
          return;
        }
        state.engine = this;
        this.onstart?.();
        if (!delayCapture) this.onaudiostart?.();
      }
      stop() { this.onend?.(); }
      abort() { this.onend?.(); }
    }
    class LocalRecognition extends BrowserRecognition {
      processLocally = false;
      static available({langs}) { return Promise.resolve(langs[0] === pack ? state.installed ? 'available' : 'downloadable' : 'unavailable'); }
      static install({langs}) {
        state.installs.push(langs[0]);
        state.installed = true;
        return Promise.resolve(true);
      }
    }
    if (localError) state.installed = true;
    const driver = pack ? LocalRecognition : BrowserRecognition;
    window.SpeechRecognition = prefixed ? undefined : driver;
    window.webkitSpeechRecognition = prefixed ? driver : undefined;
    state.say = (text, final) => {
      const engine = state.engine;
      engine.onresult({resultIndex: 1, results: [[], Object.assign([{transcript: text}], {isFinal: final})]});
      if (final) engine.onend();
    };
  }, {locale, pack, prefixed, storedConsent, localError, delayCapture, installed});
}

async function adultMode(page) {
  await page.route('**/api/v1/health', route => route.fulfill({json: {mode: 'adult_demo', status: 'ok', groq_configured: false}}));
}

function say(page, text, final = true) {
  return page.evaluate(({text, final}) => window.speechFixture.say(text, final), {text, final});
}

function calls(page) { return page.evaluate(() => window.speechFixture.calls); }

for (const [locale, lang, prompt, transcript, displayed] of [
  ['fr', 'fr-FR', 'Tester le microphone', 'quarante-deux', 'quarante-deux'],
  ['en', 'en-GB', 'Test the microphone', 'forty-two', 'forty-two'],
  ['ar', 'ar-SA', 'اختبر الميكروفون', '٤٢', '42'],
]) {
  test('settings shows a transcription in ' + locale, async ({page}) => {
    await speechDriver(page, {locale, prefixed: true, storedConsent: true});
    await adultMode(page);
    await page.goto('/settings');
    await page.getByRole('button', {name: prompt}).click();
    await expect.poll(() => calls(page)).toEqual([{lang, local: false}]);
    await say(page, transcript, false);
    await expect(page.locator('.voice-status bdi')).toHaveText(displayed);
    await say(page, transcript);
    await expect(page.locator('.voice-status bdi')).toHaveText(displayed);
    expect(await page.evaluate(() => window.speechFixture.hardware)).toBe(0);
    if (locale === 'ar') await expect(page.locator('html')).toHaveAttribute('dir', 'rtl');
  });
}

test('requires adult consent and installs a local pack on request', async ({page}) => {
  await speechDriver(page, {pack: 'fr-CA'});
  await adultMode(page);
  await page.goto('/settings');
  const microphone = page.getByRole('button', {name: 'Tester le microphone'});
  await microphone.click();
  await expect(page.getByText('Cette langue doit d’abord être installée dans le navigateur.')).toBeVisible();
  expect(await calls(page)).toEqual([]);
  await page.getByRole('checkbox', {name: /services vocaux distants/}).check();
  await page.getByRole('button', {name: 'Installer la langue locale'}).click();
  await expect(page.getByText('Tu peux tester le microphone.', {exact: true})).toBeVisible();
  await microphone.click();
  await expect.poll(() => calls(page)).toEqual([{lang: 'fr-CA', local: true}]);
  await say(page, 'Bonjour.');
  await expect(page.locator('.voice-status')).toContainText('Texte reconnu');
  expect(await page.evaluate(() => window.speechFixture.installs)).toEqual(['fr-CA']);
});

test('local demo ignores saved remote consent', async ({page}) => {
  await speechDriver(page, {storedConsent: true, prefixed: true});
  await page.goto('/settings');
  await page.getByRole('button', {name: 'Tester le microphone'}).click();
  await expect(page.getByText('Ce navigateur ne permet pas de vérifier la reconnaissance locale.')).toBeVisible();
  await expect(page.getByRole('checkbox', {name: /services vocaux distants/})).toHaveCount(0);
  expect(await calls(page)).toEqual([]);
});

test('tries the authorized browser service when the local engine rejects the language', async ({page}) => {
  await speechDriver(page, {localError: 'language-not-supported', pack: 'fr-FR', storedConsent: true});
  await adultMode(page);
  await page.goto('/settings');
  await page.getByRole('button', {name: 'Tester le microphone'}).click();
  await expect.poll(() => calls(page)).toEqual([{lang: 'fr-FR', local: true}, {lang: 'fr-FR', local: false}]);
  await say(page, 'Bonjour');
  await expect(page.locator('.voice-status')).toContainText('Reconnaissance distante du navigateur');
});

test('does not fall back when microphone permission is denied', async ({page}) => {
  await speechDriver(page, {localError: 'not-allowed', pack: 'fr-FR', storedConsent: true});
  await adultMode(page);
  await page.goto('/settings');
  await page.getByRole('button', {name: 'Tester le microphone'}).click();
  await expect(page.getByText(/Le microphone est bloqué/)).toBeVisible();
  expect(await calls(page)).toEqual([{lang: 'fr-FR', local: true}]);
});

test('waits for audio capture before timing out on silence', async ({page}) => {
  await speechDriver(page, {storedConsent: true, delayCapture: true});
  await adultMode(page);
  await page.clock.install();
  await page.goto('/settings');
  await page.getByRole('checkbox', {name: /services vocaux distants/}).waitFor();
  await page.getByRole('button', {name: 'Tester le microphone'}).click();
  await page.clock.runFor(13000);
  await expect(page.getByRole('button', {name: 'Arrêter l’écoute'})).toBeVisible();
  await page.evaluate(() => window.speechFixture.engine.onaudiostart());
  await expect(page.locator('.voice-status')).toContainText('Écoute en cours');
  await say(page, 'Bonjour.');
  await expect(page.locator('.voice-status bdi')).toHaveText('Bonjour.');
});

test('offers an explicit online retry after local silence with adult consent', async ({page}) => {
  await speechDriver(page, {localError: 'no-speech', pack: 'fr-FR', storedConsent: true});
  await adultMode(page);
  await page.goto('/settings');
  await page.getByRole('checkbox', {name: /services vocaux distants/}).waitFor();
  await page.getByRole('button', {name: 'Tester le microphone'}).click();
  expect(await calls(page)).toEqual([{lang: 'fr-FR', local: true}]);
  await page.getByRole('button', {name: 'Réessayer avec le service vocal distant'}).click();
  await expect.poll(() => calls(page)).toEqual([{lang: 'fr-FR', local: true}, {lang: 'fr-FR', local: false}]);
  await say(page, 'Bonjour.');
  await expect(page.locator('.voice-status')).toContainText('Reconnaissance distante du navigateur');
});

test('converts a spoken answer and sends only a confirmed companion intent', async ({page, baseURL}) => {
  await speechDriver(page, {prefixed: true, storedConsent: true});
  await adultMode(page);
  const post = (endpoint, data) => page.request.post('/api/v1' + endpoint, {headers: {Origin: baseURL}, data});
  expect((await post('/auth/guest')).status()).toBe(201);
  for (const step of [0, 1, 2, 3]) expect((await post('/journey', step === 0 ? {step, locale: 'fr'} : {step})).ok()).toBe(true);
  const preparation = await (await page.request.get('/api/v1/courses/M01/pedagogy/1')).json();
  for (const concept of preparation.required) expect((await (await post('/courses/M01/pedagogy/' + concept + '/check', {response: answers[concept]})).json()).correct).toBe(true);
  const session = await (await post('/learning/sessions', {course_id: 'M01', level: 1, locale: 'fr'})).json();
  await page.goto('/course/M01/play/' + session.session_id);
  const exercise = page.locator('.exercise-card');
  await exercise.getByRole('button', {name: 'Répondre à voix haute'}).click();
  await expect.poll(() => calls(page)).toEqual([{lang: 'fr-FR', local: false}]);
  await say(page, 'quarante-deux', false);
  await expect(exercise.getByLabel('Ta réponse')).toHaveValue('');
  await say(page, 'quarante-deux');
  await expect(exercise.getByLabel('Ta réponse')).toHaveValue('42');

  const dock = page.locator('.exercise-quest .companion-dock');
  await dock.getByRole('button', {name: 'Compagnon', exact: true}).click();
  await dock.getByRole('button', {name: 'Demander à voix haute'}).click();
  await expect.poll(() => calls(page)).toHaveLength(2);
  const spoken = 'Donne moi un indice.';
  await say(page, spoken);
  await expect(dock.locator('.voice-status bdi')).toHaveCount(0);
  await dock.getByRole('button', {name: 'Sous-titres'}).click();
  await expect(dock.locator('.voice-status bdi')).toHaveText(spoken);
  await expect(dock.locator('.coach-turn')).toHaveCount(0);
  const sent = page.waitForRequest(request => request.method() === 'POST' && request.url().endsWith('/courses/M01/companion'));
  await dock.getByRole('button', {name: /Confirmer/}).click();
  expect((await sent).postDataJSON()).toMatchObject({intent: 'hint', locale: 'fr'});
  expect((await sent).postData()).not.toContain(spoken);
  await expect(dock.locator('.coach-page-caption')).toBeVisible();
});

for (const [locale, pack, cases] of [
  ['fr', 'fr-FR', [['integer', 'Dix', '10'], ['decimal', 'Trois virgule cinq', '3,5'],
    ['integer', 'Moins cinq', '-5'], ['fraction', 'Trois quarts', '3/4'], ['measure', '10 cm', '10']]],
  ['en', 'en-GB', [['integer', 'Ten', '10'], ['decimal', 'Three point five', '3.5'],
    ['integer', 'Negative five', '-5'], ['fraction', 'Three quarters', '3/4'], ['measure', 'Ten centimeters', '10']]],
  ['ar', 'ar-MA', [['integer', 'عشرة', '10'], ['decimal', 'ثلاثة فاصلة خمسة', '3.5'],
    ['integer', 'سالب خمسة', '-5'], ['fraction', 'ثلاثة أرباع', '3/4'], ['measure', '١٠ سنتيمترات', '10']]],
]) {
  test('fills but does not submit spoken maths answers in ' + locale, async ({page, baseURL}) => {
    await speechDriver(page, {locale, pack, installed: true});
    const post = (endpoint, data) => page.request.post('/api/v1' + endpoint, {headers: {Origin: baseURL}, data});
    expect((await post('/auth/guest')).status()).toBe(201);
    for (const step of [0, 1, 2, 3]) expect((await post('/journey', step === 0 ? {step, locale} : {step})).ok()).toBe(true);
    let submitted = 0;
    let exercise;
    await page.route('**/api/v1/learning/sessions/voice-maths/attempts', route => {
      submitted++;
      return route.abort();
    });
    await page.route('**/api/v1/learning/sessions/voice-maths/next', route => {
      return route.fulfill({json: {action: 'exercise', exercise, diagnosis: null}});
    });
    for (const [type, transcript, value] of cases) {
      const conversion = type === 'measure';
      const course = conversion ? 'M01' : type === 'decimal' ? 'N05' : type === 'fraction' ? 'N04' : 'N02';
      exercise = {exercise_id: 'voice-maths-question', skill_id: 'voice-maths', level: 1, choices: [],
        question: {fr: 'Convertis 1 dm en cm.', en: 'Convert 1 dm to cm.', ar: 'حوّل 1 dm إلى cm.'},
        answer_type: conversion ? 'integer' : type, source: 'algorithmic',
        interaction: conversion ? {kind: 'length_units', amount: 1, from_unit: 'dm', to_unit: 'cm'} : null};
      await page.goto(`/course/${course}/play/voice-maths?level=1`);
      const card = page.locator('.exercise-card');
      const button = card.locator('.voice-tools button').last();
      const input = card.getByRole('textbox');
      await button.click();
      await expect.poll(() => calls(page)).toEqual([{lang: pack, local: true}]);
      await say(page, transcript, false);
      await expect(input).toHaveValue('');
      await say(page, transcript);
      await expect(input).toHaveValue(value);
      await expect(card.locator('button[type=submit]')).toBeEnabled();
      if (!conversion) continue;
      await button.click();
      await expect.poll(() => calls(page)).toHaveLength(2);
      await say(page, '10 mm');
      await expect(input).toHaveValue(value);
      await expect(card.locator('.voice-status bdi')).toHaveText('10 mm');
      await button.click();
      await expect.poll(() => calls(page)).toHaveLength(3);
      await page.evaluate(() => window.speechFixture.engine.onerror({error: 'no-speech'}));
      await expect(input).toHaveValue(value);
      await expect(button).toBeEnabled();
      await input.fill('11');
      await expect(input).toHaveValue('11');
    }
    expect(submitted).toBe(0);
  });
}

test('a wrong spoken quantity receives normal server feedback after confirmation', async ({page, baseURL}) => {
  await speechDriver(page, {locale: 'fr', pack: 'fr-FR', installed: true});
  const post = (endpoint, data) => page.request.post('/api/v1' + endpoint, {headers: {Origin: baseURL}, data});
  expect((await post('/auth/guest')).status()).toBe(201);
  for (const step of [0, 1, 2, 3]) expect((await post('/journey', step === 0 ? {step, locale: 'fr'} : {step})).ok()).toBe(true);
  const created = await post('/learning/sessions', {course_id: 'M01', level: 1, locale: 'fr'});
  expect(created.status()).toBe(201);
  const {session_id: id} = await created.json();
  const {exercise} = await (await page.request.get(`/api/v1/learning/sessions/${id}/next`)).json();
  await page.goto(`/course/M01/play/${id}?level=1`);
  await page.getByRole('button', {name: 'Répondre à voix haute'}).click();
  await expect.poll(() => calls(page)).toEqual([{lang: 'fr-FR', local: true}]);
  await say(page, `moins cinq ${exercise.interaction.to_unit}`);
  await expect(page.getByLabel('Ta réponse')).toHaveValue('-5');
  const attempt = page.waitForResponse(response => response.url().endsWith('/attempts') && response.request().method() === 'POST');
  await page.getByRole('button', {name: 'Valider ma réponse'}).click();
  const result = await attempt;
  expect(result.ok()).toBe(true);
  expect(result.request().postDataJSON().response).toBe('-5');
  expect((await result.json()).correct).toBe(false);
});

for (const [course, locale, pack, request, intent, shortcut, offTopic, redirect, ambiguous, clarification] of [
  ['N02', 'fr', 'fr-FR', 'Peux-tu expliquer cette retenue avec des mots simples ?', 'simple', 'Explique-moi plus simplement',
    'Peux-tu me donner un exemple de recette de pizza ?', 'Revenons aux maths', 'Comment ?', 'Quelle partie te pose problème'],
  ['G01', 'en', 'en-GB', 'Could I try it on my own?', 'practice', 'Give me more practice',
    'Could you show me a video game?', 'back to maths', 'How?', 'Which part is tricky'],
  ['M01', 'ar', 'ar-SA', 'ما الفكرة الأساسية التي علي تذكرها؟', 'summary', 'قدّم لي ملخصًا',
    'هل تعطيني مثالا على أغنية؟', 'لنعد إلى الرياضيات', 'كيف؟', 'أي جزء يصعب عليك'],
]) {
  test(`illustrated companion routes contextual speech in ${locale}`, async ({page, baseURL}, testInfo) => {
    await page.setViewportSize(testInfo.project.name === 'Edge' ? {width: 432, height: 768} : {width: 820, height: 1180});
    await speechDriver(page, {locale, pack, installed: true});
    await page.addInitScript(lang => {
      const voice = {lang, name: 'Local test voice', localService: true};
      Object.defineProperty(window, 'SpeechSynthesisUtterance', {value: class { constructor(text) { this.text = text; } }});
      Object.defineProperty(window, 'speechSynthesis', {value: {getVoices: () => [voice], addEventListener() {}, removeEventListener() {},
        cancel() {}, speak(utterance) { utterance.onstart?.(); setTimeout(() => utterance.onend?.(), 650); }}});
    }, pack);
    const post = (endpoint, data) => page.request.post('/api/v1' + endpoint, {headers: {Origin: baseURL}, data});
    expect((await post('/auth/guest')).status()).toBe(201);
    for (const step of [0, 1, 2, 3]) expect((await post('/journey', step === 0 ? {step, locale} : {step})).ok()).toBe(true);
    const companionRoute = new RegExp('/courses/' + course + '/companion$');
    const requests = [];
    let finishResponse;
    const holdResponse = new Promise(resolve => { finishResponse = resolve; });
    await page.route(companionRoute, async route => {
      requests.push(route.request().postDataJSON());
      const result = await route.fetch();
      expect(result.ok()).toBe(true);
      expect((await result.json()).source).toBe('local');
      await holdResponse;
      await route.fulfill({response: result});
    });
    await page.goto('/course/' + course + '?view=lesson');
    const dock = page.locator('.companion-dock');
    const trigger = dock.locator('.companion-trigger');
    await trigger.click();
    await expect(dock.locator('.coach-mic .companion-art')).toBeVisible();
    await expect(dock.locator('.companion-dialogue details')).toHaveCount(0);
    await expect(dock.locator('.voice-status')).toHaveCount(0);
    await expect(dock.locator('.companion-actions')).toBeVisible();
    await expect(dock.locator('.companion-actions button')).toHaveCount(4);
    const confirm = dock.locator('.companion-dialogue > .button.primary');
    await expect(dock.locator('.companion-actions').getByRole('button', {name: shortcut, exact: true})).toHaveCount(0);
    async function speakToCoach(phrase, count) {
      await dock.locator('.coach-mic').click();
      await expect.poll(() => calls(page)).toHaveLength(count);
      await expect(dock).toHaveAttribute('data-state', 'listening');
      await say(page, phrase);
    }
    await speakToCoach(offTopic, 1);
    await expect(dock.locator('.voice-status')).toContainText(redirect);
    await expect(dock).toHaveAttribute('data-state', 'speaking');
    await expect(confirm).toHaveCount(0);
    await speakToCoach(ambiguous, 2);
    await expect(dock.locator('.voice-status')).toContainText(clarification);
    await expect(confirm).toHaveCount(0);
    await speakToCoach(request, 3);
    await expect(confirm).toBeVisible();
    expect(requests).toEqual([]);
    await confirm.click();
    try {
      await expect(dock).toHaveAttribute('data-state', 'thinking');
    } finally {
      finishResponse();
    }
    await dock.locator('.coach-playback button[aria-pressed="false"]').click();
    await expect(dock.locator('.coach-page-caption')).toBeVisible();
    expect(requests).toEqual([{phase: 'guide', exercise_id: null, concept_id: '1.0', frame: {step: 0, completed: false}, locale, intent}]);
    expect(await calls(page)).toEqual(Array.from({length: 3}, () => ({lang: pack, local: true})));
    if (locale === 'fr') {
      await speakToCoach('Revoir les bases.', 4);
      await expect(confirm).toContainText('Revoir les bases');
      const taught = page.waitForResponse(response => companionRoute.test(response.url()) && response.ok());
      await confirm.click();
      expect((await (await taught).json()).action.kind).toBe('review_prerequisite');
      expect(requests.at(-1).intent).toBe('prerequisite');
    }
    await expect.poll(() => page.evaluate(() => document.documentElement.scrollWidth - innerWidth)).toBeLessThanOrEqual(1);
  });
}

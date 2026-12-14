import { execFileSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';
import { expect, test } from '@playwright/test';
import { onboarding } from './flows';

const root = fileURLToPath(new URL('../../', import.meta.url));
const python = process.platform === 'win32' ? '.venv/Scripts/python.exe' : '.venv/bin/python';
const values = JSON.parse(execFileSync(python, ['-c', "import json; from num2words import num2words; print(json.dumps({num2words(n, lang='fr'): n for n in range(1000)}))"], { cwd: root, encoding: 'utf8' }));
const units = { mm: 1, cm: 10, dm: 100, m: 1000, dam: 10000, hm: 100000, km: 1000000 };

function parseFrench(words) {
  const parts = words.split(/\bmille\b/).map((part) => part.trim());
  if (parts.length === 1) return values[words];
  const [head, tail] = parts;
  const thousands = head ? (values[head] ?? values[head + 's']) : 1;
  return thousands * 1000 + (tail ? values[tail] : 0);
}

async function continuePlay(page) {
  await page.getByRole('button', { name: 'Continuer', exact: true }).click();
  await expect(page.locator('.feedback')).toHaveCount(0);
}

async function enterCourse(page, world, title) {
  await page.goto('/');
  await page.getByRole('button', { name: 'Mode invité' }).click();
  await onboarding(page);
  await page.getByRole('link', { name: new RegExp(world) }).click();
  const stage = page.getByLabel('Scène à explorer');
  await expect(stage.locator('[data-course]')).toHaveCount(5);
  await expect.poll(() => stage.locator('.building-sprite, .scene-layer-art').evaluateAll((images) =>
    images.filter((image) => image.complete && image.naturalWidth > 0).length)).toBe(9);
  if (world === 'Numeria') await page.screenshot({ path: '../.cache/premium-numeria.png' });
  await stage.focus();
  await page.keyboard.down('ArrowRight');
  await expect.poll(async () => Number(await stage.getAttribute('data-camera')), { timeout: 5000 }).toBeGreaterThan(0);
  await page.keyboard.up('ArrowRight');
  const position = Number(await stage.getAttribute('data-player'));
  await page.getByRole('button', { name: 'Aller à gauche' }).click();
  await expect.poll(async () => Number(await stage.getAttribute('data-player'))).toBeLessThan(position);
  await expect(page.locator('.mission-list li').filter({ hasText: 'En préparation' })).toHaveCount(world === 'Numeria' ? 0 : 4);
  await page.locator('.mission-list li').filter({ hasText: title }).getByRole('link', { name: 'Ouvrir la mission' }).click();
  await expect(page.getByRole('heading', { name: title, level: 1 })).toBeVisible();
}

async function solveOne(page, course, wrong = false) {
  const heading = page.locator('.exercise-card h1');
  await expect(heading).toBeVisible();
  const text = await heading.innerText();
  const numbers = [...text.matchAll(/[0-9]+/g)].map((match) => Number(match[0]));
  if (text.includes('Choisis le carré')) {
    const labeled = page.locator('.figures');
    await (wrong ? labeled.getByRole('button', { name: /2 côtés longs/ }) : labeled.getByRole('button', { name: /4 côtés égaux et 4 angles droits/ })).click();
  } else {
    let answer;
    if (course === 'N01') {
      if (text.includes('«')) answer = parseFrench(text.split('« ')[1].split(' »')[0]);
      else if (text.includes('décomposition')) answer = numbers[0] - numbers.slice(1).reduce((sum, n) => sum + n, 0);
      else if (text.includes('à la position')) answer = Math.floor(numbers[0] / numbers[1]) % 10 * numbers[1];
      else if (text.includes('correspond')) answer = numbers.reduce((sum, n) => sum + n);
      else if (text.includes('petit')) answer = Math.min(...numbers);
      else if (text.includes('grand')) answer = Math.max(...numbers);
      else answer = numbers.sort((a, b) => a - b)[1];
    } else if (course === 'G01') {
      answer = text.includes('périmètre') ? 4 * numbers[0] : 4;
    } else {
      const pair = [...text.matchAll(/\b(mm|cm|dm|dam|hm|km|m)\b/g)].map((match) => match[0]);
      answer = numbers[0] * units[pair[0]] / units[pair[1]];
    }
    expect(Number.isInteger(answer)).toBe(true);
    if (await page.locator('.number-choices').count()) {
      const answers = page.locator('.number-choices .choice');
      const wanted = wrong ? numbers.find((number) => number !== answer) : answer;
      await answers.filter({ hasText: new RegExp('^' + wanted + '$') }).click();
    } else {
      await page.getByLabel('Ta réponse').fill(String(wrong ? answer + 1 : answer));
    }
  }
  await page.getByRole('button', { name: 'Valider ma réponse' }).click();
  const feedback = page.locator('.feedback');
  await expect(feedback).toContainText(wrong ? 'Tu peux essayer' : 'Bien joué !');
}

const courses = [
  ['N01', 'Numeria', 'Lire, écrire, décomposer, comparer et ordonner les nombres'],
  ['G01', 'Geometria', 'Le carré'],
  ['M01', 'Mathéoria', 'Longueurs et conversions'],
];

for (const [course, world, title] of courses) {
  test(course + ' exploration, diagnostic, remédiation et niveau validé', async ({ page }) => {
    await enterCourse(page, world, title);
    await page.getByRole('link', {name: 'Cours', exact: true}).click();
    const guideUrl = page.url();
    const guideDock = page.locator('.premium-lesson .companion-dock');
    await guideDock.getByRole('button', { name: 'Compagnon', exact: true }).press('Enter');
    const guideReply = page.waitForResponse(response => response.url().endsWith('/companion') && response.ok());
    await guideDock.getByRole('button', { name: 'Une autre explication', exact: true }).click();
    expect((await (await guideReply).json()).source).toBe('local');
    await expect(guideDock.locator('.coach-turn')).toBeVisible();
    await expect(guideDock.locator('.coach-source')).toHaveCount(0);
    await expect(page).toHaveURL(guideUrl);
    await guideDock.getByRole('button', { name: 'Fermer le compagnon' }).click();
    await page.getByRole('link', {name: 'Aller aux exercices'}).click();
    const firstNext = page.waitForResponse((response) => /\/next$/.test(response.url()) && response.ok());
    const levelOne = /^Niveau 1/;
    await page.getByRole('button', { name: levelOne }).click();
    const payload = await (await firstNext).json();
    if (course === 'G01') {
      await page.locator('.figures').getByRole('button', { name: /4 côtés égaux et 4 angles droits/ }).click();
      await page.screenshot({ path: '../.cache/premium-geometria-course.png' });
    }
    expect(payload.exercise).not.toHaveProperty('answer');
    expect(payload.exercise).not.toHaveProperty('explanation');
    expect(payload.exercise.source).toBe('algorithmic');

    const playUrl = page.url();
    const dock = page.locator('.exercise-quest .companion-dock');
    const companion = dock.getByRole('button', { name: 'Compagnon', exact: true });
    await companion.click();
    await expect(companion).toHaveAttribute('aria-expanded', 'true');
    const exerciseReply = page.waitForResponse(response => response.url().endsWith('/companion') && response.ok());
    await dock.getByRole('button', { name: 'Voir un exemple', exact: true }).click();
    expect((await (await exerciseReply).json()).source).toBe('local');
    if (course !== 'G01') await expect(dock.getByText('Exemple expliqué', { exact: true })).toBeVisible();
    await expect(dock.locator('.coach-source')).toHaveCount(0);
    await expect(page).toHaveURL(playUrl);
    await dock.getByRole('button', { name: 'Fermer le compagnon' }).click();
    await expect(companion).toHaveAttribute('aria-expanded', 'false');
    await solveOne(page, course, true);
    await page.getByRole('button', { name: 'Réessayer', exact: true }).click();
    await expect(dock).toHaveAttribute('data-expression', 'encouraging');
    await solveOne(page, course, true);
    await continuePlay(page);
    await expect(page.getByText('Cherchons ensemble')).toBeVisible();
    await expect(dock).toHaveAttribute('data-expression', 'thinking');
    await page.getByRole('button', { name: 'Je ne sais pas' }).click();
    await page.getByRole('button', { name: 'Valider ma réponse' }).click();
    await expect(page.getByText('Une autre méthode')).toBeVisible();
    await continuePlay(page);
    await solveOne(page, course);
    await expect(dock).toHaveAttribute('data-expression', 'celebrate');
    await continuePlay(page);
    await page.getByRole('link', { name: 'Retour aux exercices' }).click();

    await page.getByRole('button', { name: levelOne }).click();
    await expect(page).toHaveURL(new RegExp('/play/'));
    const session = page.url();
    await page.getByLabel('Langue').selectOption('ar');
    await expect(page.locator('html')).toHaveAttribute('dir', 'rtl');
    await expect(page.locator('.exercise-card h1')).toBeVisible();
    await expect(page.locator('.exercise-card')).not.toContainText('تم توليد التمرين محليا');
    await expect(page.locator('body')).not.toContainText(/[٠-٩۰-۹]/);
    expect(page.url()).toBe(session);
    await page.getByLabel('اللغة').selectOption('fr');
    for (let step = 0; step < 5; step++) {
      await solveOne(page, course);
      await continuePlay(page);
    }
    await expect(page.getByRole('heading', { name: 'Mission réussie !' })).toBeVisible();
    await expect(page.locator('.xp-gain')).toHaveText('+20 XP');
    await page.getByRole('link', { name: 'Retour aux exercices' }).last().click();
    await page.getByRole('button', { name: 'Défi bonus' }).click();
    await expect(page.locator('.exercise-top')).toContainText('Défi bonus');
    for (let step = 0; step < (course === 'N01' ? 3 : 2); step++) {
      await solveOne(page, course);
      await continuePlay(page);
    }
    await expect(page.getByRole('heading', { name: 'Mission réussie !' })).toBeVisible();
    await expect(page.locator('.xp-gain')).toHaveText('+35 XP');
    await expect(page.locator('.result-card .reward-list li')).toHaveCount(1);
    await page.getByRole('link', { name: 'Mon profil' }).click();
    await expect(page.locator('.reward-list li')).toHaveCount(1);
    await expect(page.locator('header .xp-pill')).toHaveText('55 XP');
  });
}

test('N02 affiche la retenue et permet des échanges successifs et un dialogue guidé', async ({page}) => {
  await page.goto('/');
  await page.getByRole('button', {name:'Mode invité'}).click();
  await onboarding(page);
  await page.goto('/course/N02?view=lesson');
  const lesson = page.locator('.premium-lesson');
  const choice = lesson.getByRole('combobox', {name:'Notion'});
  const next = lesson.getByRole('button', {name:'Étape suivante', exact:true});
  await expect(page.locator('.guide')).toHaveCount(0);
  await choice.selectOption('1.1');
  await next.click();
  await expect(next).toBeDisabled();
  await lesson.getByRole('button',{name:'Calcul', exact:true}).click();
  await expect(lesson.locator('.trace-annotation[data-column="1"]')).toHaveText('1');
  await expect(lesson.locator('.trace-result[data-column="0"]')).toHaveText('2');
  await choice.selectOption('1.3');
  await next.click();
  await lesson.getByRole('button',{name:'Faire l’échange',exact:true}).click();
  await expect(lesson.locator('.trace-annotation[data-column="1"]')).toHaveText('7');
  await expect(lesson.locator('.trace-annotation[data-column="0"]')).toHaveText('14');
  await lesson.getByRole('combobox',{name:'Choisis le niveau'}).selectOption('2');
  await choice.selectOption('2.3');
  await next.click();
  const exchange = lesson.getByRole('button',{name:'Faire l’échange',exact:true});
  await exchange.click();
  await expect(lesson.locator('.trace-annotation[data-column="1"]')).toHaveText('10');
  await expect(next).toBeDisabled();
  await exchange.click();
  await expect(lesson.locator('.trace-annotation[data-column="0"]')).toHaveText('12');
  await expect(lesson.locator('.trace-annotation[data-column="1"]')).toHaveText('9');
  await expect(next).toBeEnabled();
  await lesson.getByRole('combobox',{name:'Choisis le niveau'}).selectOption('1');
  await choice.selectOption('1.1');
  const dock = lesson.locator('.companion-dock');
  await dock.getByRole('button',{name:'Compagnon',exact:true}).click();
  await dock.getByRole('button',{name:'Apprenons ensemble'}).click();
  const answer = dock.getByLabel('Ta réponse');
  await expect(dock).toContainText('7 + 5');
  await answer.fill('1');
  await dock.getByRole('button',{name:'Valider ma réponse'}).click();
  await expect(dock).toContainText('Question 1 sur');
  await answer.fill('12');
  await dock.getByRole('button',{name:'Valider ma réponse'}).click();
  await expect(dock).toContainText('Question 2 sur');
  await expect(dock.locator('.trace-annotation[data-column="1"]')).toHaveText('1');
  await expect(lesson.getByRole('link',{name:'Aller aux exercices'})).toBeVisible();
});

test('les sept cours ont un parcours unique, des manipulations et un compagnon guidé', async ({page}) => {
  await page.goto('/');
  await page.getByRole('button', {name: 'Mode invité'}).click();
  await onboarding(page);
  const lesson = page.locator('.premium-lesson');
  const next = lesson.getByRole('button', {name: 'Étape suivante', exact: true});
  for (const course of ['N01', 'N02', 'N03', 'N04', 'N05', 'G01', 'M01']) {
    await page.goto('/course/' + course);
    if (course === 'N01') {
      await page.getByLabel('Langue').selectOption('en');
      await expect(page.getByRole('link', {name: 'Lesson', exact: true})).toBeVisible();
      await expect(page.getByRole('link', {name: 'Exercises', exact: true})).toBeVisible();
      await page.getByLabel('Language').selectOption('fr');
    }
    const lessonCard = page.getByRole('link', {name: 'Cours', exact: true});
    const exerciseCard = page.getByRole('link', {name: 'Exercices', exact: true});
    await expect(lessonCard).toBeVisible();
    await exerciseCard.click();
    await expect(lesson).toHaveCount(0);
    await expect(page.getByRole('button', {name: /^Niveau 2/})).toBeDisabled();
    await expect(page.getByRole('button', {name: /^Niveau 3/})).toBeDisabled();
    await page.getByRole('button', {name: /^Niveau 1/}).click();
    await expect(page.locator('.exercise-card')).toBeVisible();
    await page.getByRole('link', {name: 'Retour aux exercices'}).click();
    await page.getByRole('link', {name: 'Retour au choix'}).click();
    await lessonCard.click();
    await expect(lesson).toHaveCount(1);
    await expect(page.locator('.guide')).toHaveCount(0);
    const dock = lesson.locator('.companion-dock');
    await dock.getByRole('button', {name: 'Compagnon', exact: true}).click();
    await dock.getByRole('button', {name: 'Apprenons ensemble', exact: true}).click();
    await expect(dock.locator('form')).toBeVisible();
    await expect(dock.getByRole('button', {name: /^(Réécouter|Arrêter la lecture)$/})).toHaveCount(1);
    await expect(dock.locator('.coach-history, .coach-adult')).toHaveCount(0);
    await dock.getByRole('button', {name: 'Fermer le compagnon'}).click();
    if (course === 'N01') {
      await lesson.getByLabel('Notion', {exact: true}).selectOption('1.7');
      await next.click();
      await lesson.getByRole('button', {name: '131', exact: true}).click();
      await expect(next).toBeDisabled();
      for (const number of ['104', '120', '131']) await lesson.getByRole('button', {name: number, exact: true}).click();
      await expect(lesson.locator('output.model-result')).toHaveText('104 < 120 < 131');
      await next.click();
      await expect(lesson.locator('.premium-numberline')).toBeVisible();
    } else if (course === 'N03') {
      await expect(lesson.locator('.scene-group-study output')).not.toContainText('+ 0');
      await lesson.getByLabel('Choisis le niveau').selectOption('3');
      await lesson.getByLabel('Notion', {exact: true}).selectOption('3.0');
      await next.click();
      await lesson.getByRole('button', {name: '13', exact: true}).click();
      await next.click();
      await next.click();
      for (let column = 0; column < 4; column++) {
        await lesson.getByRole('button', {name: 'Calcul', exact: true}).click();
      }
      await lesson.getByRole('button', {name: 'Additionner les lignes'}).click();
      await expect(lesson.locator('.model-result')).toHaveText('24 × 13 = 312');
    } else if (course === 'N04') {
      await lesson.getByLabel('Choisis le niveau').selectOption('3');
      await lesson.getByLabel('Notion', {exact: true}).selectOption('3.0');
      await next.click();
      await lesson.getByRole('button', {name: 'Recouper la bande 1'}).click();
      await expect(next).toBeDisabled();
      await lesson.getByRole('button', {name: 'Recouper la bande 2'}).click();
      await expect(lesson.getByRole('img', {name: '10/15'})).toBeVisible();
      await expect(lesson.getByRole('img', {name: '9/15'})).toBeVisible();
    } else if (course === 'N05') {
      await lesson.getByLabel('Choisis le niveau').selectOption('2');
      await lesson.getByLabel('Notion', {exact: true}).selectOption('2.1');
      await expect(lesson.locator('.model-result')).toHaveText('4,25 + 1,36');
      await next.click();
      await lesson.getByRole('button', {name: 'Calcul', exact: true}).click();
      await expect(lesson.locator('.trace-annotation[data-column="1"]')).toHaveText('1');
    } else if (course === 'G01') {
      await lesson.getByLabel('Notion', {exact: true}).selectOption('1.1');
      await expect(lesson.locator('.scene-square-grid circle')).toHaveCount(4);
      await lesson.getByRole('button', {name: 'Repérer les éléments un à un'}).click();
      await expect(lesson.locator('.scene-square-study output')).toHaveText('Sommets repérés : 0');
      await next.click();
      await lesson.getByRole('button', {name: 'Tourner le carré'}).click();
      await expect(next).toBeEnabled();
    } else if (course === 'M01') {
      await lesson.getByLabel('Notion', {exact: true}).selectOption('1.0');
      await lesson.locator('.scene-ruler input').press('ArrowLeft');
      await expect(lesson.locator('.scene-ruler output')).toHaveText('9 mm');
      await next.click();
      await lesson.getByRole('button', {name: 'mm', exact: true}).click();
      await expect(lesson.locator('.scene-conversion')).toContainText('20 mm');
    }
  }
});

test('N02 synchronise la narration avec le regroupement et permet de la rejouer', async ({page}) => {
  await page.addInitScript(() => {
    const voice = {lang: 'fr-FR', localService: true, voiceURI: 'fictional-fr'};
    const audio = {texts: [], rates: [], paused: 0, resumed: 0, canceled: 0};
    let active;
    window.lessonAudioFixture = audio;
    Object.defineProperty(window, 'SpeechSynthesisUtterance', {value: class { constructor(text) { this.text = text; } }});
    Object.defineProperty(window, 'speechSynthesis', {value: {
      getVoices: () => [voice],
      get speaking() { return Boolean(active); },
      speak(utterance) {
        if (active) throw Error('Overlapping narration');
        active = utterance;
        audio.texts.push(utterance.text);
        audio.rates.push(utterance.rate);
        queueMicrotask(() => { if (active === utterance) utterance.onstart?.(); });
      },
      pause() { audio.paused++; },
      resume() { audio.resumed++; },
      cancel() { if (active) audio.canceled++; active = undefined; },
    }});
  });
  await page.goto('/settings');
  await expect(page.getByRole('radio', {name:'Chaleureux'})).toBeChecked();
  await page.getByRole('button', {name:'Écouter le profil Posé'}).click();
  await expect.poll(() => page.evaluate(() => window.lessonAudioFixture.rates.at(-1))).toBe(.83);
  await expect(page.getByRole('radio', {name:'Chaleureux'})).toBeChecked();
  await page.getByRole('radio', {name:'Enjoué'}).check();
  await page.goto('/');
  await page.getByRole('button', {name: 'Mode invité'}).click();
  await onboarding(page);
  await page.goto('/course/N02?view=lesson');
  const lesson = page.locator('.premium-lesson');
  await lesson.getByLabel('Notion', {exact: true}).selectOption('1.1');
  const captions = lesson.getByRole('button', {name: 'Sous-titres'});
  await expect(captions).toHaveAttribute('aria-pressed', 'false');
  await expect(lesson.locator('.lesson-captions')).toHaveCount(0);
  await expect(lesson.locator('.lesson-visual-frame p').filter({hasText: /Aligne/})).toHaveCount(0);
  await captions.click();
  await expect(lesson.locator('.lesson-captions')).toContainText('27 + 15');
  await lesson.getByRole('button', {name: 'Écouter la narration'}).click();
  await expect.poll(() => page.evaluate(() => window.lessonAudioFixture.rates.at(-1))).toBe(.99);
  await lesson.getByRole('button', {name: 'Mettre la narration en pause'}).click();
  await lesson.getByRole('button', {name: 'Reprendre la narration'}).click();
  const forward = lesson.getByRole('button', {name: 'Étape suivante', exact: true});
  await forward.click();
  await expect(forward).toBeDisabled();
  const lastSpoken = () => page.evaluate(() => window.lessonAudioFixture.texts.at(-1));
  await expect.poll(lastSpoken).toContain('3 dizaines et 12 unités');
  await expect(lesson.locator('.scene-base-ten')).toHaveAttribute('data-exchange', 'pending');
  await lesson.getByRole('button', {name: 'Calcul', exact: true}).click();
  await expect(lesson.locator('.lesson-scene-grid')).toHaveAttribute('data-success', 'true');
  await expect.poll(lastSpoken).toContain('4 dizaines et 2 unités');
  await expect(lesson.locator('.trace-annotation[data-column="1"]')).toHaveText('1');
  await lesson.getByRole('button', {name: 'Rejouer la démonstration'}).click();
  await expect.poll(lastSpoken).toContain('3 dizaines et 12 unités');
  await expect(lesson.locator('.scene-base-ten')).toHaveAttribute('data-exchange', 'pending');
  await lesson.getByRole('button', {name: 'Étape précédente', exact: true}).click();
  await expect(lesson.locator('.lesson-captions')).toContainText('27 + 15');
  const audio = await page.evaluate(() => window.lessonAudioFixture);
  expect(audio.paused).toBe(1);
  expect(audio.resumed).toBeGreaterThan(1);
  expect(audio.canceled).toBeGreaterThan(1);
});

test('le compagnon contextualise, parle, se laisse interrompre et préserve la largeur du cours', async ({page, baseURL}) => {
  await page.addInitScript(() => {
    const voice = {lang: 'fr-FR', localService: true, voiceURI: 'coach-fr'};
    const spoken = [];
    let active;
    window.coachSpeech = spoken;
    Object.defineProperty(window, 'SpeechSynthesisUtterance', {value: class { constructor(text) { this.text = text; } }});
    Object.defineProperty(window, 'speechSynthesis', {value: {
      getVoices: () => [voice], get speaking() { return Boolean(active); },
      speak(utterance) {
        if (active) throw Error('Overlapping companion narration');
        active = utterance;
        spoken.push(utterance.text);
        queueMicrotask(() => { if (active === utterance) utterance.onstart?.(); });
      },
      resume() {}, cancel() { active = undefined; },
    }});
  });
  const post = (url, data) => page.request.post('/api/v1' + url, {headers: {Origin: baseURL}, data});
  expect((await post('/auth/guest')).status()).toBe(201);
  for (const step of [0, 1, 2, 3]) expect((await post('/journey', step === 0 ? {step, locale: 'fr'} : {step})).ok()).toBe(true);
  await page.goto('/course/N02?view=lesson');
  const board = page.locator('.lesson-scene-board');
  const dock = page.locator('.lesson-scene-grid .companion-dock');
  await page.getByLabel('Notion', {exact:true}).selectOption('1.1');
  const fullWidth = (await board.boundingBox()).width;
  await dock.getByRole('button', {name:'Compagnon', exact:true}).click();
  expect((await board.boundingBox()).width).toBeCloseTo(fullWidth, 0);
  await expect(dock.locator('input, textarea, [contenteditable]')).toHaveCount(0);
  await dock.getByRole('button', {name:'Explique cette étape'}).click();
  await expect(dock.locator('.coach-turn')).toHaveAttribute('data-coach-action', 'highlight');
  await expect(dock).toHaveAttribute('data-state', 'speaking');
  const clips = () => page.evaluate(() => window.coachSpeech);
  expect((await clips())[0]).toContain('addition');
  await expect(dock.locator('.coach-caption')).toBeHidden();
  await dock.getByRole('button', {name: 'Sous-titres'}).click();
  await expect(dock.locator('.coach-caption')).toBeVisible();
  await dock.getByRole('button', {name:'Arrêter la lecture'}).click();
  await expect(dock).toHaveAttribute('data-state', 'ready');
  await dock.getByRole('button', {name:'Réécouter'}).click();
  await expect.poll(clips).toHaveLength(2);
  expect((await clips())[0]).toBe((await clips())[1]);
  const pages = dock.locator('.coach-pages');
  const segments = [(await clips())[0]];
  const advance = pages.getByRole('button', {name:'Étape suivante'});
  for (let index = 0; await advance.isEnabled(); index++) {
    expect(index).toBeLessThan(10);
    const before = (await clips()).length;
    await advance.click();
    await expect.poll(clips).toHaveLength(before + 1);
    segments.push((await clips()).at(-1));
  }
  expect(segments.join(' ')).toContain('dizaines');
  await page.screenshot({path:'../.cache/v030-4ab-companion-pc.png'});
  await dock.getByRole('button', {name:'Fermer le compagnon'}).click();
  expect((await board.boundingBox()).width).toBe(fullWidth);
  await page.getByRole('button', {name:'Étape suivante'}).click();
  await dock.getByRole('button', {name:'Compagnon', exact:true}).click();
  await dock.getByRole('button', {name:'Explique cette étape'}).click();
  await expect(dock.locator('.coach-turn')).toHaveAttribute('data-coach-action', 'recommend_manipulation');
  expect((await clips()).at(-1)).not.toBe((await clips())[0]);
});

test('réglages et PWA, cache public uniquement', async ({ page }) => {
  await page.goto('/');
  await expect(page.getByRole('heading', { name: 'LaMatho' })).toBeVisible();
  await page.screenshot({ path: '../.cache/premium-accueil.png' });
  await page.getByRole('link', { name: 'Paramètres' }).click();
  await page.getByLabel('Réduire les animations').check();
  await expect(page.locator('html')).toHaveAttribute('data-motion', 'reduced');
  await page.getByRole('button', { name: 'Écouter le profil Chaleureux', exact: true }).click();
  const cacheKeys = await page.evaluate(async () => {
    await navigator.serviceWorker.ready;
    const requests = await Promise.all((await caches.keys()).map(async (key) => (await (await caches.open(key)).keys()).map((request) => new URL(request.url).pathname)));
    return requests.flat();
  });
  expect(cacheKeys).toContain('/');
  expect(cacheKeys.some((path) => path.startsWith('/api/'))).toBe(false);
  await page.context().setOffline(true);
  await page.reload({ waitUntil: 'domcontentloaded' });
  await expect(page.getByRole('heading', { name: 'Paramètres' })).toBeVisible();
  await expect(page.getByText('Hors ligne.', { exact: false })).toBeVisible();
  const privateUnavailable = await page.evaluate(() => fetch('/api/v1/progress').then(() => false, () => true));
  expect(privateUnavailable).toBe(true);
  await page.context().setOffline(false);
  await expect(page.getByText('Hors ligne.', { exact: false })).toHaveCount(0);
});

test('inscription, reconnexion et reprise directe avec la personnalisation', async ({ page }) => {
  await page.goto('/map');
  await expect(page).toHaveURL(/\/$/);
  await page.locator('.adventure-welcome').getByRole('link', { name: 'Créer un compte' }).click();
  await page.getByLabel('Pseudonyme').fill('Cartographe42');
  await page.getByLabel('Mot de passe').fill('fictif-test-123');
  await page.getByRole('button', { name: 'Créer un compte' }).click();
  await onboarding(page);
  await page.getByRole('link', { name: 'Mon profil' }).click();
  await expect(page.getByRole('button', { name: 'Hexagone', exact: true })).toHaveAttribute('aria-pressed', 'true');
  await expect(page.getByRole('button', { name: 'Orbite', exact: true })).toHaveAttribute('aria-pressed', 'true');
  await page.getByRole('button', { name: 'Se déconnecter' }).click();
  await page.locator('.adventure-welcome').getByRole('link', { name: 'Se connecter' }).click();
  await page.getByLabel('Pseudonyme').fill('Cartographe42');
  await page.getByLabel('Mot de passe').fill('fictif-test-123');
  await page.getByRole('button', { name: 'Se connecter' }).click();
  await expect(page).toHaveURL(/\/map$/);
  await page.getByRole('link', { name: 'Mon profil' }).click();
  await expect(page.getByRole('button', { name: 'Turquoise', exact: true })).toHaveAttribute('aria-pressed', 'true');
});

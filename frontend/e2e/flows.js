import { expect } from '@playwright/test';

export async function onboarding(page) {
  await expect(page.getByRole('heading', { name: 'Choisis ta langue' })).toBeVisible();
  await page.getByRole('button', { name: 'Français', exact: true }).click();
  await page.getByRole('button', { name: 'Continuer', exact: true }).click();
  await page.getByRole('button', { name: 'Hexagone', exact: true }).click();
  await page.getByRole('button', { name: 'Turquoise', exact: true }).click();
  await page.getByRole('button', { name: 'Continuer', exact: true }).click();
  await page.getByRole('button', { name: 'Orbite', exact: true }).click();
  await page.getByRole('button', { name: 'Continuer', exact: true }).click();
  const stage = page.getByLabel('Scène à explorer');
  await expect(page.getByRole('heading', { name: 'Premiers pas à Numeria' })).toBeVisible();
  await expect(page.getByRole('button', { name: 'Ouvrir la carte' })).toBeDisabled();
  await stage.focus();
  await page.keyboard.down('ArrowRight');
  try { await expect(page.getByRole('button', { name: 'Ouvrir le portail' })).toBeEnabled({ timeout: 5000 }); }
  finally { await page.keyboard.up('ArrowRight'); }
  await page.getByRole('button', { name: 'Ouvrir le portail' }).click();
  await page.getByRole('button', { name: 'Ouvrir la carte' }).click();
  await expect(page).toHaveURL(/\/map$/);
}

export async function finishGuide(page, course) {
  const guide = page.locator('.guide');
  const next = guide.getByRole('button', { name: 'Continuer', exact: true });
  await expect(guide.getByRole('heading', { name: 'Découvre' })).toBeVisible();
  await expect(page.getByRole('button', { name: /Niveau 1/ })).toHaveCount(0);
  await next.click();
  await expect(guide.getByRole('heading', { name: 'Observe' })).toBeVisible();
  await next.click();
  await expect(next).toBeDisabled();
  for (let part = 0; part < (course === 'N01' ? 3 : 2); part++) {
    await guide.getByRole('button', { name: 'Voir l’étape suivante' }).click();
  }
  await next.click();
  await expect(next).toBeDisabled();
  if (course === 'N01') {
    for (const [label, count] of [['Centaines', 2], ['Dizaines', 1], ['Unités', 3]]) {
      for (let n = 0; n < count; n++) await guide.getByRole('button', { name: label, exact: true }).click();
    }
    await expect(guide.locator('output')).toHaveText('200 + 10 + 3 = 213');
  } else if (course === 'G01') {
    await guide.getByRole('button', { name: 'Tourner le carré' }).click();
    await guide.getByRole('button', { name: '4 côtés égaux et des angles non droits', exact: true }).click();
    await expect(next).toBeDisabled();
    await guide.getByRole('button', { name: '4 côtés égaux et 4 angles droits', exact: true }).click();
  } else {
    for (let n = 0; n < 4; n++) await guide.getByRole('button', { name: 'Ajouter 10 cm' }).click();
    await expect(guide.locator('output')).toHaveText('40 cm');
  }
  await next.click();
  const [bad, good] = { N01: ['302', '320'], G01: ['6 cm', '12 cm'], M01: ['20 m', '2 m'] }[course];
  await guide.getByRole('button', { name: bad, exact: true }).click();
  await guide.getByRole('button', { name: 'Valider ma réponse' }).click();
  await expect(guide.getByText('Presque !')).toBeVisible();
  await expect(next).toBeDisabled();
  await guide.getByRole('button', { name: good, exact: true }).click();
  await guide.getByRole('button', { name: 'Valider ma réponse' }).click();
  await next.click();
  await guide.getByRole('button', { name: 'Passer aux niveaux' }).click();
  await expect(page.getByRole('button', { name: /Niveau 1/ })).toBeEnabled();
}

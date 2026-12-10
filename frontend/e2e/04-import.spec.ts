import { expect, test } from '@playwright/test';
import { ensureLoggedIn } from './helpers';

test.beforeAll(async ({ request }) => ensureLoggedIn(request));

const RAW_COLUMNS = [
	'Survey Answer Date',
	'Cohort ID',
	'User ID',
	'User Fullname',
	'Meeting Animator',
	'Meeting Name',
	'Meeting ID',
	'Meeting Start Date',
	'Question ID',
	'Answer'
];
const csv = (columns: string[]) => Buffer.from(`${columns.join(',')}\n${columns.map(() => '1').join(',')}\n`);

test('un fichier qui n’est pas un CSV est refusé avant l’envoi', async ({ page }) => {
	await page.goto('/importer');
	await page.locator('#mc_file_fr').setInputFiles({ name: 'export.xlsx', mimeType: 'application/octet-stream', buffer: Buffer.from('x') });
	await expect(page.getByText("« export.xlsx » n'est pas un fichier .csv.")).toBeVisible();
	await expect(page.getByRole('button', { name: 'Importer et recalculer' })).toBeDisabled();
});

test('un export incomplet est refusé avec la raison', async ({ page }) => {
	await page.goto('/importer');
	await page.locator('#mc_file_en').setInputFiles({ name: 'incomplet.csv', mimeType: 'text/csv', buffer: csv(RAW_COLUMNS.slice(0, 3)) });
	await page.getByRole('button', { name: 'Importer et recalculer' }).click();
	const report = page.getByRole('alert').filter({ hasText: 'Aucun fichier valide' });
	await expect(report).toBeVisible();
	await expect(report).toContainText('colonnes manquantes');
});

test('un export Nexus valide est importé et les données recalculées', async ({ page }) => {
	await page.goto('/importer');
	await page.locator('#ta_file_fr').setInputFiles({ name: 'techaway.csv', mimeType: 'text/csv', buffer: csv(RAW_COLUMNS) });
	await expect(page.getByText('techaway.csv · 1 Ko')).toBeVisible();
	await page.getByRole('button', { name: 'Importer et recalculer' }).click();
	await expect(page.getByRole('status').filter({ hasText: '1 fichier importé' })).toBeVisible();
	await expect(page.getByRole('button', { name: 'Importer et recalculer' })).toBeDisabled();
});

test('l’envoi Slack demande une confirmation qui nomme le canal', async ({ page }) => {
	await page.goto('/slack');
	// Premier récap qui a quelque chose à publier (les récaps vides sont désactivés)
	await page.locator('button:not([disabled])', { hasText: 'Envoyer sur Slack…' }).first().click();
	const dialog = page.getByRole('dialog', { name: 'Publier ce récap sur Slack ?' });
	await expect(dialog).toContainText('#qualite-test');
	await dialog.getByRole('button', { name: 'Annuler' }).click();
	await expect(dialog).toBeHidden();
});

import { expect, test } from '@playwright/test';
import { watchConsole } from './helpers';

const PAGES = [
	['Commentaires', 'Commentaires'],
	['Classement', 'Classement'],
	['Animateurs', 'Animateurs'],
	['Masterclasses', 'Masterclasses'],
	['TechAway', 'TechAway'],
	['Récaps Slack', 'Récaps Slack'],
	['Importer des fichiers', 'Importer des fichiers'],
	['Tableau de bord', 'Tableau de bord']
] as const;

test('le menu mène à chaque page, sans erreur console', async ({ page }) => {
	const console = watchConsole(page);
	await page.goto('/');
	await expect(page.getByRole('heading', { level: 1, name: 'Tableau de bord' })).toBeVisible();
	const nav = page.getByRole('navigation', { name: 'Navigation principale' });
	for (const [link, title] of PAGES) {
		await nav.getByRole('link', { name: link, exact: true }).click();
		await expect(page.getByRole('heading', { level: 1, name: title })).toBeVisible();
		await expect(nav.getByRole('link', { name: link, exact: true })).toHaveAttribute('aria-current', 'page');
	}
	console.expectClean();
});

test('le tableau de bord montre les avis à traiter et la semaine en chiffres', async ({ page }) => {
	await page.goto('/');
	await expect(page.getByRole('heading', { name: 'À traiter cette semaine' })).toBeVisible();
	await expect(page.getByText('difficile de suivre la démonstration').first()).toBeVisible();
	await expect(page.getByText("Note d'animation moyenne")).toBeVisible();
	// Alternative accessible du graphique
	await page.getByRole('button', { name: 'Voir le tableau' }).first().click();
	await expect(page.getByRole('columnheader', { name: 'Semaine du' })).toBeVisible();
});

test('de la liste à la fiche d’un animateur, puis à une masterclass', async ({ page }) => {
	await page.goto('/animateurs');
	await page.getByLabel('Rechercher un animateur').fill('lea');
	await expect(page.getByRole('link', { name: 'camille.roux' })).toHaveCount(0);
	await page.getByRole('link', { name: 'lea.martin' }).click();
	await expect(page.getByRole('heading', { level: 1, name: 'lea.martin' })).toBeVisible();
	await expect(page.getByText("Note d'animation").first()).toBeVisible();
	await page.getByRole('link', { name: 'Analyse des tendances' }).first().click();
	await expect(page.getByRole('heading', { level: 1, name: 'Analyse des tendances' })).toBeVisible();
	await expect(page.getByText('Note de la masterclass').first()).toBeVisible();
});

test.describe('mobile', () => {
	test.use({ viewport: { width: 390, height: 844 } });

	test('le menu s’ouvre en panneau, se ferme avec Échap, sans défilement horizontal', async ({ page }) => {
		await page.goto('/classement');
		const overflow = await page.evaluate(() => document.documentElement.scrollWidth - innerWidth);
		expect(overflow).toBeLessThanOrEqual(0);
		const menu = page.getByRole('button', { name: 'Menu' });
		await menu.click();
		const sheet = page.getByRole('dialog', { name: 'Navigation' });
		await expect(sheet).toBeVisible();
		await page.keyboard.press('Escape');
		await expect(sheet).toBeHidden();
		await expect(menu).toBeFocused();
		await menu.click();
		await sheet.getByRole('link', { name: 'TechAway' }).click();
		await expect(sheet).toBeHidden();
		await expect(page.getByRole('heading', { level: 1, name: 'TechAway' })).toBeVisible();
	});
});

test('une adresse inconnue affiche la page introuvable', async ({ page }) => {
	await page.goto('/page-qui-n-existe-pas');
	await expect(page.getByRole('heading', { level: 1, name: 'Page introuvable' })).toBeVisible();
	await expect(page.getByRole('button', { name: /Recharger/ })).toHaveCount(0);
});

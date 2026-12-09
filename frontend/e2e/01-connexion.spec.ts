import AxeBuilder from '@axe-core/playwright';
import { expect, test } from '@playwright/test';
import { PASSWORD, watchConsole } from './helpers';

test('un visiteur non connecté est envoyé vers la connexion puis ramené à sa page', async ({ page }) => {
	await page.goto('/classement?min=10');
	await expect(page).toHaveURL(/\/connexion\?suite=%2Fclassement%3Fmin%3D10$/);
	await expect(page.getByRole('heading', { name: 'Se connecter' })).toBeVisible();
	const axe = await new AxeBuilder({ page }).withTags(['wcag2a', 'wcag2aa', 'wcag21aa', 'wcag22aa']).analyze();
	expect(axe.violations.map((v) => v.id)).toEqual([]);

	// Champs vides : message en français, aucun appel réseau nécessaire
	await page.getByRole('button', { name: 'Se connecter' }).click();
	await expect(page.getByRole('alert')).toHaveText("Saisissez l'adresse e-mail et le mot de passe.");

	// Mauvais mot de passe : refus de Nexus (simulé)
	await page.getByLabel('Adresse e-mail Nexus').fill('ops@example.org');
	await page.getByLabel('Mot de passe').fill('mauvais');
	await page.getByRole('button', { name: 'Se connecter' }).click();
	await expect(page.getByRole('alert')).toContainText('Identifiants');

	const console = watchConsole(page);
	await page.getByLabel('Mot de passe').fill(PASSWORD);
	await page.getByRole('button', { name: 'Se connecter' }).click();
	await expect(page).toHaveURL(/\/classement\?min=10$/);
	await expect(page.getByRole('heading', { level: 1, name: 'Classement' })).toBeVisible();
	await expect(page.getByLabel('Sessions minimum (historique)')).toHaveValue('10');
	console.expectClean();
});

test('une ancienne adresse mène à la nouvelle page', async ({ page }) => {
	await page.goto('/leaderboard');
	await expect(page).toHaveURL(/\/classement$/);
	await page.goto('/animateur/camille.roux@example.org');
	await expect(page.getByRole('heading', { level: 1, name: 'camille.roux' })).toBeVisible();
});

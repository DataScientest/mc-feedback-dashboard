import { expect, test } from '@playwright/test';
import { ensureLoggedIn } from './helpers';

test.beforeAll(async ({ request }) => ensureLoggedIn(request));

test('les filtres des commentaires passent dans l’URL et survivent au rechargement', async ({ page }) => {
	await page.goto('/commentaires');
	const four = page.getByRole('button', { name: '4 sur 5' });
	await expect(four).toHaveAttribute('aria-pressed', 'false');
	await four.click();
	await expect(four).toHaveAttribute('aria-pressed', 'true');
	await page.getByRole('button', { name: '180 j' }).click();
	await expect(page).toHaveURL(/notes=1&notes=2&notes=3&notes=4/);
	await expect(page).toHaveURL(/jours=180/);

	await page.reload();
	await expect(page.getByRole('button', { name: '4 sur 5' })).toHaveAttribute('aria-pressed', 'true');
	await expect(page.getByRole('button', { name: '180 j' })).toHaveAttribute('aria-pressed', 'true');
	await expect(page.getByText('Très clair, merci pour les exemples').first()).toBeVisible();

	await page.getByRole('button', { name: 'Réinitialiser' }).click();
	await expect(page).toHaveURL(/\/commentaires$/);
});

test('le classement interdit le même tableau des deux côtés et calcule l’écart', async ({ page }) => {
	await page.goto('/classement');
	const left = page.getByLabel('Classement de gauche');
	await expect(left.locator('option[value="anim30"]')).toBeDisabled();
	await left.selectOption('mc');
	await expect(page).toHaveURL(/gauche=mc/);
	await expect(page.getByRole('heading', { name: 'Masterclasses · historique complet' })).toBeVisible();

	await page.getByLabel('Sessions minimum (historique)').fill('1');
	await page.getByLabel('Sessions minimum (historique)').press('Enter');
	await expect(page).toHaveURL(/min=1(&|$)/);

	await left.selectOption('anim');
	await page.getByRole('switch', { name: /Actifs ces/ }).click();
	await expect(page).toHaveURL(/actifs=0/);
	// Écart historique / 30 jours : colonne présente quand les deux fenêtres sont affichées
	await expect(page.getByRole('columnheader', { name: 'Écart' }).first()).toBeVisible();
});

test('le filtre de langue s’applique et reste choisi', async ({ page }) => {
	await page.goto('/commentaires');
	const en = page.getByRole('button', { name: 'EN', exact: true });
	await en.click();
	await expect(en).toHaveAttribute('aria-pressed', 'true');
	await page.goto('/animateurs');
	await expect(page.getByRole('button', { name: 'EN', exact: true })).toHaveAttribute('aria-pressed', 'true');
	await page.getByRole('button', { name: 'Toutes', exact: true }).click();
	await expect(page.getByRole('button', { name: 'Toutes', exact: true })).toHaveAttribute('aria-pressed', 'true');
});

test('changer un filtre ne compte pas une nouvelle visite, changer de page oui', async ({ page }) => {
	const visits: string[] = [];
	page.on('request', (r) => {
		if (r.method() === 'POST' && r.url().endsWith('/api/v1/visit')) visits.push(r.postDataJSON().path);
	});
	await page.goto('/commentaires');
	await expect.poll(() => visits.length).toBe(1);
	await page.getByRole('button', { name: '90 j' }).click();
	await page.getByRole('button', { name: '4 sur 5' }).click();
	await expect(page).toHaveURL(/jours=90/);
	await page.getByRole('navigation', { name: 'Navigation principale' }).getByRole('link', { name: 'Classement' }).click();
	await expect(page.getByRole('heading', { level: 1, name: 'Classement' })).toBeVisible();
	await expect.poll(() => visits).toEqual(['/commentaires', '/classement']);
});

import AxeBuilder from '@axe-core/playwright';
import { expect, test } from '@playwright/test';
import { ensureLoggedIn } from './helpers';

test.beforeAll(async ({ request }) => ensureLoggedIn(request));

// Règles WCAG 2.0, 2.1 et 2.2 niveaux A et AA, à 1440 et 390 px
const PAGES = [
	'/',
	'/commentaires',
	'/classement',
	'/animateurs',
	'/animateurs/lea.martin%40example.org',
	'/masterclasses',
	'/masterclasses/Analyse%20des%20tendances',
	'/techaway',
	'/slack',
	'/importer',
	'/page-inconnue'
];

for (const width of [1440, 390]) {
	test.describe(`${width} px`, () => {
		test.use({ viewport: { width, height: 900 } });

		for (const path of PAGES) {
			test(`aucune violation axe ni débordement sur ${path}`, async ({ page }) => {
				await page.goto(path);
				await expect(page.getByRole('heading', { level: 1 })).toBeVisible();
				await page.waitForLoadState('networkidle');
				const result = await new AxeBuilder({ page })
					.withTags(['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa', 'wcag22aa'])
					.analyze();
				const summary = result.violations.map(
					(v) => `${v.id} (${v.impact}) : ${v.nodes.map((n) => n.target.join(' ')).slice(0, 3).join(' | ')}`
				);
				expect(summary, summary.join('\n')).toEqual([]);
				// Aucun défilement horizontal de la page, à toutes les largeurs
				const overflow = await page.evaluate(() => document.documentElement.scrollWidth - innerWidth);
				expect(overflow).toBeLessThanOrEqual(0);
			});
		}
	});
}

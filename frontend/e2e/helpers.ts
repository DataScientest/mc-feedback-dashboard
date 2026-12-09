import { expect, type Page } from '@playwright/test';

export const PASSWORD = 'mot-de-passe-e2e';

/** Échoue le test si la page écrit une erreur en console */
export function watchConsole(page: Page) {
	const errors: string[] = [];
	page.on('console', (m) => {
		if (m.type() === 'error') errors.push(m.text());
	});
	page.on('pageerror', (e) => errors.push(String(e)));
	return {
		expectClean: () => expect(errors, errors.join('\n')).toEqual([])
	};
}

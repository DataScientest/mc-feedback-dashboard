import { expect, type APIRequestContext, type Page } from '@playwright/test';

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

/**
 * La connexion est globale au serveur (identifiants Nexus partagés) : chaque
 * fichier se connecte lui-même par l'API, pour pouvoir tourner seul.
 */
export async function ensureLoggedIn(request: APIRequestContext) {
	// La connexion est limitée à 5 essais par minute : ne la refaire que si besoin
	const session = await (await request.get('/api/v1/session')).json();
	if (session.data?.authenticated) return;
	const csrf = await request.get('/api/v1/csrf');
	const { data } = await csrf.json();
	const resp = await request.post('/api/v1/login', {
		headers: { 'X-CSRF-Token': data.csrf_token },
		data: { email: 'ops@example.org', password: PASSWORD }
	});
	expect(resp.ok(), await resp.text()).toBeTruthy();
}

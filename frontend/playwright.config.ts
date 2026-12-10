import { defineConfig, devices } from '@playwright/test';

// Le serveur E2E (tests/e2e_server.py) sert le build de frontend/ : lancer
// `npm run build` avant `npm run test:e2e`.
const PORT = 5199;

export default defineConfig({
	testDir: 'e2e',
	// La connexion est globale au serveur (identifiants partagés) : les
	// fichiers s'exécutent dans l'ordre, sur un seul worker.
	fullyParallel: false,
	workers: 1,
	retries: 0,
	reporter: [['list']],
	use: {
		baseURL: `http://127.0.0.1:${PORT}`,
		channel: 'chrome',
		locale: 'fr-FR',
		timezoneId: 'Europe/Paris',
		trace: 'retain-on-failure'
	},
	projects: [{ name: 'chrome', use: { ...devices['Desktop Chrome'], channel: 'chrome' } }],
	webServer: {
		command: `python ../tests/e2e_server.py ${PORT}`,
		url: `http://127.0.0.1:${PORT}/api/v1/csrf`,
		reuseExistingServer: false,
		timeout: 60_000
	}
});

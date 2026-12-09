import adapter from '@sveltejs/adapter-static';

// Chemin de service de l'application : la racine du site par défaut
// (Flask sert le build depuis app/spa.py).
const base = process.env.BASE_PATH ?? '';

/** @type {import('@sveltejs/kit').Config} */
const config = {
	kit: {
		// SPA : Flask renvoie 200.html pour toute URL de l'application
		adapter: adapter({ fallback: '200.html', strict: false }),
		paths: { base, relative: false },
		alias: { $components: 'src/lib/components' },
		version: { pollInterval: 0 }
	}
};

export default config;

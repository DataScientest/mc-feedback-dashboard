import adapter from '@sveltejs/adapter-static';

// Chemin de service de l'application. Pendant la migration, la nouvelle
// interface vit sous /v2 à côté des pages Jinja ; BASE_PATH='' à la bascule.
const base = process.env.BASE_PATH ?? '/v2';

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

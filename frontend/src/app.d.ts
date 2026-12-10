// Types globaux SvelteKit : https://svelte.dev/docs/kit/types#app.d.ts
declare global {
	interface Window {
		/** Réponse de /api/v1/session lancée par app.html ; lue une seule fois */
		__session?: Promise<Response | null>;
	}

	namespace App {
		interface Error {
			message: string;
			code?: string;
		}
	}
}

export {};

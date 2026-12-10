/**
 * Chargement d'une ressource API avec ses états (chargement, données, vide,
 * erreur, absence de données) et un rechargement automatique quand le
 * filtre de langue ou les données changent.
 */
import { untrack } from 'svelte';
import { app } from './app-state.svelte';
import { ApiError } from './api';
import { t } from './i18n.svelte';

export type Status = 'loading' | 'ready' | 'error';

export class Resource<T> {
	status = $state<Status>('loading');
	data = $state<T | null>(null);
	error = $state<ApiError | null>(null);
	/** Rechargement en arrière-plan : les données précédentes restent affichées */
	refreshing = $state(false);

	#fetcher: (signal: AbortSignal) => Promise<T>;
	#controller: AbortController | null = null;

	constructor(fetcher: (signal: AbortSignal) => Promise<T>) {
		this.#fetcher = fetcher;
	}

	async load() {
		this.#controller?.abort();
		const controller = new AbortController();
		this.#controller = controller;
		if (this.data === null) this.status = 'loading';
		else this.refreshing = true;
		try {
			const data = await this.#fetcher(controller.signal);
			if (controller.signal.aborted) return;
			this.data = data;
			this.error = null;
			this.status = 'ready';
		} catch (e) {
			if (controller.signal.aborted || (e as Error).name === 'AbortError') return;
			this.error = e instanceof ApiError ? e : new ApiError('error', t('Une erreur est survenue.', 'An error occurred.'), 0);
			this.data = null;
			this.status = 'error';
		} finally {
			if (!controller.signal.aborted) this.refreshing = false;
		}
	}

	abort() {
		this.#controller?.abort();
	}
}

/**
 * Crée une ressource liée au composant : chargée au montage, rechargée quand
 * `deps()` ou app.dataVersion changent, annulée au démontage.
 */
export function resource<T>(fetcher: (signal: AbortSignal) => Promise<T>, deps: () => unknown = () => null) {
	const r = new Resource<T>(fetcher);
	$effect(() => {
		deps();
		void app.dataVersion;
		// load() lit l'état de la ressource : sans untrack, l'effet se relancerait en boucle
		untrack(() => r.load());
		return () => r.abort();
	});
	return r;
}

/**
 * Vrai dès que toutes les ressources ont fini leur premier chargement, et le
 * reste ensuite. Une page affiche ses sections d'un bloc, à la place d'un
 * gabarit unique : rien de déjà affiché n'est décalé quand les données arrivent.
 */
export function firstLoad(resources: () => Resource<unknown>[]) {
	let done = $state(false);
	$effect.pre(() => {
		if (!done && resources().every((r) => r.status !== 'loading')) done = true;
	});
	return {
		get done() {
			return done;
		}
	};
}

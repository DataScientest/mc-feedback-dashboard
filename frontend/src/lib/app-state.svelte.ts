/**
 * État partagé du shell : session, filtre de langue, actualisation Nexus.
 * `dataVersion` change quand les données servies changent (langue,
 * import, actualisation) : les pages s'en servent pour recharger.
 */
import { api, ApiError, readResponse } from './api';
import { toasts } from './toasts.svelte';
import { t } from './i18n.svelte';
import type { Lang, RefreshState, SessionInfo } from './types';

class AppState {
	session = $state<SessionInfo | null>(null);
	sessionError = $state<ApiError | null>(null);
	dataVersion = $state(0);
	refreshing = $state<Record<'data' | 'techaway', boolean>>({ data: false, techaway: false });
	credentialsTarget = $state<'data' | 'techaway' | null>(null);

	get lang(): Lang {
		return this.session?.lang ?? 'ALL';
	}

	async loadSession() {
		try {
			// Au premier appel, la requête est déjà partie depuis app.html
			const early = window.__session;
			window.__session = undefined;
			const res = early && (await early);
			this.session = res ? await readResponse<SessionInfo>(res) : await api.get<SessionInfo>('/session');
			this.sessionError = null;
		} catch (e) {
			this.sessionError = e instanceof ApiError ? e : new ApiError('error', String(e), 0);
		}
		return this.session;
	}

	/** Recharge l'état (date de mise à jour, TechAway) puis signale aux pages de recharger */
	async dataChanged() {
		await this.loadSession();
		this.dataVersion++;
	}

	async setLang(lang: Lang) {
		if (lang === this.lang) return;
		const previous = this.lang;
		if (this.session) this.session.lang = lang;
		try {
			await api.put('/session/language', { lang });
			this.dataVersion++;
		} catch (e) {
			if (this.session) this.session.lang = previous;
			toasts.error((e as ApiError).message);
		}
	}

	async refresh(target: 'data' | 'techaway', credentials?: { email: string; password: string }) {
		if (this.refreshing[target]) return;
		this.refreshing[target] = true;
		try {
			let state = await api.post<RefreshState>(`/refresh/${target}`, credentials ?? {});
			if (state.status === 'credentials_required') {
				this.credentialsTarget = target;
				return;
			}
			toasts.push(
				target === 'data'
					? t('Actualisation des données lancée.', 'Data refresh started.')
					: t('Téléchargement des données TechAway lancé.', 'TechAway data download started.')
			);
			// Un état « running » laissé par un worker arrêté ne doit pas faire tourner le bouton sans fin
			const deadline = Date.now() + 15 * 60_000;
			while (state.status === 'running') {
				if (Date.now() > deadline) {
					toasts.error(
						t(
							"L'actualisation ne répond plus. Réessayez plus tard ou consultez les journaux du serveur.",
							'The refresh is no longer responding. Try again later or check the server logs.'
						)
					);
					return;
				}
				await new Promise((r) => setTimeout(r, 2000));
				state = await api.get<RefreshState>(`/refresh/${target}`);
			}
			if (state.status === 'success') {
				toasts.success(state.message || t('Données mises à jour.', 'Data updated.'));
				await this.dataChanged();
			} else if (state.status === 'credentials_required') {
				this.credentialsTarget = target;
			} else {
				toasts.error(state.message || t("L'actualisation a échoué.", 'The refresh failed.'));
			}
		} catch (e) {
			toasts.error(e instanceof ApiError ? e.message : t("L'actualisation a échoué.", 'The refresh failed.'));
		} finally {
			this.refreshing[target] = false;
		}
	}
}

export const app = new AppState();

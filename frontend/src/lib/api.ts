/**
 * Client de l'API Flask /api/v1.
 * - Cookies de session envoyés (même origine).
 * - Jeton CSRF lu dans le cookie `csrf_token` et renvoyé en en-tête sur
 *   toute requête qui modifie l'état.
 * - Erreurs normalisées en ApiError { code, message, status }.
 */

import { t } from './i18n.svelte';

const API = '/api/v1';
const CSRF_COOKIE = 'csrf_token';

export class ApiError extends Error {
	constructor(
		public code: string,
		message: string,
		public status: number,
		public details: Record<string, unknown> = {}
	) {
		super(message);
		this.name = 'ApiError';
	}

	get isNoData() {
		return this.code === 'no_data';
	}
}

/** Appelée quand l'API répond 401 : le shell redirige vers la connexion */
let onUnauthorized: () => void = () => {};
export function setUnauthorizedHandler(handler: () => void) {
	onUnauthorized = handler;
}

function readCookie(name: string): string | null {
	const match = document.cookie.split('; ').find((c) => c.startsWith(`${name}=`));
	return match ? decodeURIComponent(match.slice(name.length + 1)) : null;
}

async function csrfToken(): Promise<string> {
	const existing = readCookie(CSRF_COOKIE);
	if (existing) return existing;
	const res = await fetch(`${API}/csrf`, { credentials: 'same-origin' });
	const body = await res.json();
	return body.data.csrf_token as string;
}

type Query = Record<string, string | number | boolean | (string | number)[] | null | undefined>;

export function toQuery(params: Query = {}): string {
	const search = new URLSearchParams();
	for (const [key, value] of Object.entries(params)) {
		if (value == null || value === '') continue;
		if (Array.isArray(value)) value.forEach((v) => search.append(key, String(v)));
		else if (typeof value === 'boolean') search.set(key, value ? '1' : '0');
		else search.set(key, String(value));
	}
	const s = search.toString();
	return s ? `?${s}` : '';
}

interface RequestOptions {
	method?: 'GET' | 'POST' | 'PUT';
	query?: Query;
	json?: unknown;
	form?: FormData;
	signal?: AbortSignal;
}

export async function request<T>(path: string, options: RequestOptions = {}): Promise<T> {
	const method = options.method ?? 'GET';
	const headers: Record<string, string> = { Accept: 'application/json' };
	let body: BodyInit | undefined;

	if (method !== 'GET') headers['X-CSRF-Token'] = await csrfToken();
	if (options.json !== undefined) {
		headers['Content-Type'] = 'application/json';
		body = JSON.stringify(options.json);
	} else if (options.form) {
		body = options.form;
	}

	let res: Response;
	try {
		res = await fetch(`${API}${path}${toQuery(options.query)}`, {
			method,
			headers,
			body,
			credentials: 'same-origin',
			signal: options.signal
		});
	} catch (e) {
		if ((e as Error).name === 'AbortError') throw e;
		throw new ApiError(
			'network',
			t('Le serveur ne répond pas. Vérifiez la connexion puis réessayez.', 'The server is not responding. Check your connection and try again.'),
			0
		);
	}

	return readResponse<T>(res);
}

/** Lit l'enveloppe { data } / { error } d'une réponse de l'API */
export async function readResponse<T>(res: Response): Promise<T> {
	let payload: { data?: T; error?: { code: string; message: string } & Record<string, unknown> } = {};
	try {
		payload = await res.json();
	} catch {
		// Refus du proxy (nginx), avant même l'application : pas de JSON
		if (res.status === 413)
			throw new ApiError(
				'too_large',
				t('Fichiers trop volumineux pour le serveur : importez-les un par un.', 'Files too large for the server: import them one at a time.'),
				413
			);
		if (res.status === 502 || res.status === 503 || res.status === 504)
			throw new ApiError(
				'unavailable',
				t('Le serveur est momentanément indisponible. Réessayez dans un instant.', 'The server is temporarily unavailable. Try again in a moment.'),
				res.status
			);
		throw new ApiError('bad_response', t('Réponse inattendue du serveur.', 'Unexpected response from the server.'), res.status);
	}

	if (!res.ok || payload.error) {
		const { code = 'error', message = t('Une erreur est survenue.', 'An error occurred.'), ...details } = payload.error ?? {};
		if (res.status === 401) onUnauthorized();
		throw new ApiError(code, message, res.status, details);
	}
	return payload.data as T;
}

export const api = {
	get: <T>(path: string, query?: Query, signal?: AbortSignal) => request<T>(path, { query, signal }),
	post: <T>(path: string, json?: unknown) => request<T>(path, { method: 'POST', json: json ?? {} }),
	put: <T>(path: string, json?: unknown) => request<T>(path, { method: 'PUT', json: json ?? {} }),
	upload: <T>(path: string, form: FormData) => request<T>(path, { method: 'POST', form })
};

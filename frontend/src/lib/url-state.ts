// Filtres reflétés dans l'URL : un lien copié rouvre la même vue
import { goto } from '$app/navigation';
import { page } from '$app/state';

export function readInt(name: string, fallback: number, allowed?: number[]): number {
	const raw = Number(page.url.searchParams.get(name));
	if (!Number.isInteger(raw) || raw <= 0 && fallback > 0) return fallback;
	if (allowed && !allowed.includes(raw)) return fallback;
	return raw;
}

export function readInts(name: string, fallback: number[]): number[] {
	const values = page.url.searchParams.getAll(name).map(Number).filter((n) => Number.isInteger(n));
	return values.length ? values : fallback;
}

export function writeParams(params: Record<string, string | number | boolean | (string | number)[] | null | undefined>) {
	const url = new URL(page.url);
	for (const [key, value] of Object.entries(params)) {
		url.searchParams.delete(key);
		if (value == null || value === false || value === '') continue;
		if (Array.isArray(value)) value.forEach((v) => url.searchParams.append(key, String(v)));
		else url.searchParams.set(key, String(value));
	}
	goto(url.pathname + url.search, { replaceState: true, keepFocus: true, noScroll: true });
}

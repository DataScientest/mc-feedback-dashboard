/** Formatage selon la langue d'interface : virgule décimale et espace fine en français, dates courtes. */

import { i18n } from './i18n.svelte';

/** Formateurs Intl de la langue d'interface courante, recréés au changement de langue */
function makeFormatters(locale: string) {
	return {
		decimal: new Intl.NumberFormat(locale, { minimumFractionDigits: 2, maximumFractionDigits: 2 }),
		decimal1: new Intl.NumberFormat(locale, { minimumFractionDigits: 1, maximumFractionDigits: 1 }),
		integer: new Intl.NumberFormat(locale, { maximumFractionDigits: 0 }),
		shortDate: new Intl.DateTimeFormat(locale, { day: 'numeric', month: 'short' }),
		shortDateYear: new Intl.DateTimeFormat(locale, { day: 'numeric', month: 'short', year: 'numeric' }),
		longDate: new Intl.DateTimeFormat(locale, { day: 'numeric', month: 'long', year: 'numeric' }),
		monthYear: new Intl.DateTimeFormat(locale, { month: 'short', year: 'numeric' }),
		monthOnly: new Intl.DateTimeFormat(locale, { month: 'short' }),
		time: new Intl.DateTimeFormat(locale, { hour: '2-digit', minute: '2-digit' })
	};
}

const cache = new Map<string, ReturnType<typeof makeFormatters>>();
/** Lit i18n.locale : les gabarits qui formatent se mettent à jour au changement de langue */
function f() {
	const locale = i18n.intl;
	let fmts = cache.get(locale);
	if (!fmts) cache.set(locale, (fmts = makeFormatters(locale)));
	return fmts;
}

export const DASH = '–';

/** Note avec deux décimales (4,71), ou un tiret si absente */
export function grade(value: number | null | undefined, digits: 1 | 2 = 2): string {
	if (value == null || Number.isNaN(value)) return DASH;
	return (digits === 1 ? f().decimal1 : f().decimal).format(value);
}

/** Note entière telle que saisie par l'apprenant (5, 3), décimale sinon */
export function rawGrade(value: number | null | undefined): string {
	if (value == null) return DASH;
	return Number.isInteger(value) ? String(value) : f().decimal1.format(value);
}

export function count(value: number | null | undefined): string {
	return value == null ? DASH : f().integer.format(value);
}

/** Dates ISO renvoyées par l'API ; null (dont 1970-01-01) n'est jamais affiché */
export function parseDate(iso: string | null | undefined): Date | null {
	if (!iso) return null;
	// « AAAA-MM-JJ » seul serait lu comme minuit UTC : la veille à l'ouest de l'UTC
	const ymd = /^(\d{4})-(\d{2})-(\d{2})$/.exec(iso);
	const d = ymd ? new Date(Number(ymd[1]!), Number(ymd[2]!) - 1, Number(ymd[3]!)) : new Date(iso);
	return Number.isNaN(d.getTime()) || d.getFullYear() < 2000 ? null : d;
}

/** « 5 déc. », avec l'année si elle n'est pas l'année en cours */
export function day(iso: string | null | undefined): string {
	const d = parseDate(iso);
	if (!d) return DASH;
	return (d.getFullYear() === new Date().getFullYear() ? f().shortDate : f().shortDateYear).format(d);
}

export function longDay(iso: string | null | undefined): string {
	const d = parseDate(iso);
	return d ? f().longDate.format(d) : DASH;
}

export function month(iso: string | null | undefined, withYear = false): string {
	const d = parseDate(iso);
	if (!d) return DASH;
	return (withYear ? f().monthYear : f().monthOnly).format(d);
}

/** « 8 déc. à 13:00 » */
export function dayTime(iso: string | null | undefined): string {
	const d = parseDate(iso);
	if (!d) return DASH;
	return `${day(iso)} ${i18n.locale === 'en' ? 'at' : 'à'} ${f().time.format(d)}`;
}

/** Libellé de semaine : « semaine du 1er déc. » */
export function weekLabel(iso: string): string {
	const d = parseDate(iso);
	if (!d) return DASH;
	if (i18n.locale === 'en') return f().shortDate.format(d);
	const dayNum = d.getDate() === 1 ? '1er' : String(d.getDate());
	const rest = f().shortDate.format(d).replace(/^\d+\s*/, '');
	return `${dayNum} ${rest}`;
}

export function plural(n: number, one: string, many: string): string {
	// Le français met 0 et 1 au singulier, l'anglais seulement 1
	const isOne = i18n.locale === 'en' ? Math.abs(n) === 1 : Math.abs(n) <= 1;
	return `${count(n)} ${isOne ? one : many}`;
}

/** Nom lisible à partir de l'e-mail : camille.roux@liora.io -> camille.roux */
export function personLabel(email: string | null | undefined): string {
	if (!email) return DASH;
	return email.split('@')[0] ?? email;
}

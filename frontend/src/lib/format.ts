/** Formatage français : virgule décimale, espace fine des milliers, dates courtes. */

const decimal = new Intl.NumberFormat('fr-FR', { minimumFractionDigits: 2, maximumFractionDigits: 2 });
const decimal1 = new Intl.NumberFormat('fr-FR', { minimumFractionDigits: 1, maximumFractionDigits: 1 });
const integer = new Intl.NumberFormat('fr-FR', { maximumFractionDigits: 0 });
const shortDate = new Intl.DateTimeFormat('fr-FR', { day: 'numeric', month: 'short' });
const shortDateYear = new Intl.DateTimeFormat('fr-FR', { day: 'numeric', month: 'short', year: 'numeric' });
const longDate = new Intl.DateTimeFormat('fr-FR', { day: 'numeric', month: 'long', year: 'numeric' });
const monthYear = new Intl.DateTimeFormat('fr-FR', { month: 'short', year: 'numeric' });
const monthOnly = new Intl.DateTimeFormat('fr-FR', { month: 'short' });
const time = new Intl.DateTimeFormat('fr-FR', { hour: '2-digit', minute: '2-digit' });

export const DASH = '–';

/** Note avec deux décimales (4,71), ou un tiret si absente */
export function grade(value: number | null | undefined, digits: 1 | 2 = 2): string {
	if (value == null || Number.isNaN(value)) return DASH;
	return (digits === 1 ? decimal1 : decimal).format(value);
}

/** Note entière telle que saisie par l'apprenant (5, 3), décimale sinon */
export function rawGrade(value: number | null | undefined): string {
	if (value == null) return DASH;
	return Number.isInteger(value) ? String(value) : decimal1.format(value);
}

export function count(value: number | null | undefined): string {
	return value == null ? DASH : integer.format(value);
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
	return (d.getFullYear() === new Date().getFullYear() ? shortDate : shortDateYear).format(d);
}

export function longDay(iso: string | null | undefined): string {
	const d = parseDate(iso);
	return d ? longDate.format(d) : DASH;
}

export function month(iso: string | null | undefined, withYear = false): string {
	const d = parseDate(iso);
	if (!d) return DASH;
	return (withYear ? monthYear : monthOnly).format(d);
}

/** « 8 déc. à 13:00 » */
export function dayTime(iso: string | null | undefined): string {
	const d = parseDate(iso);
	if (!d) return DASH;
	return `${day(iso)} à ${time.format(d)}`;
}

/** Libellé de semaine : « semaine du 1er déc. » */
export function weekLabel(iso: string): string {
	const d = parseDate(iso);
	if (!d) return DASH;
	const dayNum = d.getDate() === 1 ? '1er' : String(d.getDate());
	const rest = shortDate.format(d).replace(/^\d+\s*/, '');
	return `${dayNum} ${rest}`;
}

export function plural(n: number, one: string, many: string): string {
	return `${count(n)} ${Math.abs(n) > 1 ? many : one}`;
}

/** Nom lisible à partir de l'e-mail : camille.roux@liora.io -> camille.roux */
export function personLabel(email: string | null | undefined): string {
	if (!email) return DASH;
	return email.split('@')[0] ?? email;
}

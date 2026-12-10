/**
 * Langue de l'interface (français par défaut, anglais en option).
 *
 * À ne pas confondre avec le filtre de langue des données (app.lang, FR/EN
 * des sessions) : ici on ne change que les textes affichés.
 *
 * Usage : t('Commentaires', 'Comments'). Le texte français reste dans le code,
 * l'anglais à côté ; t() lit un $state, donc tout texte qui l'appelle dans un
 * gabarit ou un $derived se met à jour au changement de langue.
 *
 * Le choix est gardé dans un cookie `ui_lang` (un an) : le serveur Flask le
 * lit pour traduire ses messages d'erreur et la page /reeval.
 */

export type Locale = 'fr' | 'en';

const COOKIE = 'ui_lang';

function readCookie(): Locale {
	if (typeof document === 'undefined') return 'fr';
	const m = /(?:^|;\s*)ui_lang=(fr|en)\b/.exec(document.cookie);
	return (m?.[1] as Locale | undefined) ?? 'fr';
}

class I18n {
	locale = $state<Locale>(readCookie());

	/** Code BCP 47 pour Intl (dates, nombres) */
	get intl(): string {
		return this.locale === 'en' ? 'en-GB' : 'fr-FR';
	}

	set(locale: Locale) {
		this.locale = locale;
		document.cookie = `${COOKIE}=${locale}; path=/; max-age=31536000; SameSite=Lax`;
		document.documentElement.lang = locale;
	}
}

export const i18n = new I18n();

if (typeof document !== 'undefined') document.documentElement.lang = i18n.locale;

/** Texte selon la langue de l'interface : français, anglais */
export function t(fr: string, en: string): string {
	return i18n.locale === 'en' ? en : fr;
}

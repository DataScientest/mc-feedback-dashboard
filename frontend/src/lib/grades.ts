/**
 * Échelle des notes, ancrée sur les seuils métier du backend :
 * <= 3 critique, < 4 à surveiller, < 4,8 correct, >= 4,8 excellent.
 * La note est toujours écrite : la couleur ne fait que la redoubler.
 */
import { t } from './i18n.svelte';

export type Band = 'crit' | 'watch' | 'ok' | 'top';

export const THRESHOLDS = { negative: 3, low: 4, top: 4.8 } as const;
export const SCALE_MIN = 1;
export const SCALE_MAX = 5;
/** Repères dessinés sur les barres à échelle fixe */
export const SCALE_MARKS = [3, 4, 4.8] as const;

// Getters : le libellé suit la langue d'interface au moment où il est lu
export const BAND_LABEL: Record<Band, string> = {
	get crit() {
		return t('critique', 'critical');
	},
	get watch() {
		return t('à surveiller', 'to watch');
	},
	get ok() {
		return t('correct', 'fair');
	},
	get top() {
		return t('excellent', 'excellent');
	}
};

export function band(value: number): Band {
	if (value <= THRESHOLDS.negative) return 'crit';
	if (value < THRESHOLDS.low) return 'watch';
	if (value < THRESHOLDS.top) return 'ok';
	return 'top';
}

/** Position d'une note sur l'échelle fixe de 1 à 5, en pourcentage */
export function scalePercent(value: number): number {
	const clamped = Math.min(SCALE_MAX, Math.max(SCALE_MIN, value));
	return ((clamped - SCALE_MIN) / (SCALE_MAX - SCALE_MIN)) * 100;
}

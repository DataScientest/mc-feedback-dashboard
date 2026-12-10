// Préparation des séries de tendance pour LineChart et les chiffres clés
import type { LinePoint } from '$lib/charts/LineChart.svelte';
import { grade, month, weekLabel } from '$lib/format';
import { t } from '$lib/i18n.svelte';
import type { PeriodRow } from '$lib/types';

export function weekPoints(rows: PeriodRow[]): LinePoint[] {
	return rows.map((w) => ({
		label: weekLabel(w.start),
		title: `${t('Semaine du', 'Week of')} ${weekLabel(w.start)}${w.complete ? '' : t(' (en cours)', ' (in progress)')}`,
		value: w.average,
		count: w.grades,
		partial: !w.complete
	}));
}

export function monthPoints(rows: PeriodRow[]): LinePoint[] {
	return rows.map((m, i) => ({
		// Année affichée au premier point et en janvier, pour lever l'ambiguïté
		label: i === 0 || m.start.slice(5, 7) === '01' ? `${month(m.start)} ${m.start.slice(2, 4)}` : month(m.start),
		title: `${month(m.start, true)}${m.complete ? '' : t(' (en cours)', ' (in progress)')}`,
		value: m.average,
		count: m.grades,
		partial: !m.complete
	}));
}

/** Résumé textuel d'une série, pour le libellé accessible du graphique */
export function describeSeries(points: LinePoint[], unit: string): string {
	const vals = points.filter((p) => p.value != null);
	if (!vals.length) return t(`${unit} : aucune donnée.`, `${unit}: no data.`);
	const fmt = (v: number) => grade(v);
	const min = Math.min(...vals.map((p) => p.value!));
	const max = Math.max(...vals.map((p) => p.value!));
	const last = vals[vals.length - 1]!;
	const under = vals.filter((p) => p.value! < 4).length;
	return t(
		`${unit} : entre ${fmt(min)} et ${fmt(max)} sur la période, ${
			under ? `${under} point${under > 1 ? 's' : ''} sous le seuil de 4,0` : 'toujours au-dessus du seuil de 4,0'
		}. Dernier point, ${last.title} : ${fmt(last.value!)}.`,
		`${unit}: between ${fmt(min)} and ${fmt(max)} over the period, ${
			under ? `${under} point${under > 1 ? 's' : ''} below the 4.0 threshold` : 'always above the 4.0 threshold'
		}. Last point, ${last.title}: ${fmt(last.value!)}.`
	);
}

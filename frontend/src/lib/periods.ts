// Préparation des séries de tendance pour LineChart et les chiffres clés
import type { LinePoint } from '$lib/charts/LineChart.svelte';
import { month, weekLabel } from '$lib/format';
import type { PeriodRow } from '$lib/types';

export function weekPoints(rows: PeriodRow[]): LinePoint[] {
	return rows.map((w) => ({
		label: weekLabel(w.start),
		title: `Semaine du ${weekLabel(w.start)}${w.complete ? '' : ' (en cours)'}`,
		value: w.average,
		count: w.grades,
		partial: !w.complete
	}));
}

export function monthPoints(rows: PeriodRow[]): LinePoint[] {
	return rows.map((m, i) => ({
		// Année affichée au premier point et en janvier, pour lever l'ambiguïté
		label: i === 0 || m.start.slice(5, 7) === '01' ? `${month(m.start)} ${m.start.slice(2, 4)}` : month(m.start),
		title: `${month(m.start, true)}${m.complete ? '' : ' (en cours)'}`,
		value: m.average,
		count: m.grades,
		partial: !m.complete
	}));
}

/** Résumé textuel d'une série, pour le libellé accessible du graphique */
export function describeSeries(points: LinePoint[], unit: string): string {
	const vals = points.filter((p) => p.value != null);
	if (!vals.length) return `${unit} : aucune donnée.`;
	const fmt = (v: number) => v.toFixed(2).replace('.', ',');
	const min = Math.min(...vals.map((p) => p.value!));
	const max = Math.max(...vals.map((p) => p.value!));
	const last = vals[vals.length - 1]!;
	const under = vals.filter((p) => p.value! < 4).length;
	return `${unit} : entre ${fmt(min)} et ${fmt(max)} sur la période, ${
		under ? `${under} point${under > 1 ? 's' : ''} sous le seuil de 4,0` : 'toujours au-dessus du seuil de 4,0'
	}. Dernier point, ${last.title} : ${fmt(last.value!)}.`;
}

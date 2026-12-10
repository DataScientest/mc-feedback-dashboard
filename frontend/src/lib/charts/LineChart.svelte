<script lang="ts" module>
	export interface LinePoint {
		/** Libellé court de l'axe (« 3 nov. ») */
		label: string;
		/** Titre de l'infobulle (« Semaine du 3 nov. ») */
		title: string;
		value: number | null;
		count: number;
		/** Période incomplète (semaine ou mois en cours) : point creux */
		partial?: boolean;
	}
</script>

<script lang="ts">
	/**
	 * Évolution d'une moyenne, sur une seule échelle, avec le seuil de 4,0.
	 * Survol ou flèches du clavier : détail du point.
	 */
	import { scaleLinear } from 'd3-scale';
	import { line } from 'd3-shape';
	import { grade, count as fmtCount } from '$lib/format';
	import { THRESHOLDS } from '$lib/grades';
	import { t } from '$lib/i18n.svelte';

	let { points, label, height = 220 }: { points: LinePoint[]; label: string; height?: number } = $props();

	let width = $state(0);
	let active = $state<number | null>(null);

	const m = { top: 14, right: 44, bottom: 26, left: 32 };
	const values = $derived(points.map((p) => p.value).filter((v): v is number => v != null));
	const yMin = $derived(Math.min(3.5, Math.floor(Math.min(...values, 5) * 2) / 2));
	const x = $derived(
		scaleLinear()
			.domain([0, Math.max(points.length - 1, 1)])
			.range([m.left, Math.max(width - m.right, m.left + 1)])
	);
	const y = $derived(scaleLinear().domain([yMin, 5]).range([height - m.bottom, m.top]));
	const ticks = $derived(y.ticks(4).filter((tk) => tk * 2 === Math.round(tk * 2)));
	const path = $derived(
		line<LinePoint>()
			.defined((p) => p.value != null)
			.x((_, i) => x(i))
			.y((p) => y(p.value ?? 0))(points) ?? ''
	);
	const lastIndex = $derived(points.findLastIndex((p) => p.value != null));
	// Libellés de l'axe : environ un tous les 90 px, plus le dernier
	const every = $derived(Math.max(1, Math.ceil(points.length / Math.max(2, Math.floor(width / 90)))));
	const current = $derived(active == null ? null : points[active]);

	// Annonce du point actif pour les lecteurs d'écran
	const live = $derived.by(() => {
		if (!current) return '';
		if (current.value == null) return t(`${current.title} : aucune note`, `${current.title}: no ratings`);
		const v = grade(current.value);
		return t(`${current.title} : ${v} sur 5, ${current.count} notes`, `${current.title}: ${v} out of 5, ${current.count} ratings`);
	});

	function nearest(event: PointerEvent) {
		const rect = (event.currentTarget as SVGElement).getBoundingClientRect();
		const i = Math.round(x.invert(event.clientX - rect.left));
		active = Math.max(0, Math.min(points.length - 1, i));
	}

	function onKey(event: KeyboardEvent) {
		const keys: Record<string, number> = { ArrowRight: 1, ArrowLeft: -1, Home: -Infinity, End: Infinity };
		if (!(event.key in keys)) return;
		event.preventDefault();
		const step = keys[event.key]!;
		const from = active ?? lastIndex;
		active = Number.isFinite(step) ? Math.max(0, Math.min(points.length - 1, from + step)) : step < 0 ? 0 : points.length - 1;
	}
</script>

<div class="line-chart" bind:clientWidth={width} style:height="{height}px">
	{#if width > 0}
		<!-- Widget clavier (flèches, Début, Fin) annoncé par la région live ci-dessous ;
		     la vue tableau de ChartCard reste l'alternative complète. -->
		<!-- svelte-ignore a11y_no_noninteractive_tabindex, a11y_no_noninteractive_element_interactions -->
		<svg
			{width}
			{height}
			role="application"
			aria-roledescription={t('graphique', 'chart')}
			aria-label={t(
				`${label} Flèches gauche et droite pour parcourir les points.`,
				`${label} Use the left and right arrow keys to move between points.`
			)}
			tabindex="0"
			onpointermove={nearest}
			onpointerleave={() => (active = null)}
			onkeydown={onKey}
			onblur={() => (active = null)}
		>
			{#each ticks as tk (tk)}
				<line class="grid" x1={m.left} x2={width - m.right} y1={y(tk)} y2={y(tk)} />
				<text class="axis" x={m.left - 8} y={y(tk) + 4} text-anchor="end">{grade(tk, 1)}</text>
			{/each}
			<line class="threshold" x1={m.left} x2={width - m.right} y1={y(THRESHOLDS.low)} y2={y(THRESHOLDS.low)} />
			<text class="threshold-label" x={width - m.right + 6} y={y(THRESHOLDS.low) + 4}>{t('seuil 4,0', 'threshold 4.0')}</text>

			{#each points as p, i (i)}
				{#if (i % every === 0 && points.length - 1 - i >= every) || i === points.length - 1}
					<text class="axis" x={x(i)} y={height - 6} text-anchor={i === points.length - 1 ? 'end' : i === 0 ? 'start' : 'middle'}
						>{p.label}</text
					>
				{/if}
			{/each}

			<path class="line" d={path} />
			{#each points as p, i (i)}
				{#if p.value != null}
					<circle
						class="dot"
						class:partial={p.partial}
						class:on={active === i}
						cx={x(i)}
						cy={y(p.value)}
						r={active === i || i === lastIndex ? 4.5 : 3}
					/>
				{/if}
			{/each}
			{#if lastIndex >= 0 && points[lastIndex]?.value != null}
				<text class="last" x={x(lastIndex) + 9} y={y(points[lastIndex]!.value!) + 4}>{grade(points[lastIndex]!.value)}</text>
			{/if}
			{#if active != null}
				<line class="cursor" x1={x(active)} x2={x(active)} y1={m.top} y2={height - m.bottom} />
			{/if}
		</svg>
		{#if current && active != null}
			<div
				class="tip"
				style:left="{Math.min(Math.max(x(active), 80), width - 80)}px"
				style:top="{current.value != null ? Math.max(y(current.value) - 12, 0) : m.top}px"
				aria-hidden="true"
			>
				<b>{current.title}</b>
				{#if current.value != null}
					{t(
						`${grade(current.value)} sur 5 · ${fmtCount(current.count)} notes${current.partial ? ' (en cours)' : ''}`,
						`${grade(current.value)} out of 5 · ${fmtCount(current.count)} ratings${current.partial ? ' (in progress)' : ''}`
					)}
				{:else}
					{t('Aucune note', 'No ratings')}
				{/if}
			</div>
		{/if}
		<p class="visually-hidden" aria-live="polite">
			{#if current}{live}{/if}
		</p>
	{/if}
</div>

<style>
	.line-chart {
		position: relative;
		width: 100%;
	}

	svg {
		display: block;
		overflow: visible;
		touch-action: pan-y;
		border-radius: var(--radius-sm);
	}

	text {
		font: 500 11.5px var(--font-body);
		font-variant-numeric: tabular-nums;
	}

	.axis {
		fill: var(--muted);
	}

	.grid {
		stroke: var(--line);
	}

	.threshold {
		stroke: var(--s-watch);
		stroke-width: 1.5;
		stroke-dasharray: 4 4;
	}

	.threshold-label {
		fill: var(--x-watch);
	}

	.line {
		fill: none;
		stroke: var(--s-top);
		stroke-width: 2;
		stroke-linejoin: round;
		stroke-linecap: round;
	}

	.dot {
		fill: var(--s-top);
		stroke: var(--surface);
		stroke-width: 2;
		transition: r var(--dur-fast) var(--ease-out);
	}

	.dot.partial {
		fill: var(--surface);
		stroke: var(--s-top);
	}

	.dot.on {
		fill: var(--surface);
		stroke: var(--s-top);
	}

	.last {
		fill: var(--ink);
		font-weight: 600;
	}

	.cursor {
		stroke: var(--ink);
		stroke-opacity: 0.25;
	}

	.tip {
		position: absolute;
		transform: translate(-50%, -100%);
		z-index: 2;
		padding: 6px 9px;
		border-radius: var(--radius-md);
		background: var(--ink);
		color: #fff;
		font-size: var(--text-caption);
		line-height: 1.4;
		white-space: nowrap;
		pointer-events: none;
		box-shadow: var(--shadow-tip);
	}

	.tip b {
		display: block;
		font-weight: 600;
	}
</style>

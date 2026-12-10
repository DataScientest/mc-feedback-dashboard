<script lang="ts">
	/** Répartition des notes de 1 à 5 : part et nombre de chaque note. */
	import { scaleLinear } from 'd3-scale';
	import { band } from '$lib/grades';
	import { count as fmtCount } from '$lib/format';
	import { t } from '$lib/i18n.svelte';

	let {
		counts,
		total,
		label,
		height = 200
	}: { counts: { grade: number; count: number }[]; total: number; label: string; height?: number } = $props();

	let width = $state(0);
	let active = $state<number | null>(null);
	const m = { top: 24, bottom: 34 };
	const max = $derived(Math.max(...counts.map((c) => c.count), 1));
	const y = $derived(scaleLinear().domain([0, max]).range([0, height - m.top - m.bottom]));
	const slot = $derived(width / Math.max(counts.length, 1));
	const barW = $derived(Math.min(56, slot - 12));
	const pct = (n: number) => (total ? Math.round((n / total) * 100) : 0);
</script>

<div class="histogram" bind:clientWidth={width} style:height="{height}px">
	{#if width > 0}
		<svg {width} {height} role="img" aria-label={label}>
			<line class="base" x1="0" x2={width} y1={height - m.bottom} y2={height - m.bottom} />
			{#each counts as c, i (c.grade)}
				{@const h = Math.max(y(c.count), c.count ? 3 : 0)}
				{@const x0 = i * slot + (slot - barW) / 2}
				{@const top = height - m.bottom - h}
				<g
					class="bar {band(c.grade)}"
					class:on={active === i}
					onpointerenter={() => (active = i)}
					onpointerleave={() => (active = null)}
					role="presentation"
				>
					<rect class="hit" x={i * slot} y={m.top - 20} width={slot} height={height - m.top} />
					{#if h > 0}
						<path d="M{x0},{height - m.bottom}V{top + 4}q0,-4 4,-4h{barW - 8}q4,0 4,4V{height - m.bottom}z" />
					{/if}
					<text class="pct" x={x0 + barW / 2} y={top - 7} text-anchor="middle">{t(`${pct(c.count)} %`, `${pct(c.count)}%`)}</text>
					<text class="axis" x={x0 + barW / 2} y={height - m.bottom + 15} text-anchor="middle">{t(`note ${c.grade}`, `rating ${c.grade}`)}</text>
					<text class="axis small" x={x0 + barW / 2} y={height - m.bottom + 29} text-anchor="middle"
						>{fmtCount(c.count)}</text
					>
				</g>
			{/each}
		</svg>
	{/if}
</div>

<style>
	.histogram {
		width: 100%;
	}

	svg {
		display: block;
		overflow: visible;
	}

	text {
		font: 500 11.5px var(--font-body);
		font-variant-numeric: tabular-nums;
	}

	.axis {
		fill: var(--muted);
	}

	.small {
		font-size: 11px;
	}

	.pct {
		fill: var(--ink);
		font-weight: 600;
	}

	.base {
		stroke: var(--line-strong);
	}

	.hit {
		fill: transparent;
	}

	.bar path {
		transition: opacity var(--dur-fast) var(--ease-out);
	}

	.bar.on path {
		opacity: 0.85;
	}

	.crit path {
		fill: var(--s-crit);
	}
	.watch path {
		fill: var(--s-watch);
	}
	.ok path {
		fill: var(--s-ok);
	}
	.top path {
		fill: var(--s-top);
	}
</style>

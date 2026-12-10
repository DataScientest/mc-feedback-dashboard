<script lang="ts" module>
	export interface StripPoint {
		date: string | null;
		average: number | null;
		masterclass?: string | null;
	}
</script>

<script lang="ts">
	/**
	 * Bande des sessions récentes, de la plus ancienne à la plus récente.
	 * Hauteur et couleur = note de la session sur l'échelle fixe ; chiffres
	 * affichés pour les sessions sous 4 et la dernière, le reste au survol.
	 */
	import { band, scalePercent, THRESHOLDS } from '$lib/grades';
	import { day, grade } from '$lib/format';
	import { t } from '$lib/i18n.svelte';

	let {
		points,
		label,
		height = 96,
		compact = false
	}: { points: StripPoint[]; label: string; height?: number; compact?: boolean } = $props();

	let active = $state<number | null>(null);
	const shown = $derived(points.filter((p) => p.average != null));
</script>

<div class="strip-wrap" class:compact>
	<div class="strip" style:--k={shown.length} style:height="{height}px" role="img" aria-label={label}>
		{#each shown as p, i (i)}
			{@const v = p.average!}
			<div
				class="col"
				onpointerenter={() => (active = i)}
				onpointerleave={() => (active = null)}
				role="presentation"
			>
				{#if !compact}
					<span class="n" class:hide={!(v < THRESHOLDS.low || i === shown.length - 1 || active === i)}>{grade(v, 1)}</span>
				{/if}
				<i class={band(v)} style:height="{Math.max(scalePercent(v), 4)}%"></i>
				{#if active === i && !compact}
					<span class="tip" aria-hidden="true">
						<b>{day(p.date)}</b>{#if p.masterclass}{p.masterclass}<br />{/if}{t(`${grade(v)} sur 5`, `${grade(v)} out of 5`)}
					</span>
				{/if}
			</div>
		{/each}
	</div>
	{#if !compact && shown.length}
		<div class="x" aria-hidden="true"><span>{day(shown[0]!.date)}</span><span>{day(shown[shown.length - 1]!.date)}</span></div>
	{/if}
</div>

<style>
	.strip {
		display: grid;
		grid-template-columns: repeat(var(--k), minmax(0, 1fr));
		align-items: end;
		gap: 3px;
	}

	.col {
		position: relative;
		display: flex;
		flex-direction: column;
		align-items: center;
		justify-content: flex-end;
		gap: 4px;
		height: 100%;
	}

	i {
		display: block;
		width: 100%;
		max-width: 22px;
		border-radius: 3px 3px 0 0;
	}

	.compact .strip {
		gap: 2px;
	}

	.compact i {
		max-width: 6px;
		border-radius: 1px;
	}

	.n {
		font: 600 10.5px / 1 var(--font-body);
		font-variant-numeric: tabular-nums;
		color: var(--ink-2);
		white-space: nowrap;
	}

	.n.hide {
		visibility: hidden;
	}

	.crit {
		background: var(--s-crit);
	}
	.watch {
		background: var(--s-watch);
	}
	.ok {
		background: var(--s-ok);
	}
	.top {
		background: var(--s-top);
	}

	.x {
		display: flex;
		justify-content: space-between;
		padding-top: 6px;
		border-top: 1px solid var(--line-strong);
		color: var(--muted);
		font-size: var(--text-caption);
	}

	.tip {
		position: absolute;
		bottom: calc(100% + 4px);
		left: 50%;
		z-index: 2;
		transform: translateX(-50%);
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
	}
</style>

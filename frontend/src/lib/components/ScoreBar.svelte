<script lang="ts">
	/**
	 * Barre à échelle fixe de 1 à 5 : la longueur encode la note, repères à 3, 4 et 4,8.
	 * Décorative pour les lecteurs d'écran quand la note est écrite à côté.
	 */
	import { band, SCALE_MARKS, scalePercent } from '$lib/grades';
	import { grade } from '$lib/format';
	import { t } from '$lib/i18n.svelte';

	let { value, labelled = false }: { value: number | null; labelled?: boolean } = $props();
</script>

<div
	class="bar"
	role={labelled ? 'img' : undefined}
	aria-label={labelled ? t(`${grade(value)} sur 5`, `${grade(value)} out of 5`) : undefined}
	aria-hidden={labelled ? undefined : 'true'}
>
	{#if value != null}
		<i class={band(value)} style:width="{scalePercent(value)}%"></i>
	{/if}
	{#each SCALE_MARKS as mark (mark)}
		<u style:left="{scalePercent(mark)}%"></u>
	{/each}
</div>

<style>
	.bar {
		position: relative;
		height: 10px;
		min-width: 64px;
		border-radius: var(--radius-xs);
		background: var(--t-ok);
	}

	i {
		position: absolute;
		inset: 0 auto 0 0;
		border-radius: var(--radius-xs);
		transition: width var(--dur-slow) var(--ease-out);
	}

	u {
		position: absolute;
		top: -3px;
		bottom: -3px;
		width: 1px;
		background: var(--ink);
		opacity: 0.32;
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
</style>

<script lang="ts">
	// Légende de l'échelle des notes, partagée par toutes les visualisations
	import type { Band } from '$lib/grades';
	import { t } from '$lib/i18n.svelte';

	const ITEMS: { band: Band; label: string }[] = $derived([
		{ band: 'crit', label: t('3 ou moins · critique', '3 or less · critical') },
		{ band: 'watch', label: t('moins de 4 · à surveiller', 'under 4 · to watch') },
		{ band: 'ok', label: t('4 à 4,8 · correct', '4 to 4.8 · fair') },
		{ band: 'top', label: t('4,8 et plus · excellent', '4.8 and above · excellent') }
	]);
</script>

<ul class="legend" aria-label={t('Échelle des notes', 'Rating scale')}>
	{#each ITEMS as item (item.band)}
		<li><i class={item.band}></i>{item.label}</li>
	{/each}
</ul>

<style>
	.legend {
		display: flex;
		flex-wrap: wrap;
		gap: var(--space-1) var(--space-4);
		margin: 0;
		padding: 0;
		list-style: none;
		font-size: var(--text-caption);
		color: var(--muted);
	}

	li {
		display: flex;
		align-items: center;
		gap: 6px;
	}

	i {
		width: 10px;
		height: 10px;
		border-radius: 3px;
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

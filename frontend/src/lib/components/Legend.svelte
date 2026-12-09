<script lang="ts">
	// Légende de l'échelle des notes, partagée par toutes les visualisations
	import type { Band } from '$lib/grades';

	const ITEMS: { band: Band; label: string }[] = [
		{ band: 'crit', label: '3 ou moins · critique' },
		{ band: 'watch', label: 'moins de 4 · à surveiller' },
		{ band: 'ok', label: '4 à 4,8 · correct' },
		{ band: 'top', label: '4,8 et plus · excellent' }
	];
</script>

<ul class="legend" aria-label="Échelle des notes">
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

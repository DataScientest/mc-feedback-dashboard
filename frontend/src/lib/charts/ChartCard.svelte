<script lang="ts">
	/**
	 * Cadre commun des graphiques : titre, légende courte, bascule vers la vue
	 * tableau (alternative accessible), état vide.
	 */
	import type { Snippet } from 'svelte';
	import Icon from '$components/Icon.svelte';
	import { t } from '$lib/i18n.svelte';

	interface Props {
		title: string;
		caption?: string;
		empty?: boolean;
		emptyText?: string;
		chart: Snippet;
		table: Snippet;
		footer?: Snippet;
	}

	let { title, caption, empty = false, emptyText, chart, table, footer }: Props =
		$props();
	const emptyShown = $derived(emptyText ?? t('Pas assez de données sur cette période.', 'Not enough data for this period.'));
	let showTable = $state(false);
	const id = `c-${Math.random().toString(36).slice(2, 9)}`;
</script>

<section class="chart-card" aria-labelledby="{id}-t">
	<div class="head">
		<div>
			<h3 id="{id}-t">{title}</h3>
			{#if caption}<p class="cap">{caption}</p>{/if}
		</div>
		{#if !empty}
			<button type="button" class="toggle" aria-pressed={showTable} onclick={() => (showTable = !showTable)}>
				<Icon name={showTable ? 'chevron-right' : 'table'} size={14} />
				{showTable ? t('Voir le graphique', 'Show chart') : t('Voir le tableau', 'Show table')}
			</button>
		{/if}
	</div>
	{#if empty}
		<p class="empty">{emptyShown}</p>
	{:else if showTable}
<!-- svelte-ignore a11y_no_noninteractive_tabindex -->
		<div class="table-wrap" tabindex="0" role="region" aria-label={t(`${title} : tableau`, `${title}: table`)}>{@render table()}</div>
	{:else}
		{@render chart()}
	{/if}
	{#if footer && !empty}<div class="foot">{@render footer()}</div>{/if}
</section>

<style>
	.chart-card {
		min-width: 0;
		padding: var(--space-4) var(--space-5);
		border: 1px solid var(--line);
		border-radius: var(--radius-lg);
		background: var(--surface);
	}

	.head {
		display: flex;
		align-items: flex-start;
		justify-content: space-between;
		gap: var(--space-3);
		margin-bottom: var(--space-3);
	}

	h3 {
		font-size: var(--text-title);
		font-weight: 600;
		line-height: 1.35;
	}

	.cap {
		margin-top: 2px;
		color: var(--muted);
		font-size: var(--text-caption);
	}

	.toggle {
		display: inline-flex;
		align-items: center;
		gap: 6px;
		flex: none;
		min-height: 28px;
		padding: 0 var(--space-2);
		border: 1px solid var(--line);
		border-radius: var(--radius-sm);
		background: var(--surface);
		color: var(--muted);
		font: 500 var(--text-caption) / 1 var(--font-body);
	}

	.toggle:hover {
		color: var(--ink);
		border-color: var(--line-strong);
	}

	.empty {
		padding: var(--space-8) 0;
		color: var(--muted);
		font-size: var(--text-meta);
		text-align: center;
	}

	.table-wrap {
		position: relative;
		max-height: 320px;
		overflow: auto;
	}

	.table-wrap :global(table) {
		font-size: var(--text-meta);
	}

	.table-wrap :global(th) {
		position: sticky;
		top: 0;
		background: var(--surface);
		padding: 6px 8px;
		border-bottom: 1px solid var(--line);
		color: var(--muted);
		font-weight: 500;
		text-align: left;
	}

	.table-wrap :global(td) {
		padding: 6px 8px;
		border-bottom: 1px solid var(--line);
	}

	.table-wrap :global(.r) {
		text-align: right;
	}

	.foot {
		display: flex;
		flex-wrap: wrap;
		justify-content: space-between;
		gap: var(--space-2) var(--space-4);
		margin-top: var(--space-3);
	}

	@media (max-width: 760px) {
		.chart-card {
			padding: var(--space-4);
		}
	}
</style>

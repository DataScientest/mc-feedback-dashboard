<script lang="ts">
	// Rangée de filtres au-dessus du contenu ; chaque filtre a son libellé visible
	import type { Snippet } from 'svelte';
	let { children, aside }: { children: Snippet; aside?: Snippet } = $props();
</script>

<div class="filters">
	<div class="items">{@render children()}</div>
	{#if aside}<div class="aside">{@render aside()}</div>{/if}
</div>

<style>
	.filters {
		display: flex;
		flex-wrap: wrap;
		align-items: flex-end;
		justify-content: space-between;
		gap: var(--space-4);
		margin-bottom: var(--space-6);
		padding: var(--space-4) var(--space-5);
		border: 1px solid var(--line);
		border-radius: var(--radius-lg);
		background: var(--surface);
	}

	.items {
		display: flex;
		flex-wrap: wrap;
		align-items: flex-end;
		gap: var(--space-4) var(--space-6);
		min-width: 0;
	}

	.items :global(.filter) {
		display: flex;
		flex-direction: column;
		gap: 6px;
		min-width: 0;
	}

	.items :global(.filter-label) {
		color: var(--ink-2);
		font-size: var(--text-caption);
		font-weight: 500;
	}

	.items :global(.field label) {
		font-size: var(--text-caption);
		line-height: 1.4;
	}

	.items :global(.filter-label) {
		line-height: 1.4;
	}

	.aside {
		display: flex;
		align-items: center;
		gap: var(--space-2);
	}

	@media (max-width: 760px) {
		.filters {
			padding: var(--space-4);
		}
	}
</style>

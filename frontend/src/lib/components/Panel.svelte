<script lang="ts">
	import type { Snippet } from 'svelte';

	let {
		title,
		headingLevel = 3,
		aside,
		children,
		padded = false,
		class: className = ''
	}: {
		title?: string;
		headingLevel?: 2 | 3;
		aside?: Snippet;
		children: Snippet;
		padded?: boolean;
		class?: string;
	} = $props();
</script>

<section class="panel {className}" class:padded>
	{#if title || aside}
		<div class="head">
			{#if title}<svelte:element this={`h${headingLevel}`}>{title}</svelte:element>{/if}
			{#if aside}<div class="aside">{@render aside()}</div>{/if}
		</div>
	{/if}
	{@render children()}
</section>

<style>
	.panel {
		background: var(--surface);
		border: 1px solid var(--line);
		border-radius: var(--radius-lg);
		min-width: 0;
	}

	.padded {
		padding-bottom: var(--space-4);
	}

	.head {
		display: flex;
		flex-wrap: wrap;
		align-items: center;
		justify-content: space-between;
		gap: var(--space-2) var(--space-4);
		padding: var(--space-4) var(--space-5) var(--space-3);
	}

	.head :global(h2),
	.head :global(h3) {
		font-size: var(--text-title);
		font-weight: 600;
		line-height: 1.35;
	}

	.aside {
		display: flex;
		flex-wrap: wrap;
		align-items: center;
		gap: var(--space-2);
	}

	@media (max-width: 760px) {
		.head {
			padding-inline: var(--space-4);
		}
	}
</style>

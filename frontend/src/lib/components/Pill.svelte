<script lang="ts">
	import type { Snippet } from 'svelte';

	let { tone = 'neutral', children }: { tone?: 'neutral' | 'watch'; children: Snippet } = $props();
</script>

<span class="pill {tone}">{@render children()}</span>

<style>
	.pill {
		display: inline-flex;
		align-items: center;
		gap: 4px;
		padding: 3px 8px;
		border: 1px solid var(--line-strong);
		border-radius: var(--radius-pill);
		color: var(--muted);
		font: 500 var(--text-caption) / 1.2 var(--font-body);
		white-space: nowrap;
	}

	.watch {
		border-color: #f3c3a6;
		background: var(--t-watch);
		color: var(--x-watch);
	}
</style>

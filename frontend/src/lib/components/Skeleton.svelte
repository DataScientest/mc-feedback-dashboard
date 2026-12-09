<script lang="ts">
	// Gabarit de chargement : garde la place du contenu, sans spinner au milieu
	let { lines = 3, height }: { lines?: number; height?: number } = $props();
</script>

<div class="skeleton" aria-hidden="true" style:height={height ? `${height}px` : undefined}>
	{#if !height}
		{#each Array.from({ length: lines }, (_, i) => i) as i (i)}
			<span style:width="{[92, 78, 64, 85, 70][i % 5]}%"></span>
		{/each}
	{/if}
</div>

<style>
	.skeleton {
		display: flex;
		flex-direction: column;
		gap: var(--space-3);
		padding: var(--space-4) var(--space-5);
	}

	.skeleton[style*='height'] {
		margin: var(--space-4) var(--space-5);
		padding: 0;
		border-radius: var(--radius-md);
		background: var(--surface-sunken);
		animation: pulse 1.6s var(--ease-in-out) infinite;
	}

	span {
		height: 12px;
		border-radius: var(--radius-xs);
		background: var(--surface-sunken);
		animation: pulse 1.6s var(--ease-in-out) infinite;
	}

	@keyframes pulse {
		50% {
			opacity: 0.55;
		}
	}
</style>

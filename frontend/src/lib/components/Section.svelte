<script lang="ts">
	import type { Snippet } from 'svelte';

	let {
		title,
		id,
		note,
		aside,
		children
	}: { title: string; id?: string; note?: string; aside?: Snippet; children: Snippet } = $props();

	const headingId = $derived(id ?? `s-${title.toLowerCase().replace(/[^a-z0-9]+/g, '-')}`);
</script>

<section class="section" aria-labelledby={headingId}>
	<div class="head">
		<h2 id={headingId}>{title}</h2>
		{#if note || aside}
			<div class="note">
				{#if note}<p>{note}</p>{/if}
				{#if aside}{@render aside()}{/if}
			</div>
		{/if}
	</div>
	{@render children()}
</section>

<style>
	.section + :global(.section),
	:global(.stats) + .section {
		margin-top: var(--space-10);
	}

	.head {
		display: flex;
		flex-wrap: wrap;
		align-items: baseline;
		justify-content: space-between;
		gap: var(--space-1) var(--space-4);
		margin-bottom: var(--space-3);
	}

	h2 {
		font-size: var(--text-section);
		font-weight: 600;
		letter-spacing: -0.01em;
		line-height: 1.3;
	}

	.note {
		display: flex;
		flex-wrap: wrap;
		align-items: baseline;
		gap: var(--space-3);
		color: var(--muted);
		font-size: var(--text-meta);
	}

	@media (max-width: 760px) {
		.section + :global(.section) {
			margin-top: var(--space-8);
		}
	}
</style>

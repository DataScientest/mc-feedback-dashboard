<script lang="ts">
	// Libellé + contrôle + aide/erreur, reliés pour les lecteurs d'écran
	import type { Snippet } from 'svelte';

	let {
		label,
		id,
		hint,
		error,
		children
	}: { label: string; id: string; hint?: string; error?: string | null; children: Snippet } = $props();
</script>

<div class="field" class:invalid={!!error}>
	<label for={id}>{label}</label>
	{@render children()}
	{#if error}
		<p class="error" id="{id}-error">{error}</p>
	{:else if hint}
		<p class="hint" id="{id}-hint">{hint}</p>
	{/if}
</div>

<style>
	.field {
		display: flex;
		flex-direction: column;
		gap: 6px;
		min-width: 0;
	}

	label {
		color: var(--ink-2);
		font-size: var(--text-meta);
		font-weight: 500;
	}

	.field :global(input:not([type='checkbox']):not([type='radio']):not([type='file'])),
	.field :global(select) {
		min-height: 38px;
		padding: 0 var(--space-3);
		border: 1px solid var(--line-strong);
		border-radius: var(--radius-md);
		background: var(--surface);
		color: var(--ink);
		font: 500 var(--text-body) var(--font-body);
		min-width: 0;
		transition: border-color var(--dur-fast) var(--ease-out);
	}

	.field :global(select) {
		appearance: none;
		padding-right: 32px;
		background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 16 16'%3E%3Cpath d='M4 6l4 4 4-4' fill='none' stroke='%2355556E' stroke-width='1.5' stroke-linecap='round'/%3E%3C/svg%3E");
		background-repeat: no-repeat;
		background-position: right 10px center;
		background-size: 14px;
	}

	.field :global(input:hover),
	.field :global(select:hover) {
		border-color: var(--muted);
	}

	.field :global(input:focus-visible),
	.field :global(select:focus-visible) {
		outline: 2px solid var(--focus);
		outline-offset: 0;
		border-color: var(--focus);
	}

	.invalid :global(input) {
		border-color: var(--danger);
	}

	.hint,
	.error {
		font-size: var(--text-caption);
		color: var(--muted);
	}

	.error {
		color: var(--danger-ink);
		font-weight: 500;
	}
</style>

<script lang="ts">
	// Sélection multiple des notes 1 à 5, chaque bouton à la couleur de sa tranche
	import { band } from '$lib/grades';
	import { t } from '$lib/i18n.svelte';

	let {
		value = $bindable(),
		label,
		onchange
	}: { value: number[]; label: string; onchange?: (v: number[]) => void } = $props();

	function toggle(g: number) {
		const next = value.includes(g) ? value.filter((x) => x !== g) : [...value, g].sort();
		// Au moins une note reste sélectionnée
		if (!next.length) return;
		value = next;
		onchange?.(next);
	}
</script>

<div class="toggles" role="group" aria-label={label}>
	{#each [1, 2, 3, 4, 5] as g (g)}
		<button type="button" class={band(g)} aria-pressed={value.includes(g)} onclick={() => toggle(g)}>
			<i aria-hidden="true"></i>{g}<span class="visually-hidden">{t(' sur 5', ' out of 5')}</span>
		</button>
	{/each}
</div>

<style>
	.toggles {
		display: inline-flex;
		flex-wrap: wrap;
		gap: 6px;
	}

	button {
		display: inline-flex;
		align-items: center;
		gap: 6px;
		min-width: 46px;
		min-height: 32px;
		padding: 0 var(--space-3);
		border: 1px solid var(--line-strong);
		border-radius: var(--radius-pill);
		background: var(--surface);
		color: var(--muted);
		font: 600 var(--text-meta) / 1 var(--font-body);
		font-variant-numeric: tabular-nums;
		transition:
			background-color var(--dur-fast) var(--ease-out),
			border-color var(--dur-fast) var(--ease-out);
	}

	button:hover {
		border-color: var(--muted);
		color: var(--ink);
	}

	i {
		width: 8px;
		height: 8px;
		border-radius: 2px;
		background: currentColor;
		opacity: 0.35;
	}

	button[aria-pressed='true'] {
		color: var(--ink);
		border-color: var(--ink);
	}

	button[aria-pressed='true'] i {
		opacity: 1;
	}

	.crit[aria-pressed='true'] i {
		background: var(--s-crit);
	}
	.watch[aria-pressed='true'] i {
		background: var(--s-watch);
	}
	.ok[aria-pressed='true'] i {
		background: var(--s-ok);
	}
	.top[aria-pressed='true'] i {
		background: var(--s-top);
	}
</style>

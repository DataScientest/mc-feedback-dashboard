<script lang="ts">
	// Langue de l'interface (FR/EN), posée sur le fond sombre du rail de navigation
	import { i18n, t, type Locale } from '$lib/i18n.svelte';

	const OPTIONS: { value: Locale; label: string; name: string }[] = [
		{ value: 'fr', label: 'FR', name: 'Français' },
		{ value: 'en', label: 'EN', name: 'English' }
	];
</script>

<div class="switch" role="group" aria-label={t("Langue de l'interface", 'Interface language')}>
	{#each OPTIONS as o (o.value)}
		<button
			type="button"
			lang={o.value}
			aria-label="{o.label} – {o.name}"
			aria-pressed={i18n.locale === o.value}
			title={o.name}
			onclick={() => i18n.set(o.value)}>{o.label}</button
		>
	{/each}
</div>

<style>
	.switch {
		display: inline-flex;
		gap: 2px;
		padding: 2px;
		border-radius: var(--radius-md);
		background: var(--rail-current);
	}

	button {
		min-width: 36px;
		min-height: 28px;
		padding: 0 var(--space-2);
		border: 0;
		border-radius: calc(var(--radius-md) - 2px);
		background: transparent;
		color: var(--rail-muted);
		font: inherit;
		font-size: var(--text-caption);
		font-weight: 600;
		letter-spacing: 0.04em;
		cursor: pointer;
	}

	button:hover {
		color: var(--rail-ink);
	}

	button[aria-pressed='true'] {
		background: var(--rail-ink);
		color: var(--rail);
	}

	button:focus-visible {
		outline: 2px solid var(--rail-ink);
		outline-offset: 1px;
	}
</style>

<script lang="ts">
	// Filtre de langue global, toujours visible : il s'applique à toutes les pages
	import { app } from '$lib/app-state.svelte';
	import type { Lang } from '$lib/types';
	import { t } from '$lib/i18n.svelte';

	const OPTIONS: { value: Lang; label: string; long: string }[] = $derived([
		{ value: 'ALL', label: t('Toutes', 'All'), long: t('Avis dans toutes les langues', 'Reviews in all languages') },
		{ value: 'FR', label: 'FR', long: t('Avis en français', 'Reviews in French') },
		{ value: 'EN', label: 'EN', long: t('Avis en anglais', 'Reviews in English') }
	]);
</script>

<div class="seg" role="group" aria-label={t('Langue des avis', 'Review language')}>
	{#each OPTIONS as o (o.value)}
		<button
			type="button"
			aria-pressed={app.lang === o.value}
			title={o.long}
			onclick={() => app.setLang(o.value)}
		>
			{o.label}
		</button>
	{/each}
</div>

<style>
	.seg {
		display: inline-flex;
		padding: 2px;
		border: 1px solid var(--line-strong);
		border-radius: var(--radius-pill);
		background: var(--surface);
	}

	button {
		min-height: 30px;
		padding: 0 var(--space-3);
		border: 0;
		border-radius: var(--radius-pill);
		background: none;
		color: var(--muted);
		font: 500 var(--text-meta) / 1 var(--font-body);
		transition:
			background-color var(--dur-fast) var(--ease-out),
			color var(--dur-fast) var(--ease-out);
	}

	button:hover {
		color: var(--ink);
	}

	button[aria-pressed='true'] {
		background: var(--ink);
		color: #fff;
	}
</style>

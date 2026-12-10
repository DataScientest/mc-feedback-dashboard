<script lang="ts">
	// Fenêtre des avis d'une fiche : période et avis négatifs seulement
	import Segmented from './Segmented.svelte';
	import Switch from './Switch.svelte';
	import { t } from '$lib/i18n.svelte';

	let {
		days = $bindable(),
		negativeOnly = $bindable(),
		onchange
	}: { days: number; negativeOnly: boolean; onchange: () => void } = $props();

</script>

<div class="window">
	<Segmented
		bind:value={days}
		label={t('Période des avis', 'Review period')}
		{onchange}
		options={[30, 90, 180, 365].map((d) => ({ value: d, label: d === 365 ? t('1 an', '1 yr') : t(`${d} j`, `${d} d`), title: t(`${d} derniers jours`, `Last ${d} days`) }))}
	/>
	<Switch bind:checked={negativeOnly} label={t('Avis de 3 ou moins seulement', 'Only reviews of 3 or less')} onchange={() => onchange()} />
</div>

<style>
	.window {
		display: flex;
		flex-wrap: wrap;
		align-items: center;
		gap: var(--space-3) var(--space-5);
		padding: var(--space-3) var(--space-5);
		border-bottom: 1px solid var(--line);
	}

	@media (max-width: 760px) {
		.window {
			padding-inline: var(--space-4);
		}
	}
</style>

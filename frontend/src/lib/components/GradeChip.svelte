<script lang="ts">
	// Note compacte « 4,71/5 » sur sa teinte de seuil ; le libellé du seuil est lu par les lecteurs d'écran
	import { band, BAND_LABEL } from '$lib/grades';
	import { grade as fmt } from '$lib/format';
	import { t } from '$lib/i18n.svelte';

	let { value, digits = 2 }: { value: number | null; digits?: 1 | 2 } = $props();
	const b = $derived(value == null ? null : band(value));
</script>

{#if value == null || b == null}
	<span class="chip none">–<span class="visually-hidden">{t('pas de note', 'no rating')}</span></span>
{:else}
	<span class="chip {b}"
		>{fmt(value, digits)}<small>/5</small><span class="visually-hidden">, {BAND_LABEL[b]}</span></span
	>
{/if}

<style>
	.chip {
		display: inline-flex;
		align-items: baseline;
		gap: 1px;
		padding: 3px 6px;
		border-radius: var(--radius-sm);
		font: 600 var(--text-meta) / 1 var(--font-body);
		font-variant-numeric: tabular-nums;
		white-space: nowrap;
	}

	/* Même encre que la note : le contraste AA tient sur chaque teinte */
	small {
		font-size: var(--text-caption);
		font-weight: 500;
	}

	.crit {
		background: var(--t-crit);
		color: var(--x-crit);
	}
	.watch {
		background: var(--t-watch);
		color: var(--x-watch);
	}
	.ok {
		background: var(--t-ok);
		color: var(--x-ok);
	}
	.top {
		background: var(--t-top);
		color: var(--x-top);
	}
	.none {
		color: var(--muted);
	}
</style>

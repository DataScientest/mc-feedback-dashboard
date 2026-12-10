<script lang="ts">
	// Gabarit de page pendant le premier chargement : un seul bloc, remplacé
	// d'un coup par les sections (aucun décalage du contenu déjà affiché).
	import Skeleton from './Skeleton.svelte';
	import { t } from '$lib/i18n.svelte';
</script>

<div class="page-skeleton" aria-busy="true">
	<span class="visually-hidden" role="status">{t('Chargement…', 'Loading…')}</span>
	<div class="panel"><Skeleton lines={5} /></div>
	<div class="panel"><Skeleton height={200} /></div>
</div>

<style>
	.page-skeleton {
		display: grid;
		gap: var(--space-6);
	}

	.panel {
		background: var(--surface);
		border: 1px solid var(--line);
		border-radius: var(--radius-lg);
	}
</style>

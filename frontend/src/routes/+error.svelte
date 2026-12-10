<script lang="ts">
	import { base } from '$app/paths';
	import { page } from '$app/state';
	import Button from '$components/Button.svelte';
	import PageHeader from '$components/PageHeader.svelte';
	import Panel from '$components/Panel.svelte';

	const notFound = $derived(page.status === 404);
</script>

<PageHeader title={notFound ? 'Page introuvable' : 'Une erreur est survenue'} dataTools={false} />

<Panel>
	<div class="body">
		<p>
			{#if notFound}
				Cette adresse ne correspond à aucune page du tableau de bord. Le lien est peut-être ancien ou mal recopié.
			{:else}
				{page.error?.message ?? "La page n'a pas pu s'afficher."}
			{/if}
		</p>
		<div class="actions">
			<Button href="{base}/" variant="primary">Aller au tableau de bord</Button>
			<Button href="{base}/animateurs">Voir les animateurs</Button>
		</div>
	</div>
</Panel>

<style>
	.body {
		padding: var(--space-5);
	}

	.actions {
		display: flex;
		flex-wrap: wrap;
		gap: var(--space-2);
		margin-top: var(--space-4);
	}
</style>

<script lang="ts">
	import { base } from '$app/paths';
	import { page } from '$app/state';
	import { t } from '$lib/i18n.svelte';
	import Button from '$components/Button.svelte';
	import PageHeader from '$components/PageHeader.svelte';
	import Panel from '$components/Panel.svelte';

	const notFound = $derived(page.status === 404);
</script>

<PageHeader title={notFound ? t('Page introuvable', 'Page not found') : t('Une erreur est survenue', 'Something went wrong')} dataTools={false} />

<Panel>
	<div class="body">
		<p>
			{#if notFound}
				{t(
					'Cette adresse ne correspond à aucune page du tableau de bord. Le lien est peut-être ancien ou mal recopié.',
					'This address does not match any dashboard page. The link may be outdated or mistyped.'
				)}
			{:else}
				{page.error?.message ?? t("La page n'a pas pu s'afficher.", 'The page could not be displayed.')}
			{/if}
		</p>
		<div class="actions">
			<Button href="{base}/" variant="primary">{t('Aller au tableau de bord', 'Go to dashboard')}</Button>
			<Button href="{base}/animateurs">{t('Voir les animateurs', 'View hosts')}</Button>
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

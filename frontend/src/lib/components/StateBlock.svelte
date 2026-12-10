<script lang="ts">
	/**
	 * États vides et d'erreur : dire ce qui se passe et quoi faire ensuite.
	 * - empty : rien à afficher avec les filtres actuels
	 * - no-data : aucune donnée importée (lien vers l'import)
	 * - error : échec du chargement (bouton Réessayer)
	 */
	import type { Snippet } from 'svelte';
	import { base } from '$app/paths';
	import type { ApiError } from '$lib/api';
	import Button from './Button.svelte';
	import Icon from './Icon.svelte';
	import { t } from '$lib/i18n.svelte';

	interface Props {
		kind?: 'empty' | 'no-data' | 'error';
		title?: string;
		message?: string;
		error?: ApiError | null;
		onretry?: () => void;
		compact?: boolean;
		children?: Snippet;
	}

	let { kind, title, message, error, onretry, compact = false, children }: Props = $props();

	const resolved = $derived(kind ?? (error?.isNoData ? 'no-data' : error ? 'error' : 'empty'));
	const heading = $derived(
		title ??
			(resolved === 'no-data'
				? t('Aucune donnée à afficher', 'No data to show')
				: resolved === 'error'
					? t('Chargement impossible', 'Could not load')
					: t('Rien à afficher', 'Nothing to show'))
	);
	const text = $derived(message ?? error?.message ?? '');
</script>

<div class="state {resolved}" class:compact role={resolved === 'error' ? 'alert' : undefined}>
	{#if resolved === 'error'}<Icon name="alert" size={18} />{:else}<Icon name="info" size={18} />{/if}
	<div class="body">
		<p class="title">{heading}</p>
		{#if text}<p class="msg">{text}</p>{/if}
		{#if children}{@render children()}{/if}
		{#if resolved === 'no-data' || (resolved === 'error' && onretry)}
			<div class="actions">
				{#if resolved === 'no-data'}
					<Button href="{base}/importer" variant="primary" size="sm" icon="upload">{t('Importer des fichiers', 'Import files')}</Button>
				{/if}
				{#if onretry && resolved === 'error'}
					<Button size="sm" icon="refresh" onclick={onretry}>{t('Réessayer', 'Retry')}</Button>
				{/if}
			</div>
		{/if}
	</div>
</div>

<style>
	.state {
		display: flex;
		gap: var(--space-3);
		padding: var(--space-6) var(--space-5);
		color: var(--muted);
	}

	.state.compact {
		padding: var(--space-4) var(--space-5);
	}

	.state :global(.icon) {
		margin-top: 1px;
		color: var(--muted);
	}

	.state.error :global(.icon) {
		color: var(--danger);
	}

	.title {
		color: var(--ink);
		font-weight: 600;
		font-size: var(--text-body);
	}

	.msg {
		margin-top: 2px;
		max-width: 64ch;
		font-size: var(--text-meta);
	}

	.actions {
		display: flex;
		flex-wrap: wrap;
		gap: var(--space-2);
		margin-top: var(--space-3);
	}
</style>

<script lang="ts">
	import type { Snippet } from 'svelte';
	import { app } from '$lib/app-state.svelte';
	import { dayTime } from '$lib/format';
	import Button from './Button.svelte';
	import LangFilter from './LangFilter.svelte';
	import { t } from '$lib/i18n.svelte';

	interface Props {
		title: string;
		subtitle?: string;
		crumbs?: { label: string; href?: string }[];
		/** false sur les pages sans données filtrables (import, Slack) */
		dataTools?: boolean;
		tools?: Snippet;
	}

	let { title, subtitle, crumbs = [], dataTools = true, tools }: Props = $props();
</script>

<svelte:head><title>{title} · {t('Qualité des masterclasses', 'Masterclass quality')}</title></svelte:head>

<header class="page-head">
	<div class="titles">
		{#if crumbs.length}
			<nav aria-label={t("Fil d'Ariane", 'Breadcrumb')}>
				<ol>
					{#each crumbs as c (c.label)}
						<li>{#if c.href}<a href={c.href}>{c.label}</a>{:else}{c.label}{/if}</li>
					{/each}
				</ol>
			</nav>
		{/if}
		<h1>{title}</h1>
		{#if subtitle}<p class="sub">{subtitle}</p>{/if}
	</div>
	<div class="tools">
		{#if dataTools}
			<p class="status">
				{#if app.session?.has_data && app.session.last_update}
					{t('Données du', 'Data from')} <b>{dayTime(app.session.last_update)}</b>
				{:else}
					{t('Aucune donnée importée', 'No data imported')}
				{/if}
			</p>
			<LangFilter />
			<Button icon="refresh" loading={app.refreshing.data} onclick={() => app.refresh('data')}>
				{app.refreshing.data ? t('Actualisation…', 'Refreshing…') : t('Actualiser', 'Refresh')}
			</Button>
		{/if}
		{#if tools}{@render tools()}{/if}
	</div>
</header>

<style>
	.page-head {
		display: flex;
		flex-wrap: wrap;
		align-items: flex-end;
		justify-content: space-between;
		gap: var(--space-4) var(--space-6);
		margin-bottom: var(--space-8);
	}

	.titles {
		min-width: 0;
	}

	ol {
		display: flex;
		flex-wrap: wrap;
		gap: 6px;
		margin: 0 0 6px;
		padding: 0;
		list-style: none;
		color: var(--muted);
		font-size: var(--text-meta);
	}

	li + li::before {
		content: '/';
		margin-right: 6px;
		color: var(--line-strong);
	}

	ol a {
		color: var(--muted);
	}

	h1 {
		font-size: var(--text-page);
		font-weight: 600;
		letter-spacing: -0.02em;
		line-height: 1.15;
		overflow-wrap: anywhere;
	}

	.sub {
		max-width: 56ch;
		margin-top: 6px;
		color: var(--muted);
	}

	.tools {
		display: flex;
		flex-wrap: wrap;
		align-items: center;
		gap: var(--space-3);
	}

	.status {
		color: var(--muted);
		font-size: var(--text-meta);
	}

	.status b {
		color: var(--ink);
		font-weight: 600;
	}

	@media (max-width: 760px) {
		.page-head {
			margin-bottom: var(--space-6);
		}

		h1 {
			font-size: 1.375rem;
		}

		.tools {
			width: 100%;
		}

		.status {
			flex-basis: 100%;
		}
	}
</style>

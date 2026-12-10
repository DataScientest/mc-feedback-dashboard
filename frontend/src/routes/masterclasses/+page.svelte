<script lang="ts">
	import { base } from '$app/paths';
	import { page } from '$app/state';
	import { api } from '$lib/api';
	import { resource } from '$lib/resource.svelte';
	import { plural } from '$lib/format';
	import { writeParams } from '$lib/url-state';
	import { t } from '$lib/i18n.svelte';
	import type { McListItem, MasterclassList } from '$lib/types';
	import PageHeader from '$components/PageHeader.svelte';
	import Panel from '$components/Panel.svelte';
	import FilterBar from '$components/FilterBar.svelte';
	import Field from '$components/Field.svelte';
	import GradeChip from '$components/GradeChip.svelte';
	import BarList from '$components/BarList.svelte';
	import Legend from '$components/Legend.svelte';
	import StateBlock from '$components/StateBlock.svelte';
	import Skeleton from '$components/Skeleton.svelte';

	const list = resource((signal) => api.get<MasterclassList>('/masterclasses', undefined, signal));

	let query = $state(page.url.searchParams.get('q') ?? '');
	const needle = $derived(query.trim().toLowerCase());
	const match = (m: McListItem) => !needle || m.name.toLowerCase().includes(needle);

	const groups = $derived([
		...(list.data?.poles ?? []).map((p) => ({ name: p.pole, average: p.average, items: p.masterclasses.filter(match) })),
		{ name: t('Autres masterclasses', 'Other masterclasses'), average: null, items: (list.data?.others ?? []).filter(match) }
	].filter((g) => g.items.length));
	const CAP = 15;
	const total = $derived(groups.reduce((n, g) => n + g.items.length, 0));

	const rows = (items: McListItem[]) =>
		items.map((m) => ({
			label: m.name,
			href: `${base}/masterclasses/${encodeURIComponent(m.name)}`,
			average: m.average,
			count: m.sessions
		}));

	let timer: ReturnType<typeof setTimeout> | undefined;
	// Un clic sur un résultat pendant le délai ne doit pas ramener sur la liste
	$effect(() => () => clearTimeout(timer));
	function onSearch() {
		clearTimeout(timer);
		timer = setTimeout(() => writeParams({ q: query.trim() || null }), 300);
	}
</script>

<PageHeader
	title="Masterclasses"
	subtitle={t(
		"Note de contenu de chaque masterclass sur tout l'historique, groupées par pôle",
		'Content rating of each masterclass over all history, grouped by department'
	)}
/>

<FilterBar>
	<Field label={t('Rechercher une masterclass', 'Search for a masterclass')} id="mc-q">
		<input id="mc-q" class="search" type="search" placeholder={t('Titre', 'Title')} bind:value={query} oninput={onSearch} autocomplete="off" />
	</Field>
	{#snippet aside()}
		{#if list.status === 'ready'}<p class="count" aria-live="polite">{plural(total, 'masterclass', 'masterclasses')}</p>{/if}
	{/snippet}
</FilterBar>

{#if list.status === 'loading'}
	<Panel><Skeleton lines={8} /></Panel>
{:else if list.status === 'error'}
	<Panel><StateBlock error={list.error} onretry={() => list.load()} /></Panel>
{:else if groups.length === 0}
	<Panel>
		<StateBlock kind="empty" title={needle
				? t(`Aucune masterclass ne correspond à « ${query.trim()} »`, `No masterclass matches “${query.trim()}”`)
				: t('Aucune masterclass', 'No masterclasses')} />
	</Panel>
{:else}
	<div class="legend"><Legend /></div>
	{#if groups.length > 1}
		<nav class="jump" aria-label={t('Aller à un pôle', 'Jump to a department')}>
			{#each groups as g, i (g.name)}<a href="#pole-{i}">{g.name} <span>{g.items.length}</span></a>{/each}
		</nav>
	{/if}
	{#each groups as g, i (g.name)}
		<section class="pole" aria-labelledby="pole-{i}">
			<div class="pole-h">
				<h2 id="pole-{i}">{g.name} <span>{g.items.length}</span></h2>
				{#if g.average != null}<p>{t('Moyenne du pôle', 'Department average')} <GradeChip value={g.average} /></p>{/if}
			</div>
			<Panel>
				<div class="pad-top"><BarList nameHeader="Masterclass" limit={needle ? undefined : CAP} rows={rows(g.items)} /></div>
			</Panel>
		</section>
	{/each}
{/if}

<style>
	.search {
		width: min(320px, 100%);
	}

	.count {
		color: var(--muted);
		font-size: var(--text-meta);
	}

	.legend {
		margin-bottom: var(--space-5);
	}

	.jump {
		display: flex;
		flex-wrap: wrap;
		gap: var(--space-2);
		margin-bottom: var(--space-6);
	}

	.jump a {
		display: inline-flex;
		align-items: center;
		gap: 6px;
		min-height: 28px;
		padding: 0 var(--space-3);
		border: 1px solid var(--line-strong);
		border-radius: var(--radius-md);
		background: var(--surface);
		color: var(--ink);
		font-size: var(--text-meta);
		text-decoration: none;
	}

	.jump a:hover {
		border-color: var(--ink);
	}

	.jump a span {
		color: var(--muted);
	}

	.pole {
		scroll-margin-top: var(--space-6);
	}

	.pole + .pole {
		margin-top: var(--space-8);
	}

	.pole-h {
		display: flex;
		flex-wrap: wrap;
		align-items: baseline;
		justify-content: space-between;
		gap: var(--space-2) var(--space-4);
		margin-bottom: var(--space-3);
	}

	h2 {
		font-size: var(--text-section);
		font-weight: 600;
		letter-spacing: -0.01em;
	}

	h2 span {
		margin-left: 4px;
		color: var(--muted);
		font: 500 var(--text-meta) var(--font-body);
	}

	.pole-h p {
		display: inline-flex;
		align-items: center;
		gap: var(--space-2);
		color: var(--muted);
		font-size: var(--text-meta);
	}

	.pad-top {
		padding-top: var(--space-4);
	}
</style>

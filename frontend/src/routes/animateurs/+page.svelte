<script lang="ts">
	import { base } from '$app/paths';
	import { page } from '$app/state';
	import { api } from '$lib/api';
	import { resource } from '$lib/resource.svelte';
	import { personLabel, plural } from '$lib/format';
	import { t } from '$lib/i18n.svelte';
	import { writeParams } from '$lib/url-state';
	import type { AnimateurList } from '$lib/types';
	import PageHeader from '$components/PageHeader.svelte';
	import Panel from '$components/Panel.svelte';
	import FilterBar from '$components/FilterBar.svelte';
	import Field from '$components/Field.svelte';
	import Switch from '$components/Switch.svelte';
	import GradeChip from '$components/GradeChip.svelte';
	import StateBlock from '$components/StateBlock.svelte';
	import Legend from '$components/Legend.svelte';
	import Skeleton from '$components/Skeleton.svelte';
	import SessionStrip from '$lib/charts/SessionStrip.svelte';

	const list = resource((signal) => api.get<AnimateurList>('/animateurs', { recent: 10 }, signal));

	let query = $state(page.url.searchParams.get('q') ?? '');
	let activeOnly = $state(page.url.searchParams.get('actifs') === '1');

	const needle = $derived(query.trim().toLowerCase());
	const groups = $derived(
		(list.data?.roles ?? [])
			.map((g) => ({
				role: g.role,
				people: g.animateurs.filter((a) => (!needle || a.email.toLowerCase().includes(needle)) && (!activeOnly || a.active))
			}))
			.filter((g) => g.people.length)
	);
	const CAP = 15;
	let open = $state<Record<string, boolean>>({});
	const anchor = (role: string) => 'role-' + role.toLowerCase().normalize('NFD').replace(/[^a-z0-9]+/g, '-');
	const total = $derived(groups.reduce((n, g) => n + g.people.length, 0));
	const days = $derived(list.data?.active_window_days ?? 30);

	let timer: ReturnType<typeof setTimeout> | undefined;
	// Un clic sur un résultat pendant le délai ne doit pas ramener sur la liste
	$effect(() => () => clearTimeout(timer));
	function onSearch() {
		clearTimeout(timer);
		timer = setTimeout(() => writeParams({ q: query.trim() || null }), 300);
	}
</script>

<PageHeader
	title={t('Animateurs', 'Hosts')}
	subtitle={t('Tous les animateurs, groupés par rôle, avec leurs 10 dernières sessions', 'All hosts, grouped by role, with their last 10 sessions')}
/>

<FilterBar>
	<Field label={t('Rechercher un animateur', 'Search for a host')} id="anim-q">
		<input id="anim-q" class="search" type="search" placeholder={t('Nom ou adresse', 'Name or email')} bind:value={query} oninput={onSearch} autocomplete="off" />
	</Field>
	<div class="filter">
		<span class="filter-label">{t('Activité', 'Activity')}</span>
		<Switch bind:checked={activeOnly} label={t(`Actifs ces ${days} derniers jours`, `Active in the last ${days} days`)} onchange={() => writeParams({ actifs: activeOnly ? 1 : null })} />
	</div>
	{#snippet aside()}
		{#if list.status === 'ready'}<p class="count" aria-live="polite">{plural(total, t('animateur', 'host'), t('animateurs', 'hosts'))}</p>{/if}
	{/snippet}
</FilterBar>

{#if list.status === 'loading'}
	<Panel><Skeleton lines={8} /></Panel>
{:else if list.status === 'error'}
	<Panel><StateBlock error={list.error} onretry={() => list.load()} /></Panel>
{:else if groups.length === 0}
	<Panel>
		<StateBlock
			kind="empty"
			title={needle
				? t(`Aucun animateur ne correspond à « ${query.trim()} »`, `No host matches “${query.trim()}”`)
				: t('Aucun animateur', 'No hosts')}
			message={activeOnly
				? t(
						`Désactivez le filtre « actifs » pour voir aussi les animateurs sans session depuis ${days} jours.`,
						`Turn off the “active” filter to also see hosts with no session in the last ${days} days.`
					)
				: undefined}
		/>
	</Panel>
{:else}
	<div class="legend-row">
		<p class="cap">
			{t(
				"Dix dernières sessions de chaque animateur : une barre par session, hauteur et couleur selon sa note d'animation (échelle de 1 à 5).",
				"Each host's last ten sessions: one bar per session, height and colour by its hosting rating (1 to 5 scale)."
			)}
		</p>
		<Legend />
	</div>
	{#if groups.length > 1}
		<nav class="jump" aria-label={t('Aller à un rôle', 'Jump to a role')}>
			{#each groups as g (g.role)}<a href="#{anchor(g.role)}">{g.role} <span>{g.people.length}</span></a>{/each}
		</nav>
	{/if}
	{#each groups as g (g.role)}
		{@const capped = !needle && g.people.length > CAP && !open[g.role]}
		<section class="role" aria-labelledby={anchor(g.role)}>
			<h2 id={anchor(g.role)}>{g.role} <span>{g.people.length}</span></h2>
			<Panel>
				<table>
					<thead>
						<tr>
							<th scope="col">{t('Animateur', 'Host')}</th>
							<th scope="col" class="strip-col">{t('10 dernières sessions', 'Last 10 sessions')}</th>
							<th scope="col" class="r"><span aria-hidden="true">{t(`Note ${days} j`, `${days}-day rating`)}</span><span class="visually-hidden"
									>{t(`Note sur ${days} jours`, `Rating over ${days} days`)}</span
								></th>
						</tr>
					</thead>
					<tbody>
						{#each capped ? g.people.slice(0, CAP) : g.people as a (a.email)}
							<tr class:inactive={!a.active}>
								<th scope="row">
									<a href="{base}/animateurs/{encodeURIComponent(a.email)}">{personLabel(a.email)}</a>
									{#if !a.active}<span class="tag">{t(`sans session depuis ${days} jours`, `no session in the last ${days} days`)}</span>{/if}
									{#if a.recent_sessions.length}
										<span class="mob-strip" aria-hidden="true">
											<SessionStrip points={a.recent_sessions} compact height={18} label="" />
										</span>
									{/if}
								</th>
								<td class="strip-col">
									{#if a.recent_sessions.length}
										<SessionStrip
											points={a.recent_sessions}
											compact
											height={22}
											label={t(
												`${a.recent_sessions.length} dernières sessions de ${personLabel(a.email)}`,
												`Last ${a.recent_sessions.length} sessions of ${personLabel(a.email)}`
											)}
										/>
									{/if}
								</td>
								<td class="r"><GradeChip value={a.average_30d} /></td>
							</tr>
						{/each}
					</tbody>
				</table>
				{#if !needle && g.people.length > CAP}
					<button class="more" type="button" aria-expanded={!capped} onclick={() => (open[g.role] = !open[g.role])}>
						{capped ? t(`Voir les ${g.people.length - CAP} autres`, `Show ${g.people.length - CAP} more`) : t('Réduire la liste', 'Show less')}
					</button>
				{/if}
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

	.legend-row {
		display: flex;
		flex-wrap: wrap;
		align-items: center;
		justify-content: space-between;
		gap: var(--space-2) var(--space-5);
		margin-bottom: var(--space-4);
	}

	.cap {
		color: var(--muted);
		font-size: var(--text-caption);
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

	.more {
		display: block;
		width: 100%;
		padding: var(--space-3) var(--space-5);
		border: 0;
		border-top: 1px solid var(--line);
		border-radius: 0 0 var(--radius-lg) var(--radius-lg);
		background: none;
		color: var(--ink);
		font: 500 var(--text-meta) var(--font-body);
		text-align: left;
		text-decoration: underline;
		text-decoration-color: var(--line-strong);
		text-underline-offset: 3px;
	}

	.more:hover {
		background: var(--ground);
	}

	.mob-strip {
		display: none;
	}

	.role {
		scroll-margin-top: var(--space-6);
	}

	.role + .role {
		margin-top: var(--space-8);
	}

	h2 {
		margin-bottom: var(--space-3);
		font-size: var(--text-section);
		font-weight: 600;
		letter-spacing: -0.01em;
	}

	h2 span {
		margin-left: 4px;
		color: var(--muted);
		font: 500 var(--text-meta) var(--font-body);
	}

	table {
		font-size: var(--text-table);
	}

	th,
	td {
		padding: 7px var(--space-3);
		border-top: 1px solid var(--line);
		text-align: left;
		vertical-align: middle;
	}

	thead th {
		border-top: 0;
		padding-top: var(--space-3);
		color: var(--muted);
		font-size: var(--text-caption);
		font-weight: 500;
	}

	th:first-child {
		padding-left: var(--space-5);
	}

	th:last-child,
	td:last-child {
		padding-right: var(--space-5);
	}

	tbody th {
		font-weight: 500;
		overflow-wrap: anywhere;
	}

	.inactive a {
		color: var(--muted);
	}

	.tag {
		display: block;
		color: var(--muted);
		font-size: var(--text-caption);
		font-weight: 400;
	}

	.strip-col {
		width: 200px;
	}

	.r {
		width: 120px;
		text-align: right;
	}

	@media (max-width: 560px) {
		.strip-col {
			display: none;
		}

		.mob-strip {
			display: block;
			max-width: 160px;
			margin-top: 6px;
		}

		th:first-child {
			padding-left: var(--space-4);
		}

		th:last-child,
		td:last-child {
			padding-right: var(--space-4);
		}
	}
</style>

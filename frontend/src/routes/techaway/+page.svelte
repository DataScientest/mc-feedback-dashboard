<script lang="ts">
	import { base } from '$app/paths';
	import { api } from '$lib/api';
	import { app } from '$lib/app-state.svelte';
	import { firstLoad, resource } from '$lib/resource.svelte';
	import { band, BAND_LABEL } from '$lib/grades';
	import { count, grade } from '$lib/format';
	import type { TechAway } from '$lib/types';
	import { t } from '$lib/i18n.svelte';
	import PageHeader from '$components/PageHeader.svelte';
	import PageSkeleton from '$components/PageSkeleton.svelte';
	import Panel from '$components/Panel.svelte';
	import Legend from '$components/Legend.svelte';
	import BarList from '$components/BarList.svelte';
	import Button from '$components/Button.svelte';
	import StateBlock from '$components/StateBlock.svelte';
	import Skeleton from '$components/Skeleton.svelte';

	const ta = resource((signal) => api.get<TechAway>('/techaway', undefined, signal));
	const verticals = $derived(ta.data?.verticals ?? []);
	// Nombre de colonnes TP : le plus grand numéro de TP présent
	const tpCount = $derived(
		Math.max(0, ...verticals.flatMap((v) => v.levels.flatMap((l) => l.tps.map((t) => t.tp))))
	);
	// Données partielles : des avis TechAway existent mais aucun n'est rattaché à un TP
	const noTpData = $derived(verticals.every((v) => v.levels.every((l) => l.tps.every((t) => t.grades === 0))));

	// Sans aucune donnée par TP, on ne montre pas un mur de cases vides : niveaux seulement
	const tps = $derived(noTpData ? [] : Array.from({ length: tpCount }, (_, i) => i + 1));

	const loaded = firstLoad(() => [ta]);
</script>

<PageHeader title="TechAway" subtitle={t('Note de contenu par verticale, niveau et TP', 'Content rating by vertical, level and lab')}>
	{#snippet tools()}
		<Button icon="refresh" loading={app.refreshing.techaway} onclick={() => app.refresh('techaway')}>
			{app.refreshing.techaway ? t('Téléchargement…', 'Downloading…') : t('Télécharger les données TechAway', 'Download TechAway data')}
		</Button>
	{/snippet}
</PageHeader>

{#if !loaded.done}
	<PageSkeleton />
{:else if ta.status === 'error'}
	<Panel><StateBlock error={ta.error} onretry={() => ta.load()} /></Panel>
{:else if !ta.data?.available || verticals.length === 0}
	<Panel>
		<StateBlock
			kind="empty"
			title={t('Aucune donnée TechAway', 'No TechAway data')}
			message={t(
				'Téléchargez les exports TechAway depuis Nexus, ou importez les fichiers CSV TechAway.',
				'Download the TechAway exports from Nexus, or import the TechAway CSV files.'
			)}
		>
			<Button size="sm" variant="primary" loading={app.refreshing.techaway} onclick={() => app.refresh('techaway')}>
				{t('Télécharger les données TechAway', 'Download TechAway data')}
			</Button>
		</StateBlock>
	</Panel>
{:else}
	<div class="grid">
		<Panel title={t('Niveau × TP', 'Level × lab')} headingLevel={2}>
			{#snippet aside()}<Legend />{/snippet}
			{#if noTpData}
				<p class="partial" role="status">
					{t(
						"Aucune réponse rattachée à un TP : les exports TechAway par TP n'ont pas encore été téléchargés ou importés. Les moyennes par verticale ci-contre portent sur les autres avis classés dans ces verticales.",
						'No responses linked to a lab: the per-lab TechAway exports have not been downloaded or imported yet. The per-vertical averages alongside cover the other reviews filed under these verticals.'
					)}
				</p>
			{/if}
			<!-- Zone défilante en mobile : atteignable au clavier pour défiler -->
			<!-- svelte-ignore a11y_no_noninteractive_tabindex -->
			<div class="scroll" tabindex="0" role="region" aria-label={t('Notes par niveau et TP', 'Ratings by level and lab')}>
				<table class="heat">
					<caption class="visually-hidden">
						{t(
							"Note moyenne du contenu par verticale, niveau et TP. Les cases vides n'ont reçu aucune réponse.",
							'Average content rating by vertical, level and lab. Empty cells received no responses.'
						)}
					</caption>
					<thead>
						<tr>
							<th scope="col"><span class="visually-hidden">{t('Verticale et niveau', 'Vertical and level')}</span></th>
							{#each tps as tp (tp)}<th scope="col">{t(`TP ${tp}`, `Lab ${tp}`)}</th>{/each}
							<th scope="col" class="avg">{t('Niveau', 'Level')}</th>
						</tr>
					</thead>
					<tbody>
						{#each verticals as v (v.name)}
							{#each v.levels as l, i (l.code)}
								<tr class:vstart={i === 0}>
									<th scope="row">
										{#if i === 0}{v.name}{:else}<span class="visually-hidden">{v.name}</span>{/if}
										<small>{l.code}</small>
									</th>
									{#each tps as tp (tp)}
										{@const cell = l.tps.find((t) => t.tp === tp)}
										{#if cell && cell.average != null}
											<td class={band(cell.average)}>
												<a href="{base}/masterclasses/{encodeURIComponent(cell.masterclass)}" title="{cell.masterclass} · {count(cell.grades)} {t('notes', 'ratings')} · {BAND_LABEL[band(cell.average)]}"
													>{grade(cell.average)}<span class="visually-hidden"
														>{t(
															`, ${BAND_LABEL[band(cell.average)]}, ${count(cell.grades)} notes, TP ${tp} : voir la masterclass`,
															`, ${BAND_LABEL[band(cell.average)]}, ${count(cell.grades)} ratings, lab ${tp}: see the masterclass`
														)}</span
													></a
												>
											</td>
										{:else}
											<td class="na"><span aria-hidden="true">–</span><span class="visually-hidden">{t('aucune réponse', 'no responses')}</span></td>
										{/if}
									{/each}
									<td class="avg">{grade(l.average)}</td>
								</tr>
							{/each}
						{/each}
					</tbody>
				</table>
			</div>
		</Panel>

		<Panel title={t('Par verticale', 'By vertical')} headingLevel={2}>
			<p class="cap">{t('Moyenne de toutes les réponses, échelle fixe de 1 à 5', 'Average of all responses, fixed 1 to 5 scale')}</p>
			<BarList
				nowrapName
				nameHeader={t('Verticale', 'Vertical')}
				countUnit={[t('niveau', 'level'), t('niveaux', 'levels')]}
				rows={verticals.map((v) => ({ label: v.name, average: v.average, count: v.levels.length }))}
			/>
		</Panel>
	</div>
{/if}

<style>
	.grid {
		display: grid;
		grid-template-columns: minmax(0, 3fr) minmax(0, 2fr);
		gap: var(--space-5);
		align-items: start;
	}

	.scroll {
		/* Contient aussi les libellés .visually-hidden (position absolue) */
		position: relative;
		overflow-x: auto;
		padding: 0 var(--space-5) var(--space-5);
	}

	.heat {
		border-collapse: separate;
		border-spacing: 3px;
		font-size: var(--text-table);
		font-variant-numeric: tabular-nums;
	}

	.heat th {
		padding: 4px 8px;
		color: var(--muted);
		font-size: var(--text-caption);
		font-weight: 500;
		text-align: center;
		white-space: nowrap;
	}

	.heat tbody th {
		color: var(--ink);
		font-size: var(--text-meta);
		font-weight: 600;
		text-align: left;
	}

	.heat tbody th small {
		margin-left: 4px;
		color: var(--muted);
		font-size: var(--text-caption);
		font-weight: 500;
	}

	.vstart > * {
		border-top: 6px solid transparent;
	}

	.heat td {
		min-width: 56px;
		height: 34px;
		border-radius: var(--radius-sm);
		font-weight: 600;
		text-align: center;
	}

	/* Toute la case mène à la fiche du TP, dans l'encre de sa teinte */
	.heat td a {
		display: grid;
		place-items: center;
		min-height: 34px;
		border-radius: inherit;
		color: inherit;
		text-decoration: none;
	}

	.heat td a:hover {
		text-decoration: underline;
		text-underline-offset: 3px;
	}

	.crit {
		background: var(--t-crit);
		color: var(--x-crit);
	}
	.watch {
		background: var(--heat-watch);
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

	.na {
		background: var(--surface-sunken);
		color: var(--muted);
		font-weight: 400;
	}

	td.avg {
		color: var(--ink);
		background: none;
	}

	th.avg,
	td.avg {
		border-left: 1px solid var(--line);
	}

	.partial {
		margin: 0 var(--space-5) var(--space-4);
		padding: var(--space-3) var(--space-4);
		border-radius: var(--radius-md);
		background: var(--t-watch);
		color: var(--x-watch);
		font-size: var(--text-meta);
	}

	.cap {
		padding: 0 var(--space-5) var(--space-3);
		color: var(--muted);
		font-size: var(--text-caption);
	}

	@media (max-width: 1100px) {
		.grid {
			grid-template-columns: minmax(0, 1fr);
		}
	}

	@media (max-width: 760px) {
		.scroll {
			padding-inline: var(--space-4);
		}
	}
</style>

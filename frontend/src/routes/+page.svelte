<script lang="ts">
	import { base } from '$app/paths';
	import { api } from '$lib/api';
	import { firstLoad, resource } from '$lib/resource.svelte';
	import { count, grade, longDay, personLabel, plural, weekLabel } from '$lib/format';
	import { describeSeries, weekPoints } from '$lib/periods';
	import type { Dashboard, Distribution, WeeklyTrend } from '$lib/types';
	import PageHeader from '$components/PageHeader.svelte';
	import PageSkeleton from '$components/PageSkeleton.svelte';
	import Section from '$components/Section.svelte';
	import Panel from '$components/Panel.svelte';
	import Review from '$components/Review.svelte';
	import Stats, { type StatItem } from '$components/Stats.svelte';
	import StateBlock from '$components/StateBlock.svelte';
	import Skeleton from '$components/Skeleton.svelte';
	import Pill from '$components/Pill.svelte';
	import Legend from '$components/Legend.svelte';
	import AnimatorBoard from '$components/AnimatorBoard.svelte';
	import ChartCard from '$lib/charts/ChartCard.svelte';
	import LineChart from '$lib/charts/LineChart.svelte';
	import Histogram from '$lib/charts/Histogram.svelte';
	import { t } from '$lib/i18n.svelte';

	const board = resource((signal) => api.get<Dashboard>('/dashboard', undefined, signal));
	const trend = resource((signal) => api.get<WeeklyTrend>('/trends/weekly', { weeks: 12 }, signal));
	const dist = resource((signal) => api.get<Distribution>('/grades/distribution', { days: 30 }, signal));

	const VISIBLE_GROUPS = 4;
	let showAll = $state(false);

	const groups = $derived(board.data?.negative_feedback ?? []);
	const shownGroups = $derived(showAll ? groups : groups.slice(0, VISIBLE_GROUPS));
	const hidden = $derived(groups.slice(VISIBLE_GROUPS));
	const negTotal = $derived(groups.reduce((n, g) => n + g.negative_count, 0));

	// Chiffres clés : deux dernières semaines complètes (la semaine en cours est partielle)
	const complete = $derived((trend.data?.weeks ?? []).filter((w) => w.complete));
	const thisWeek = $derived(complete.at(-1));
	const prevWeek = $derived(complete.at(-2));

	function delta(cur: number | null | undefined, prev: number | null | undefined, digits: number, lowerIsBetter: boolean | null) {
		if (cur == null || prev == null) return undefined;
		const diff = Number((cur - prev).toFixed(digits));
		const direction = diff > 0 ? 'up' : diff < 0 ? 'down' : 'flat';
		const good = lowerIsBetter === null || diff === 0 ? null : lowerIsBetter ? diff < 0 : diff > 0;
		const text =
			diff === 0 ? t('stable', 'unchanged') : digits ? Math.abs(diff).toFixed(digits).replace('.', t(',', '.')) : count(Math.abs(diff));
		const prevText = digits ? grade(prev) : count(prev);
		return {
			direction: direction as 'up' | 'down' | 'flat',
			good,
			text,
			label:
				diff === 0
					? t(`stable par rapport à ${prevText}`, `unchanged from ${prevText}`)
					: t(
							`${diff > 0 ? 'en hausse' : 'en baisse'} de ${text} par rapport à ${prevText}`,
							`${diff > 0 ? 'up' : 'down'} ${text} from ${prevText}`
						)
		};
	}

	const stats = $derived<StatItem[]>(
		thisWeek
			? [
					{
						label: t("Note d'animation moyenne", 'Average hosting rating'),
						value: grade(thisWeek.average),
						unit: '/5',
						delta: delta(thisWeek.average, prevWeek?.average, 2, false),
						note: prevWeek ? t(`contre ${grade(prevWeek.average)}`, `vs ${grade(prevWeek.average)}`) : undefined
					},
					{
						label: t('Sessions animées', 'Sessions hosted'),
						value: count(thisWeek.sessions),
						delta: delta(thisWeek.sessions, prevWeek?.sessions, 0, null),
						note: prevWeek ? t(`contre ${count(prevWeek.sessions)}`, `vs ${count(prevWeek.sessions)}`) : undefined
					},
					{
						label: t('Notes de 3 ou moins', 'Ratings of 3 or below'),
						value: count(thisWeek.low_grades),
						unit: t(`sur ${count(thisWeek.grades)}`, `of ${count(thisWeek.grades)}`),
						delta: delta(thisWeek.low_grades, prevWeek?.low_grades, 0, true),
						note: prevWeek ? t(`contre ${count(prevWeek.low_grades)}`, `vs ${count(prevWeek.low_grades)}`) : undefined
					}
				]
			: []
	);

	const points = $derived(weekPoints(trend.data?.weeks ?? []));
	const pct = (n: number, total: number) => (total ? Math.round((n / total) * 100) : 0);

	const loaded = firstLoad(() => [board, trend, dist]);
</script>

<PageHeader title={t('Tableau de bord', 'Dashboard')} subtitle={longDay(new Date().toISOString())} />

{#if loaded.done}
	<Section
		title={t('À traiter cette semaine', 'To review this week')}
		note={board.status === 'ready'
			? groups.length
				? t(
						`${plural(negTotal, 'avis', 'avis')} de 3 ou moins sur ${plural(groups.length, 'masterclass', 'masterclasses')}, 7 derniers jours`,
						`${plural(negTotal, 'review', 'reviews')} of 3 or below across ${plural(groups.length, 'masterclass', 'masterclasses')}, last 7 days`
					)
				: t('7 derniers jours', 'Last 7 days')
			: undefined}
	>
		<Panel>
			{#if board.status === 'loading'}
				<Skeleton lines={5} />
			{:else if board.status === 'error'}
				<StateBlock error={board.error} onretry={() => board.load()} />
			{:else if groups.length === 0}
				<StateBlock
					kind="empty"
					title={t('Aucun avis de 3 ou moins ces 7 derniers jours', 'No reviews of 3 or below in the last 7 days')}
					message={t(
						"Les commentaires négatifs de la semaine apparaîtront ici dès qu'il y en aura.",
						"This week's negative comments will appear here as soon as there are any."
					)}
				/>
			{:else}
				{#each shownGroups as g (g.masterclass)}
					<section class="group" aria-label={g.masterclass}>
						<div class="group-h">
							<a href="{base}/masterclasses/{encodeURIComponent(g.masterclass)}">{g.masterclass}</a>
							<span>{t(
								`${plural(g.negative_count, 'avis', 'avis')} de 3 ou moins · ${plural(g.sessions_30d, 'session', 'sessions')} sur 30 jours`,
								`${plural(g.negative_count, 'review', 'reviews')} of 3 or below · ${plural(g.sessions_30d, 'session', 'sessions')} over 30 days`
							)}</span>
						</div>
						{#each g.comments as c (c.user_id + c.meeting_id)}
							<Review
								comment={c.comment}
								grade={c.content_grade}
								gradeLabel={t('Note de la masterclass', 'Masterclass rating')}
								date={c.date}
								meetingId={c.meeting_id}
								learner={c.user_fullname}
								learnerId={c.user_id}
								meta={[{ label: t(`Animé par ${personLabel(c.animator)}`, `Hosted by ${personLabel(c.animator)}`), href: `${base}/animateurs/${encodeURIComponent(c.animator)}` }]}
							/>
						{/each}
					</section>
				{/each}
				{#if hidden.length}
					<button class="more" type="button" aria-expanded={showAll} onclick={() => (showAll = !showAll)}>
						{showAll
							? t('Réduire la liste', 'Show less')
							: t(
									`Voir les ${plural(hidden.reduce((n, g) => n + g.negative_count, 0), 'avis', 'avis')} des ${plural(hidden.length, 'autre masterclass', 'autres masterclasses')}`,
									`Show ${plural(hidden.reduce((n, g) => n + g.negative_count, 0), 'review', 'reviews')} from ${plural(hidden.length, 'other masterclass', 'other masterclasses')}`
								)}
					</button>
				{/if}
			{/if}
		</Panel>
	</Section>

	<Section
		title={t('La semaine en chiffres', 'The week in numbers')}
		note={thisWeek
			? t(
					`Semaine du ${weekLabel(thisWeek.start)}${prevWeek ? `, comparée à celle du ${weekLabel(prevWeek.start)}` : ''}`,
					`Week of ${weekLabel(thisWeek.start)}${prevWeek ? `, compared with the week of ${weekLabel(prevWeek.start)}` : ''}`
				)
			: undefined}
	>
		{#if trend.status === 'loading'}
			<Panel><Skeleton lines={2} /></Panel>
		{:else if trend.status === 'error'}
			<Panel><StateBlock error={trend.error} onretry={() => trend.load()} /></Panel>
		{:else if !thisWeek || thisWeek.grades === 0}
			<Panel><StateBlock
				kind="empty"
				title={t('Aucune note la semaine dernière', 'No ratings last week')}
				message={t(
					"Les chiffres de la semaine s'affichent dès qu'une semaine complète contient des notes.",
					'Weekly figures appear once a full week has ratings.'
				)}
			/></Panel>
		{:else}
			<Stats items={stats} />
		{/if}
	</Section>

	<Section title={t('Tendance', 'Trend')}>
		<div class="grid-2">
			{#if trend.status === 'ready'}
				<ChartCard
					title={t("Note d'animation par semaine", 'Hosting rating by week')}
					caption={t(
						'12 dernières semaines complètes, semaine en cours en point creux',
						'Last 12 full weeks, current week shown as a hollow point'
					)}
					empty={points.every((p) => p.value == null)}
				>
					{#snippet chart()}
						<LineChart points={points} label={describeSeries(points, t("Note d'animation par semaine", 'Hosting rating by week'))} />
					{/snippet}
					{#snippet table()}
						<table>
							<thead><tr><th>{t('Semaine du', 'Week of')}</th><th class="r">{t('Note', 'Rating')}</th><th class="r">{t('Notes', 'Ratings')}</th><th class="r">{t('Sessions', 'Sessions')}</th></tr></thead>
							<tbody>
								{#each trend.data?.weeks ?? [] as w (w.start)}
									<tr><td>{weekLabel(w.start)}{w.complete ? '' : t(' (en cours)', ' (in progress)')}</td><td class="r">{grade(w.average)}</td><td class="r">{count(w.grades)}</td><td class="r">{count(w.sessions)}</td></tr>
								{/each}
							</tbody>
						</table>
					{/snippet}
				</ChartCard>
			{:else if trend.status === 'error'}
				<Panel><StateBlock error={trend.error} onretry={() => trend.load()} /></Panel>
			{:else}
				<Panel><Skeleton height={240} /></Panel>
			{/if}

			{#if dist.status === 'ready' && dist.data}
				{@const d = dist.data}
				<ChartCard
					title={t("Répartition des notes d'animation", 'Hosting rating distribution')}
					caption={t(`30 derniers jours · ${plural(d.total, 'note', 'notes')}`, `Last 30 days · ${plural(d.total, 'rating', 'ratings')}`)}
					empty={d.total === 0}
				>
					{#snippet chart()}
						<Histogram
							counts={d.counts}
							total={d.total}
							label={t(
								`Répartition des notes d'animation sur 30 jours : ${d.counts
									.map((c) => `note ${c.grade}, ${pct(c.count, d.total)} %`)
									.join(' ; ')}.`,
								`Hosting rating distribution over 30 days: ${d.counts
									.map((c) => `rating ${c.grade}, ${pct(c.count, d.total)}%`)
									.join('; ')}.`
							)}
						/>
					{/snippet}
					{#snippet table()}
						<table>
							<thead><tr><th>{t('Note', 'Rating')}</th><th class="r">{t('Nombre', 'Count')}</th><th class="r">{t('Part', 'Share')}</th></tr></thead>
							<tbody>
								{#each d.counts as c (c.grade)}
									<tr><td>{c.grade}</td><td class="r">{count(c.count)}</td><td class="r">{pct(c.count, d.total)}{t(' %', '%')}</td></tr>
								{/each}
							</tbody>
						</table>
					{/snippet}
					{#snippet footer()}<Legend />{/snippet}
				</ChartCard>
			{:else if dist.status === 'error'}
				<Panel><StateBlock error={dist.error} onretry={() => dist.load()} /></Panel>
			{:else}
				<Panel><Skeleton height={240} /></Panel>
			{/if}
		</div>
	</Section>

	<Section
		title={t('Animateurs du mois', 'Hosts of the month')}
		note={t("Note d'animation sur les 30 derniers jours, 2 sessions minimum", 'Hosting rating over the last 30 days, 2 sessions minimum')}
	>
		<div class="grid-2 even">
			<Panel title={t('Au-dessus de 4,8', 'Above 4.8')}>
				{#snippet aside()}<Pill>{t('30 derniers jours', 'Last 30 days')}</Pill>{/snippet}
				{#if board.status === 'ready'}
					<AnimatorBoard
						rows={board.data?.top_animators ?? []}
						emptyText={t('Aucun animateur au-dessus de 4,8 sur 30 jours.', 'No hosts above 4.8 over 30 days.')}
					/>
				{:else if board.status === 'loading'}
					<Skeleton lines={4} />
				{:else}
					<StateBlock error={board.error} compact />
				{/if}
			</Panel>
			<Panel title={t('Sous 4,0', 'Below 4.0')}>
				{#snippet aside()}<Pill tone="watch">{t('à surveiller', 'watch')}</Pill>{/snippet}
				{#if board.status === 'ready'}
					<AnimatorBoard
						rows={board.data?.low_animators ?? []}
						emptyText={t('Aucun animateur sous 4,0 sur 30 jours.', 'No hosts below 4.0 over 30 days.')}
					/>
				{:else if board.status === 'loading'}
					<Skeleton lines={4} />
				{:else}
					<StateBlock error={board.error} compact />
				{/if}
			</Panel>
		</div>
	</Section>
{:else}
	<PageSkeleton />
{/if}

<style>
	.group + .group {
		border-top: 1px solid var(--line);
	}

	.group-h {
		display: flex;
		flex-wrap: wrap;
		align-items: baseline;
		justify-content: space-between;
		gap: 2px var(--space-4);
		padding: var(--space-4) var(--space-5) 2px;
	}

	.group-h a {
		font: 600 var(--text-title) / 1.35 var(--font-head);
		text-decoration: none;
	}

	.group-h a:hover {
		text-decoration: underline;
	}

	.group-h span {
		color: var(--muted);
		font-size: var(--text-caption);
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
		text-decoration-color: var(--ink);
	}

	.grid-2 {
		display: grid;
		grid-template-columns: minmax(0, 3fr) minmax(0, 2fr);
		gap: var(--space-5);
		align-items: stretch;
	}

	/* Deux listes de longueurs différentes : chaque panneau garde sa hauteur */
	.grid-2.even {
		grid-template-columns: repeat(2, minmax(0, 1fr));
		align-items: start;
	}

	@media (max-width: 1100px) {
		.grid-2,
		.grid-2.even {
			grid-template-columns: minmax(0, 1fr);
		}
	}

	@media (max-width: 760px) {
		.group-h {
			padding-inline: var(--space-4);
		}
	}
</style>

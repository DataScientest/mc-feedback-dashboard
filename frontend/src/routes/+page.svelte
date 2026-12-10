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
			diff === 0 ? 'stable' : digits ? Math.abs(diff).toFixed(digits).replace('.', ',') : count(Math.abs(diff));
		const prevText = digits ? grade(prev) : count(prev);
		return {
			direction: direction as 'up' | 'down' | 'flat',
			good,
			text,
			label: diff === 0 ? `stable par rapport à ${prevText}` : `${diff > 0 ? 'en hausse' : 'en baisse'} de ${text} par rapport à ${prevText}`
		};
	}

	const stats = $derived<StatItem[]>(
		thisWeek
			? [
					{
						label: "Note d'animation moyenne",
						value: grade(thisWeek.average),
						unit: '/5',
						delta: delta(thisWeek.average, prevWeek?.average, 2, false),
						note: prevWeek ? `contre ${grade(prevWeek.average)}` : undefined
					},
					{
						label: 'Sessions animées',
						value: count(thisWeek.sessions),
						delta: delta(thisWeek.sessions, prevWeek?.sessions, 0, null),
						note: prevWeek ? `contre ${count(prevWeek.sessions)}` : undefined
					},
					{
						label: 'Notes de 3 ou moins',
						value: count(thisWeek.low_grades),
						unit: `sur ${count(thisWeek.grades)}`,
						delta: delta(thisWeek.low_grades, prevWeek?.low_grades, 0, true),
						note: prevWeek ? `contre ${count(prevWeek.low_grades)}` : undefined
					}
				]
			: []
	);

	const points = $derived(weekPoints(trend.data?.weeks ?? []));
	const pct = (n: number, total: number) => (total ? Math.round((n / total) * 100) : 0);

	const loaded = firstLoad(() => [board, trend, dist]);
</script>

<PageHeader title="Tableau de bord" subtitle={longDay(new Date().toISOString())} />

{#if loaded.done}
	<Section
		title="À traiter cette semaine"
		note={board.status === 'ready'
			? groups.length
				? `${plural(negTotal, 'avis', 'avis')} de 3 ou moins sur ${plural(groups.length, 'masterclass', 'masterclasses')}, 7 derniers jours`
				: '7 derniers jours'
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
					title="Aucun avis de 3 ou moins ces 7 derniers jours"
					message="Les commentaires négatifs de la semaine apparaîtront ici dès qu'il y en aura."
				/>
			{:else}
				{#each shownGroups as g (g.masterclass)}
					<section class="group" aria-label={g.masterclass}>
						<div class="group-h">
							<a href="{base}/masterclasses/{encodeURIComponent(g.masterclass)}">{g.masterclass}</a>
							<span>{plural(g.negative_count, 'avis', 'avis')} de 3 ou moins · {plural(g.sessions_30d, 'session', 'sessions')} sur 30 jours</span>
						</div>
						{#each g.comments as c (c.user_id + c.meeting_id)}
							<Review
								comment={c.comment}
								grade={c.content_grade}
								gradeLabel="Note de la masterclass"
								date={c.date}
								meetingId={c.meeting_id}
								learner={c.user_fullname}
								learnerId={c.user_id}
								meta={[{ label: `Animé par ${personLabel(c.animator)}`, href: `${base}/animateurs/${encodeURIComponent(c.animator)}` }]}
							/>
						{/each}
					</section>
				{/each}
				{#if hidden.length}
					<button class="more" type="button" aria-expanded={showAll} onclick={() => (showAll = !showAll)}>
						{showAll
							? 'Réduire la liste'
							: `Voir les ${plural(hidden.reduce((n, g) => n + g.negative_count, 0), 'avis', 'avis')} des ${plural(hidden.length, 'autre masterclass', 'autres masterclasses')}`}
					</button>
				{/if}
			{/if}
		</Panel>
	</Section>

	<Section
		title="La semaine en chiffres"
		note={thisWeek
			? `Semaine du ${weekLabel(thisWeek.start)}${prevWeek ? `, comparée à celle du ${weekLabel(prevWeek.start)}` : ''}`
			: undefined}
	>
		{#if trend.status === 'loading'}
			<Panel><Skeleton lines={2} /></Panel>
		{:else if trend.status === 'error'}
			<Panel><StateBlock error={trend.error} onretry={() => trend.load()} /></Panel>
		{:else if !thisWeek || thisWeek.grades === 0}
			<Panel><StateBlock kind="empty" title="Aucune note la semaine dernière" message="Les chiffres de la semaine s'affichent dès qu'une semaine complète contient des notes." /></Panel>
		{:else}
			<Stats items={stats} />
		{/if}
	</Section>

	<Section title="Tendance">
		<div class="grid-2">
			{#if trend.status === 'ready'}
				<ChartCard
					title="Note d'animation par semaine"
					caption="12 dernières semaines complètes, semaine en cours en point creux"
					empty={points.every((p) => p.value == null)}
				>
					{#snippet chart()}
						<LineChart points={points} label={describeSeries(points, "Note d'animation par semaine")} />
					{/snippet}
					{#snippet table()}
						<table>
							<thead><tr><th>Semaine du</th><th class="r">Note</th><th class="r">Notes</th><th class="r">Sessions</th></tr></thead>
							<tbody>
								{#each trend.data?.weeks ?? [] as w (w.start)}
									<tr><td>{weekLabel(w.start)}{w.complete ? '' : ' (en cours)'}</td><td class="r">{grade(w.average)}</td><td class="r">{count(w.grades)}</td><td class="r">{count(w.sessions)}</td></tr>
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
				<ChartCard title="Répartition des notes d'animation" caption="30 derniers jours · {plural(d.total, 'note', 'notes')}" empty={d.total === 0}>
					{#snippet chart()}
						<Histogram
							counts={d.counts}
							total={d.total}
							label="Répartition des notes d'animation sur 30 jours : {d.counts
								.map((c) => `note ${c.grade}, ${pct(c.count, d.total)} %`)
								.join(' ; ')}."
						/>
					{/snippet}
					{#snippet table()}
						<table>
							<thead><tr><th>Note</th><th class="r">Nombre</th><th class="r">Part</th></tr></thead>
							<tbody>
								{#each d.counts as c (c.grade)}
									<tr><td>{c.grade}</td><td class="r">{count(c.count)}</td><td class="r">{pct(c.count, d.total)} %</td></tr>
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

	<Section title="Animateurs du mois" note="Note d'animation sur les 30 derniers jours, 2 sessions minimum">
		<div class="grid-2 even">
			<Panel title="Au-dessus de 4,8">
				{#snippet aside()}<Pill>30 derniers jours</Pill>{/snippet}
				{#if board.status === 'ready'}
					<AnimatorBoard rows={board.data?.top_animators ?? []} emptyText="Aucun animateur au-dessus de 4,8 sur 30 jours." />
				{:else if board.status === 'loading'}
					<Skeleton lines={4} />
				{:else}
					<StateBlock error={board.error} compact />
				{/if}
			</Panel>
			<Panel title="Sous 4,0">
				{#snippet aside()}<Pill tone="watch">à surveiller</Pill>{/snippet}
				{#if board.status === 'ready'}
					<AnimatorBoard rows={board.data?.low_animators ?? []} emptyText="Aucun animateur sous 4,0 sur 30 jours." />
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

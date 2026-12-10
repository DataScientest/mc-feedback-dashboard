<script lang="ts">
	import { base } from '$app/paths';
	import { afterNavigate } from '$app/navigation';
	import { page } from '$app/state';
	import { api } from '$lib/api';
	import { resource } from '$lib/resource.svelte';
	import { count, grade, month, personLabel, plural, rawGrade } from '$lib/format';
	import { describeSeries, monthPoints } from '$lib/periods';
	import { readInt, writeParams } from '$lib/url-state';
	import { t } from '$lib/i18n.svelte';
	import type { AnimatorRow, MasterclassDetail, MonthlyTrend } from '$lib/types';
	import PageHeader from '$components/PageHeader.svelte';
	import Section from '$components/Section.svelte';
	import Panel from '$components/Panel.svelte';
	import Stats, { type StatItem } from '$components/Stats.svelte';
	import StateBlock from '$components/StateBlock.svelte';
	import Skeleton from '$components/Skeleton.svelte';
	import Review from '$components/Review.svelte';
	import ReviewWindow from '$components/ReviewWindow.svelte';
	import BarList from '$components/BarList.svelte';
	import Segmented from '$components/Segmented.svelte';
	import ChartCard from '$lib/charts/ChartCard.svelte';
	import LineChart from '$lib/charts/LineChart.svelte';

	const name = $derived(page.params.name ?? '');
	let days = $state(readInt('jours', 30, [30, 90, 180, 365]));
	let negativeOnly = $state(page.url.searchParams.get('negatifs') === '1');
	// La page est réutilisée d'une fiche à l'autre et au retour arrière : relire l'URL
	afterNavigate(({ from, to }) => {
		if (from?.url.pathname === to?.url.pathname) return;
		days = readInt('jours', 30, [30, 90, 180, 365]);
		negativeOnly = page.url.searchParams.get('negatifs') === '1';
	});
	let animWindow = $state<'all' | '30d'>('all');

	const detail = resource(
		(signal) =>
			api.get<MasterclassDetail>(
				`/masterclasses/${encodeURIComponent(name)}`,
				{ days, negative_only: negativeOnly ? 1 : 0 },
				signal
			),
		() => [name, days, negativeOnly]
	);
	const trend = resource(
		(signal) => api.get<MonthlyTrend>(`/masterclasses/${encodeURIComponent(name)}/trend`, { months: 12 }, signal),
		() => [name]
	);

	const d = $derived(detail.data);
	const points = $derived(monthPoints(trend.data?.months ?? []));

	const stats = $derived.by<StatItem[]>(() => {
		if (!d) return [];
		const s = d.stats;
		return [
			{
				label: t('Note de la masterclass', 'Masterclass rating'),
				value: grade(s.average),
				unit: '/5',
				note: t(`30 jours : ${grade(s.average_30d)}`, `30 days: ${grade(s.average_30d)}`)
			},
			{ label: 'Sessions', value: count(s.sessions), note: t(`30 jours : ${count(s.sessions_30d)}`, `30 days: ${count(s.sessions_30d)}`) },
			{
				label: t(`Rang, ${s.rank_min_sessions} sessions minimum`, `Rank, ${s.rank_min_sessions} sessions minimum`),
				value: s.rank == null ? '–' : String(s.rank),
				unit: s.rank != null ? t(`e sur ${s.ranked}`, ` of ${s.ranked}`) : undefined,
				note:
					s.rank == null
						? t(`non classée : moins de ${s.rank_min_sessions} sessions`, `unranked: fewer than ${s.rank_min_sessions} sessions`)
						: s.rank_30d != null
							? t(`30 jours : ${s.rank_30d}e sur ${s.ranked_30d}`, `30 days: ${s.rank_30d} of ${s.ranked_30d}`)
							: t('aucune session sur 30 jours', 'no session in 30 days')
			}
		];
	});

	const animRows = (rows: AnimatorRow[]) =>
		rows.map((r) => ({
			label: personLabel(r.animator),
			href: `${base}/animateurs/${encodeURIComponent(r.animator)}`,
			average: r.average,
			count: r.sessions
		}));
	const animators = $derived(d ? (animWindow === 'all' ? d.animators : d.animators_30d) : []);

	function sync() {
		writeParams({ jours: days === 30 ? null : days, negatifs: negativeOnly ? 1 : null });
	}
</script>

<PageHeader
	title={name}
	subtitle={d?.poles.length ? t(`Pôle ${d.poles.join(', ')}`, `Department: ${d.poles.join(', ')}`) : undefined}
	crumbs={[{ label: 'Masterclasses', href: `${base}/masterclasses` }]}
/>

{#if detail.status === 'error' && detail.error?.status === 404}
	<Panel>
		<StateBlock
			kind="empty"
			title={t('Masterclass introuvable', 'Masterclass not found')}
			message={t(`Aucun avis pour « ${name} » avec le filtre de langue actuel.`, `No reviews for “${name}” with the current language filter.`)}
		>
			<a href="{base}/masterclasses">{t('Voir toutes les masterclasses', 'See all masterclasses')}</a>
		</StateBlock>
	</Panel>
{:else if detail.status === 'error'}
	<Panel><StateBlock error={detail.error} onretry={() => detail.load()} /></Panel>
{:else if detail.status === 'loading' || !d}
	<Panel><Skeleton lines={3} /></Panel>
{:else}
	<Stats items={stats} />

	<Section title={t('Évolution et animateurs', 'Trend and hosts')}>
		<div class="grid-2">
			{#if trend.status === 'ready'}
				<ChartCard
					title={t('Note de la masterclass par mois', 'Masterclass rating by month')}
					caption={t('12 derniers mois, mois en cours en point creux', 'Last 12 months, current month as a hollow dot')}
					empty={points.every((p) => p.value == null)}
				>
					{#snippet chart()}
						<LineChart {points} label={describeSeries(points, t(`Note de ${name} par mois`, `Rating of ${name} by month`))} />
					{/snippet}
					{#snippet table()}
						<table>
							<thead><tr><th>{t('Mois', 'Month')}</th><th class="r">{t('Note', 'Rating')}</th><th class="r">{t('Notes', 'Ratings')}</th><th class="r">Sessions</th></tr></thead>
							<tbody>
								{#each trend.data?.months ?? [] as m (m.start)}
									<tr><td>{month(m.start, true)}{m.complete ? '' : t(' (en cours)', ' (in progress)')}</td><td class="r">{grade(m.average)}</td><td class="r">{count(m.grades)}</td><td class="r">{count(m.sessions)}</td></tr>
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

			<Panel title={t('Animateurs', 'Hosts')}>
				{#snippet aside()}
					<Segmented
						bind:value={animWindow}
						label={t('Période des animateurs', 'Host period')}
						options={[
							{ value: 'all', label: t('Historique', 'All time') },
							{ value: '30d', label: t('30 j', '30 d') }
						]}
					/>
				{/snippet}
				<p class="cap">{t("Note d'animation sur cette masterclass", 'Hosting rating on this masterclass')}</p>
				{#if animators.length}
					<BarList nameHeader={t('Animateur', 'Host')} rows={animRows(animators)} />
				{:else}
					<StateBlock kind="empty" title={animWindow === '30d' ? t('Aucune session sur 30 jours', 'No sessions in 30 days') : t('Aucun animateur', 'No hosts')} compact />
				{/if}
			</Panel>
		</div>
	</Section>

	<Section
		title={t('Avis des apprenants', 'Learner reviews')}
		note={t(
			`${plural(d.comments.length, 'avis', 'avis')} sur les ${d.window.days} derniers jours${d.window.negative_only ? ', notés 3 ou moins' : ''}`,
			`${plural(d.comments.length, 'review', 'reviews')} in the last ${d.window.days} days${d.window.negative_only ? ', rated 3 or below' : ''}`
		)}
	>
		<Panel>
			<ReviewWindow bind:days bind:negativeOnly onchange={sync} />
			<div class:dim={detail.refreshing}>
				{#if d.comments.length === 0}
					<StateBlock
						kind="empty"
						title={t('Aucun avis écrit sur cette période', 'No written reviews in this period')}
						message={t(
							`Élargissez la période${negativeOnly ? ' ou affichez aussi les avis positifs' : ''}.`,
							`Widen the period${negativeOnly ? ' or show positive reviews too' : ''}.`
						)}
					/>
				{:else}
					{#each d.comments as c (c.user_id + c.meeting_id)}
						<Review
							comment={c.comment}
							grade={c.content_grade}
							gradeLabel={t('Note de la masterclass', 'Masterclass rating')}
							date={c.date}
							meetingId={c.meeting_id}
							learner={c.user_fullname}
							learnerId={c.user_id}
							meta={[
								{ label: t(`Animé par ${personLabel(c.animator)}`, `Hosted by ${personLabel(c.animator)}`), href: `${base}/animateurs/${encodeURIComponent(c.animator)}` },
								...(c.animator_grade != null ? [{ label: t(`Animation notée ${rawGrade(c.animator_grade)}/5`, `Hosting rated ${rawGrade(c.animator_grade)}/5`) }] : [])
							]}
						/>
					{/each}
				{/if}
			</div>
		</Panel>
	</Section>
{/if}

<style>
	.grid-2 {
		display: grid;
		grid-template-columns: minmax(0, 3fr) minmax(0, 2fr);
		gap: var(--space-5);
		align-items: start;
	}

	.cap {
		padding: 0 var(--space-5) var(--space-3);
		color: var(--muted);
		font-size: var(--text-caption);
	}

	.dim {
		opacity: 0.6;
		transition: opacity var(--dur-fast) var(--ease-out);
	}

	@media (max-width: 1100px) {
		.grid-2 {
			grid-template-columns: minmax(0, 1fr);
		}
	}
</style>

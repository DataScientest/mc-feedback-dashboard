<script lang="ts">
	import { base } from '$app/paths';
	import { afterNavigate } from '$app/navigation';
	import { page } from '$app/state';
	import { api } from '$lib/api';
	import { resource } from '$lib/resource.svelte';
	import { count, day, grade, longDay, month, personLabel, plural, rawGrade } from '$lib/format';
	import { describeSeries, monthPoints } from '$lib/periods';
	import { t } from '$lib/i18n.svelte';
	import { readInt, writeParams } from '$lib/url-state';
	import type { AnimateurDetail, MonthlyTrend } from '$lib/types';
	import PageHeader from '$components/PageHeader.svelte';
	import Section from '$components/Section.svelte';
	import Panel from '$components/Panel.svelte';
	import Stats, { type StatItem } from '$components/Stats.svelte';
	import StateBlock from '$components/StateBlock.svelte';
	import Skeleton from '$components/Skeleton.svelte';
	import Review from '$components/Review.svelte';
	import ReviewWindow from '$components/ReviewWindow.svelte';
	import SessionTable from '$components/SessionTable.svelte';
	import BarList from '$components/BarList.svelte';
	import Legend from '$components/Legend.svelte';
	import ChartCard from '$lib/charts/ChartCard.svelte';
	import LineChart from '$lib/charts/LineChart.svelte';
	import SessionStrip from '$lib/charts/SessionStrip.svelte';

	const email = $derived(page.params.email ?? '');
	let days = $state(readInt('jours', 30, [30, 90, 180, 365]));
	let negativeOnly = $state(page.url.searchParams.get('negatifs') === '1');
	// La page est réutilisée d'une fiche à l'autre et au retour arrière : relire l'URL
	afterNavigate(({ from, to }) => {
		if (from?.url.pathname === to?.url.pathname) return;
		days = readInt('jours', 30, [30, 90, 180, 365]);
		negativeOnly = page.url.searchParams.get('negatifs') === '1';
	});

	const detail = resource(
		(signal) =>
			api.get<AnimateurDetail>(
				`/animateurs/${encodeURIComponent(email)}`,
				{ days, negative_only: negativeOnly ? 1 : 0 },
				signal
			),
		() => [email, days, negativeOnly]
	);
	const trend = resource(
		(signal) => api.get<MonthlyTrend>(`/animateurs/${encodeURIComponent(email)}/trend`, { months: 12 }, signal),
		() => [email]
	);

	const d = $derived(detail.data);
	const name = $derived(personLabel(email));
	const points = $derived(monthPoints(trend.data?.months ?? []));

	const stats = $derived.by<StatItem[]>(() => {
		if (!d) return [];
		const s = d.stats;
		return [
			{
				label: t("Note d'animation", 'Hosting rating'),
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
						? t(`non classé : moins de ${s.rank_min_sessions} sessions`, `unranked: fewer than ${s.rank_min_sessions} sessions`)
						: s.rank_30d != null
							? t(`30 jours : ${s.rank_30d}e sur ${s.ranked_30d}`, `30 days: ${s.rank_30d} of ${s.ranked_30d}`)
							: t('aucune session sur 30 jours', 'no session in 30 days')
			},
			d.best_masterclass
				? {
						label: t('Masterclass la mieux notée', 'Highest-rated masterclass'),
						value: d.best_masterclass.name,
						small: true,
						chip: d.best_masterclass.average,
						note:
							d.best_masterclass.sessions != null
								? t(`sur ${plural(d.best_masterclass.sessions, 'session', 'sessions')}`, `over ${plural(d.best_masterclass.sessions, 'session', 'sessions')}`)
								: undefined
					}
				: { label: t('Masterclass la mieux notée', 'Highest-rated masterclass'), value: '–', small: true },
			d.worst_masterclass
				? {
						label: t('Masterclass la moins bien notée', 'Lowest-rated masterclass'),
						value: d.worst_masterclass.name,
						small: true,
						chip: d.worst_masterclass.average,
						note:
							d.worst_masterclass.sessions != null
								? t(`sur ${plural(d.worst_masterclass.sessions, 'session', 'sessions')}`, `over ${plural(d.worst_masterclass.sessions, 'session', 'sessions')}`)
								: undefined
					}
				: { label: t('Masterclass la moins bien notée', 'Lowest-rated masterclass'), value: '–', small: true }
		];
	});

	function sync() {
		writeParams({ jours: days === 30 ? null : days, negatifs: negativeOnly ? 1 : null });
	}
</script>

<PageHeader
	title={name}
	subtitle={d
		? `${d.active ? t('Actif', 'Active') : t('Sans session depuis 30 jours', 'No session in the last 30 days')}${d.last_session ? t(` · dernière session le ${longDay(d.last_session)}`, ` · last session on ${longDay(d.last_session)}`) : ''}${d.email !== name ? ` · ${d.email}` : ''}`
		: undefined}
	crumbs={[{ label: t('Animateurs', 'Hosts'), href: `${base}/animateurs` }, ...(d?.role ? [{ label: d.role }] : [])]}
/>

{#if detail.status === 'error' && detail.error?.status === 404}
	<Panel>
		<StateBlock
			kind="empty"
			title={t('Animateur introuvable', 'Host not found')}
			message={t(`Aucun avis pour « ${email} » avec le filtre de langue actuel.`, `No reviews for “${email}” with the current language filter.`)}
		>
			<a href="{base}/animateurs">{t('Voir tous les animateurs', 'See all hosts')}</a>
		</StateBlock>
	</Panel>
{:else if detail.status === 'error'}
	<Panel><StateBlock error={detail.error} onretry={() => detail.load()} /></Panel>
{:else if detail.status === 'loading' || !d}
	<Panel><Skeleton lines={3} /></Panel>
{:else}
	<Stats items={stats} />

	<Section title={t('Évolution', 'Trend')}>
		<div class="grid-2">
			{#if trend.status === 'ready'}
				<ChartCard
					title={t("Note d'animation par mois", 'Hosting rating by month')}
					caption={t('12 derniers mois, mois en cours en point creux', 'Last 12 months, current month as a hollow dot')}
					empty={points.every((p) => p.value == null)}
				>
					{#snippet chart()}
						<LineChart {points} label={describeSeries(points, t(`Note d'animation de ${name} par mois`, `Hosting rating of ${name} by month`))} />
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

			<ChartCard
				title={t(`${d.recent_sessions.length} dernières sessions`, `Last ${d.recent_sessions.length} sessions`)}
				caption={t(
					"Hauteur et couleur : note d'animation de la session. Chiffres sous 4 et pour la dernière.",
					'Height and colour: the session’s hosting rating. Values shown below 4 and for the latest.'
				)}
				empty={d.recent_sessions.length === 0}
			>
				{#snippet chart()}
					<SessionStrip
						points={d.recent_sessions}
						height={120}
						label={t(
							`${d.recent_sessions.length} dernières sessions : ${d.recent_sessions.filter((s) => (s.average ?? 5) < 4).length} sous 4,0.`,
							`Last ${d.recent_sessions.length} sessions: ${d.recent_sessions.filter((s) => (s.average ?? 5) < 4).length} below 4.0.`
						)}
					/>
				{/snippet}
				{#snippet table()}
					<table>
						<thead><tr><th>Date</th><th>Masterclass</th><th class="r">{t('Note', 'Rating')}</th></tr></thead>
						<tbody>
							{#each [...d.recent_sessions].reverse() as s (s.meeting_id)}
								<tr><td>{day(s.date)}</td><td>{s.masterclass}</td><td class="r">{grade(s.average)}</td></tr>
							{/each}
						</tbody>
					</table>
				{/snippet}
				{#snippet footer()}<Legend />{/snippet}
			</ChartCard>
		</div>
	</Section>

	<Section
		title={t('Masterclasses animées', 'Masterclasses hosted')}
		note={t("Note d'animation sur tout l'historique, échelle fixe de 1 à 5", 'Hosting rating over all history, fixed 1 to 5 scale')}
	>
		<Panel>
			{#if d.masterclasses.length}
				<div class="pad-top">
					<BarList
						limit={10}
						nameHeader="Masterclass"
						rows={d.masterclasses.map((m) => ({
							label: m.name,
							href: `${base}/masterclasses/${encodeURIComponent(m.name)}`,
							average: m.average,
							count: m.sessions
						}))}
					/>
				</div>
			{:else}
				<StateBlock kind="empty" title={t('Aucune masterclass', 'No masterclasses')} compact />
			{/if}
		</Panel>
	</Section>

	<Section
		title={t('Avis des apprenants', 'Learner reviews')}
		note={t(
			`${plural(d.comments.length, 'avis', 'avis')} sur les ${d.window.days} derniers jours${d.window.negative_only ? ', masterclass notée 3 ou moins' : ''}`,
			`${plural(d.comments.length, 'review', 'reviews')} in the last ${d.window.days} days${d.window.negative_only ? ', masterclass rated 3 or below' : ''}`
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
							grade={c.animator_grade}
							gradeLabel={t("Note d'animation", 'Hosting rating')}
							date={c.date}
							meetingId={c.meeting_id}
							learner={c.user_fullname}
							learnerId={c.user_id}
							meta={[
								{ label: c.masterclass, href: `${base}/masterclasses/${encodeURIComponent(c.masterclass)}` },
								...(c.content_grade != null ? [{ label: t(`Masterclass notée ${rawGrade(c.content_grade)}/5`, `Masterclass rated ${rawGrade(c.content_grade)}/5`) }] : [])
							]}
						/>
					{/each}
				{/if}
			</div>
		</Panel>
	</Section>

	<Section
		title="Sessions"
		note={t(
			`${plural(d.sessions.length, 'session', 'sessions')} sur les ${d.window.days} derniers jours, note d'animation`,
			`${plural(d.sessions.length, 'session', 'sessions')} in the last ${d.window.days} days, hosting rating`
		)}
	>
		<Panel>
			{#if d.sessions.length}
<!-- svelte-ignore a11y_no_noninteractive_tabindex -->
				<div class="scroll" tabindex="0" role="region" aria-label={t('Sessions de la période', 'Sessions in this period')}><SessionTable rows={d.sessions} /></div>
			{:else}
				<StateBlock kind="empty" title={t('Aucune session sur cette période', 'No sessions in this period')} compact />
			{/if}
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

	.pad-top {
		padding-top: var(--space-4);
	}

	/* Bloc de référence : les libellés masqués restent dans la zone défilante */
	.scroll {
		position: relative;
		max-height: 480px;
		overflow: auto;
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

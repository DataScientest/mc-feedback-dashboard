<script lang="ts">
	import { base } from '$app/paths';
	import { afterNavigate } from '$app/navigation';
	import { page } from '$app/state';
	import { api } from '$lib/api';
	import { resource } from '$lib/resource.svelte';
	import { count, day, grade, longDay, month, personLabel, plural, rawGrade } from '$lib/format';
	import { describeSeries, monthPoints } from '$lib/periods';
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
				label: "Note d'animation",
				value: grade(s.average),
				unit: '/5',
				note: `30 jours : ${grade(s.average_30d)}`
			},
			{ label: 'Sessions', value: count(s.sessions), note: `30 jours : ${count(s.sessions_30d)}` },
			{
				label: `Rang, ${s.rank_min_sessions} sessions minimum`,
				value: s.rank == null ? '–' : String(s.rank),
				unit: s.rank != null ? `e sur ${s.ranked}` : undefined,
				note:
					s.rank == null
						? `non classé : moins de ${s.rank_min_sessions} sessions`
						: s.rank_30d != null
							? `30 jours : ${s.rank_30d}e sur ${s.ranked_30d}`
							: 'aucune session sur 30 jours'
			},
			d.best_masterclass
				? {
						label: 'Masterclass la mieux notée',
						value: d.best_masterclass.name,
						small: true,
						chip: d.best_masterclass.average,
						note: d.best_masterclass.sessions != null ? `sur ${plural(d.best_masterclass.sessions, 'session', 'sessions')}` : undefined
					}
				: { label: 'Masterclass la mieux notée', value: '–', small: true },
			d.worst_masterclass
				? {
						label: 'Masterclass la moins bien notée',
						value: d.worst_masterclass.name,
						small: true,
						chip: d.worst_masterclass.average,
						note: d.worst_masterclass.sessions != null ? `sur ${plural(d.worst_masterclass.sessions, 'session', 'sessions')}` : undefined
					}
				: { label: 'Masterclass la moins bien notée', value: '–', small: true }
		];
	});

	function sync() {
		writeParams({ jours: days === 30 ? null : days, negatifs: negativeOnly ? 1 : null });
	}
</script>

<PageHeader
	title={name}
	subtitle={d
		? `${d.active ? 'Actif' : 'Sans session depuis 30 jours'}${d.last_session ? ` · dernière session le ${longDay(d.last_session)}` : ''}${d.email !== name ? ` · ${d.email}` : ''}`
		: undefined}
	crumbs={[{ label: 'Animateurs', href: `${base}/animateurs` }, ...(d?.role ? [{ label: d.role }] : [])]}
/>

{#if detail.status === 'error' && detail.error?.status === 404}
	<Panel>
		<StateBlock kind="empty" title="Animateur introuvable" message="Aucun avis pour « {email} » avec le filtre de langue actuel.">
			<a href="{base}/animateurs">Voir tous les animateurs</a>
		</StateBlock>
	</Panel>
{:else if detail.status === 'error'}
	<Panel><StateBlock error={detail.error} onretry={() => detail.load()} /></Panel>
{:else if detail.status === 'loading' || !d}
	<Panel><Skeleton lines={3} /></Panel>
{:else}
	<Stats items={stats} />

	<Section title="Évolution">
		<div class="grid-2">
			{#if trend.status === 'ready'}
				<ChartCard
					title="Note d'animation par mois"
					caption="12 derniers mois, mois en cours en point creux"
					empty={points.every((p) => p.value == null)}
				>
					{#snippet chart()}
						<LineChart {points} label={describeSeries(points, `Note d'animation de ${name} par mois`)} />
					{/snippet}
					{#snippet table()}
						<table>
							<thead><tr><th>Mois</th><th class="r">Note</th><th class="r">Notes</th><th class="r">Sessions</th></tr></thead>
							<tbody>
								{#each trend.data?.months ?? [] as m (m.start)}
									<tr><td>{month(m.start, true)}{m.complete ? '' : ' (en cours)'}</td><td class="r">{grade(m.average)}</td><td class="r">{count(m.grades)}</td><td class="r">{count(m.sessions)}</td></tr>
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
				title="{d.recent_sessions.length} dernières sessions"
				caption="Hauteur et couleur : note d'animation de la session. Chiffres sous 4 et pour la dernière."
				empty={d.recent_sessions.length === 0}
			>
				{#snippet chart()}
					<SessionStrip
						points={d.recent_sessions}
						height={120}
						label="{d.recent_sessions.length} dernières sessions : {d.recent_sessions.filter((s) => (s.average ?? 5) < 4).length} sous 4,0."
					/>
				{/snippet}
				{#snippet table()}
					<table>
						<thead><tr><th>Date</th><th>Masterclass</th><th class="r">Note</th></tr></thead>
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

	<Section title="Masterclasses animées" note="Note d'animation sur tout l'historique, échelle fixe de 1 à 5">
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
				<StateBlock kind="empty" title="Aucune masterclass" compact />
			{/if}
		</Panel>
	</Section>

	<Section
		title="Avis des apprenants"
		note="{plural(d.comments.length, 'avis', 'avis')} sur les {d.window.days} derniers jours{d.window.negative_only ? ', masterclass notée 3 ou moins' : ''}"
	>
		<Panel>
			<ReviewWindow bind:days bind:negativeOnly onchange={sync} />
			<div class:dim={detail.refreshing}>
				{#if d.comments.length === 0}
					<StateBlock
						kind="empty"
						title="Aucun avis écrit sur cette période"
						message="Élargissez la période{negativeOnly ? ' ou affichez aussi les avis positifs' : ''}."
					/>
				{:else}
					{#each d.comments as c (c.user_id + c.meeting_id)}
						<Review
							comment={c.comment}
							grade={c.animator_grade}
							gradeLabel="Note d'animation"
							date={c.date}
							meetingId={c.meeting_id}
							learner={c.user_fullname}
							learnerId={c.user_id}
							meta={[
								{ label: c.masterclass, href: `${base}/masterclasses/${encodeURIComponent(c.masterclass)}` },
								...(c.content_grade != null ? [{ label: `Masterclass notée ${rawGrade(c.content_grade)}/5` }] : [])
							]}
						/>
					{/each}
				{/if}
			</div>
		</Panel>
	</Section>

	<Section title="Sessions" note="{plural(d.sessions.length, 'session', 'sessions')} sur les {d.window.days} derniers jours, note d'animation">
		<Panel>
			{#if d.sessions.length}
<!-- svelte-ignore a11y_no_noninteractive_tabindex -->
				<div class="scroll" tabindex="0" role="region" aria-label="Sessions de la période"><SessionTable rows={d.sessions} /></div>
			{:else}
				<StateBlock kind="empty" title="Aucune session sur cette période" compact />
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

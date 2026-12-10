<script lang="ts">
	import { base } from '$app/paths';
	import { afterNavigate } from '$app/navigation';
	import { page } from '$app/state';
	import { api } from '$lib/api';
	import { resource } from '$lib/resource.svelte';
	import { count, grade, month, personLabel, plural, rawGrade } from '$lib/format';
	import { describeSeries, monthPoints } from '$lib/periods';
	import { readInt, writeParams } from '$lib/url-state';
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
			{ label: 'Note de la masterclass', value: grade(s.average), unit: '/5', note: `30 jours : ${grade(s.average_30d)}` },
			{ label: 'Sessions', value: count(s.sessions), note: `30 jours : ${count(s.sessions_30d)}` },
			{
				label: `Rang, ${s.rank_min_sessions} sessions minimum`,
				value: s.rank == null ? '–' : String(s.rank),
				unit: s.rank != null ? `e sur ${s.ranked}` : undefined,
				note:
					s.rank == null
						? `non classée : moins de ${s.rank_min_sessions} sessions`
						: s.rank_30d != null
							? `30 jours : ${s.rank_30d}e sur ${s.ranked_30d}`
							: 'aucune session sur 30 jours'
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
	subtitle={d?.poles.length ? `Pôle ${d.poles.join(', ')}` : undefined}
	crumbs={[{ label: 'Masterclasses', href: `${base}/masterclasses` }]}
/>

{#if detail.status === 'error' && detail.error?.status === 404}
	<Panel>
		<StateBlock kind="empty" title="Masterclass introuvable" message="Aucun avis pour « {name} » avec le filtre de langue actuel.">
			<a href="{base}/masterclasses">Voir toutes les masterclasses</a>
		</StateBlock>
	</Panel>
{:else if detail.status === 'error'}
	<Panel><StateBlock error={detail.error} onretry={() => detail.load()} /></Panel>
{:else if detail.status === 'loading' || !d}
	<Panel><Skeleton lines={3} /></Panel>
{:else}
	<Stats items={stats} />

	<Section title="Évolution et animateurs">
		<div class="grid-2">
			{#if trend.status === 'ready'}
				<ChartCard
					title="Note de la masterclass par mois"
					caption="12 derniers mois, mois en cours en point creux"
					empty={points.every((p) => p.value == null)}
				>
					{#snippet chart()}
						<LineChart {points} label={describeSeries(points, `Note de ${name} par mois`)} />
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

			<Panel title="Animateurs">
				{#snippet aside()}
					<Segmented
						bind:value={animWindow}
						label="Période des animateurs"
						options={[
							{ value: 'all', label: 'Historique' },
							{ value: '30d', label: '30 j' }
						]}
					/>
				{/snippet}
				<p class="cap">Note d'animation sur cette masterclass</p>
				{#if animators.length}
					<BarList nameHeader="Animateur" rows={animRows(animators)} />
				{:else}
					<StateBlock kind="empty" title={animWindow === '30d' ? 'Aucune session sur 30 jours' : 'Aucun animateur'} compact />
				{/if}
			</Panel>
		</div>
	</Section>

	<Section
		title="Avis des apprenants"
		note="{plural(d.comments.length, 'avis', 'avis')} sur les {d.window.days} derniers jours{d.window.negative_only ? ', notés 3 ou moins' : ''}"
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
							grade={c.content_grade}
							gradeLabel="Note de la masterclass"
							date={c.date}
							meetingId={c.meeting_id}
							learner={c.user_fullname}
							learnerId={c.user_id}
							meta={[
								{ label: `Animé par ${personLabel(c.animator)}`, href: `${base}/animateurs/${encodeURIComponent(c.animator)}` },
								...(c.animator_grade != null ? [{ label: `Animation notée ${rawGrade(c.animator_grade)}/5` }] : [])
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

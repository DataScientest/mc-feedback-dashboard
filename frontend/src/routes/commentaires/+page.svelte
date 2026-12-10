<script lang="ts">
	import { base } from '$app/paths';
	import { api } from '$lib/api';
	import { resource } from '$lib/resource.svelte';
	import { personLabel, plural, rawGrade } from '$lib/format';
	import { readInt, readInts, writeParams } from '$lib/url-state';
	import { t } from '$lib/i18n.svelte';
	import type { CommentsResult } from '$lib/types';
	import PageHeader from '$components/PageHeader.svelte';
	import Panel from '$components/Panel.svelte';
	import Section from '$components/Section.svelte';
	import Review from '$components/Review.svelte';
	import StateBlock from '$components/StateBlock.svelte';
	import Skeleton from '$components/Skeleton.svelte';
	import FilterBar from '$components/FilterBar.svelte';
	import Segmented from '$components/Segmented.svelte';
	import GradeToggles from '$components/GradeToggles.svelte';
	import Button from '$components/Button.svelte';

	const PERIODS = [7, 30, 90, 180];
	const LENGTHS = [1, 3, 10, 25];
	const DEFAULT = { grades: [1, 2, 3], words: 3, days: 30 };

	// Les anciens paramètres (grades, min_words, days) des favoris restent compris
	const initGrades = readInts('notes', readInts('grades', DEFAULT.grades)).filter((g) => g >= 1 && g <= 5);
	let grades = $state(initGrades.length ? initGrades : DEFAULT.grades);
	let words = $state(readInt('mots', readInt('min_words', DEFAULT.words, LENGTHS), LENGTHS));
	let days = $state(readInt('jours', readInt('days', DEFAULT.days, PERIODS), PERIODS));

	const list = resource(
		(signal) => api.get<CommentsResult>('/comments', { grades, min_words: words, days }, signal),
		() => [grades.join(), words, days]
	);

	const PAGE = 40;
	let limit = $state(PAGE);
	const comments = $derived(list.data?.comments ?? []);
	const shown = $derived(comments.slice(0, limit));
	const isDefault = $derived(
		grades.join() === DEFAULT.grades.join() && words === DEFAULT.words && days === DEFAULT.days
	);

	function sync() {
		limit = PAGE;
		writeParams({
			notes: grades.join() === DEFAULT.grades.join() ? null : grades,
			mots: words === DEFAULT.words ? null : words,
			jours: days === DEFAULT.days ? null : days
		});
	}

	function reset() {
		grades = DEFAULT.grades;
		words = DEFAULT.words;
		days = DEFAULT.days;
		sync();
	}
</script>

<PageHeader
	title={t('Commentaires', 'Comments')}
	subtitle={t(
		'Avis écrits par les apprenants, filtrés par note de la masterclass, longueur et période',
		'Written learner reviews, filtered by masterclass rating, length and period'
	)}
/>

<FilterBar>
	<div class="filter">
		<span class="filter-label">{t('Note de la masterclass', 'Masterclass rating')}</span>
		<GradeToggles bind:value={grades} label={t('Note de la masterclass', 'Masterclass rating')} onchange={sync} />
	</div>
	<div class="filter">
		<span class="filter-label">{t('Période', 'Period')}</span>
		<Segmented
			bind:value={days}
			label={t('Période', 'Period')}
			onchange={sync}
			options={PERIODS.map((d) => ({ value: d, label: t(`${d} j`, `${d} d`), title: t(`${d} derniers jours`, `Last ${d} days`) }))}
		/>
	</div>
	<div class="filter">
		<span class="filter-label">{t('Longueur minimale', 'Minimum length')}</span>
		<Segmented
			bind:value={words}
			label={t("Longueur minimale de l'avis", 'Minimum review length')}
			onchange={sync}
			options={LENGTHS.map((w) => ({ value: w, label: plural(w, t('mot', 'word'), t('mots', 'words')) }))}
		/>
	</div>
	{#snippet aside()}
		{#if !isDefault}<Button variant="ghost" size="sm" onclick={reset}>{t('Réinitialiser', 'Reset')}</Button>{/if}
	{/snippet}
</FilterBar>

<Section
	title={t('Avis', 'Reviews')}
	note={list.status === 'ready'
		? t(
				`${plural(comments.length, 'avis', 'avis')} sur les ${days} derniers jours`,
				`${plural(comments.length, 'review', 'reviews')} in the last ${days} days`
			)
		: undefined}
>
	<Panel>
		<div class="list" aria-busy={list.refreshing} class:dim={list.refreshing}>
			{#if list.status === 'loading'}
				<Skeleton lines={6} />
			{:else if list.status === 'error'}
				<StateBlock error={list.error} onretry={() => list.load()} />
			{:else if comments.length === 0}
				<StateBlock
					kind="empty"
					title={t('Aucun avis pour ces filtres', 'No reviews match these filters')}
					message={t(
						'Élargissez la période, ajoutez des notes ou réduisez la longueur minimale.',
						'Widen the period, add ratings or lower the minimum length.'
					)}
				>
					{#if !isDefault}<Button size="sm" onclick={reset}>{t('Revenir aux filtres par défaut', 'Back to default filters')}</Button>{/if}
				</StateBlock>
			{:else}
				{#each shown as c (c.user_id + c.meeting_id)}
					<Review
						comment={c.comment}
						grade={c.content_grade}
						gradeLabel={t('Note de la masterclass', 'Masterclass rating')}
						date={c.date}
						meetingId={c.meeting_id}
						learner={c.user_fullname}
						learnerId={c.user_id}
						meta={[
							{ label: c.masterclass, href: `${base}/masterclasses/${encodeURIComponent(c.masterclass)}` },
							{ label: t(`Animé par ${personLabel(c.animator)}`, `Hosted by ${personLabel(c.animator)}`), href: `${base}/animateurs/${encodeURIComponent(c.animator)}` },
							...(c.animator_grade != null ? [{ label: t(`Animation notée ${rawGrade(c.animator_grade)}/5`, `Hosting rated ${rawGrade(c.animator_grade)}/5`) }] : [])
						]}
					/>
				{/each}
				{#if comments.length > limit}
					<button class="more" type="button" onclick={() => (limit += PAGE)}>
						{t(
							`Afficher ${Math.min(PAGE, comments.length - limit)} avis de plus (${comments.length - limit} restants)`,
							`Show ${Math.min(PAGE, comments.length - limit)} more reviews (${comments.length - limit} left)`
						)}
					</button>
				{/if}
			{/if}
		</div>
	</Panel>
</Section>

<style>
	.list {
		transition: opacity var(--dur-fast) var(--ease-out);
	}

	.list.dim {
		opacity: 0.6;
	}

	.list :global(.review + .review) {
		border-top: 1px solid var(--line);
		padding-top: var(--space-4);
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
</style>

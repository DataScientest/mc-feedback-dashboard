<script lang="ts">
	/**
	 * Composant signature « copie corrigée » : le commentaire à gauche,
	 * la note dans la marge droite (au-dessus du texte sur mobile).
	 */
	import { band, BAND_LABEL } from '$lib/grades';
	import { day, rawGrade } from '$lib/format';
	import Icon from './Icon.svelte';
	import { t } from '$lib/i18n.svelte';

	interface Props {
		comment: string;
		grade: number | null;
		gradeLabel: string;
		date: string | null;
		meetingId?: string | null;
		meta?: { label: string; href?: string }[];
		learner?: string | null;
		learnerId?: string | null;
	}

	let { comment, grade, gradeLabel, date, meetingId, meta = [], learner, learnerId }: Props = $props();
	const b = $derived(grade == null ? null : band(grade));
	const scope = $derived(/animation|host/i.test(gradeLabel) ? 'animation' : 'masterclass');
	const NEXUS = 'https://nexus.datascientest.com';
</script>

<article class="review">
	<div class="text">
		<p>{comment}</p>
		<div class="who">
			{#each meta as m (m.label)}
				{#if m.href}<a href={m.href}>{m.label}</a>{:else}<span>{m.label}</span>{/if}
			{/each}
			{#if learner && learnerId}
				<a class="ext" href="{NEXUS}/user/{encodeURIComponent(learnerId)}" target="_blank" rel="noopener noreferrer">
					{t('Apprenant :', 'Learner:')} {learner}<Icon name="external" size={12} /><span class="visually-hidden"
						>{t(' (profil Nexus, nouvel onglet)', ' (Nexus profile, new tab)')}</span
					>
				</a>
			{:else if learner}
				<span>{t('Apprenant :', 'Learner:')} {learner}</span>
			{/if}
			{#if meetingId}
				<a class="ext" href="{NEXUS}/meeting/{meetingId}" target="_blank" rel="noopener noreferrer">
					{t('Session sur Nexus', 'Session on Nexus')}<Icon name="external" size={12} /><span class="visually-hidden"
						>{t(' (nouvel onglet)', ' (new tab)')}</span
					>
				</a>
			{/if}
		</div>
	</div>
	<div class="margin">
		{#if b && grade != null}
			<span class="g {b}" aria-label={t(`${gradeLabel} : ${rawGrade(grade)} sur 5`, `${gradeLabel}: ${rawGrade(grade)} out of 5`)}>{rawGrade(grade)}<small>/5</small></span>
			<span class="b {b}">{BAND_LABEL[b]}<span class="sc">&nbsp;· {scope}</span></span>
		{:else}
			<span class="g none">–</span>
		{/if}
		<span class="d">{day(date)}</span>
	</div>
</article>

<style>
	.review {
		display: grid;
		grid-template-columns: minmax(0, 70ch) 168px;
		justify-content: start;
		gap: 0 var(--space-6);
		padding: var(--space-3) var(--space-5) var(--space-4);
	}

	.text p {
		max-width: 70ch;
		color: var(--ink-2);
		font-size: var(--text-comment);
		line-height: 1.6;
		overflow-wrap: anywhere;
	}

	.who {
		display: flex;
		flex-wrap: wrap;
		gap: var(--space-1) var(--space-3);
		margin-top: var(--space-2);
		color: var(--muted);
		font-size: var(--text-caption);
	}

	/* Cibles de 24 px au moins (WCAG 2.2, critère 2.5.8) */
	.who > :global(*) {
		display: inline-flex;
		align-items: center;
		min-height: 24px;
	}

	.who a {
		color: var(--muted);
	}

	.ext {
		display: inline-flex;
		align-items: center;
		gap: 4px;
	}

	.margin {
		display: flex;
		flex-direction: column;
		align-items: flex-start;
		gap: 4px;
		padding-left: var(--space-5);
		border-left: 1px solid var(--lav);
		align-self: stretch;
	}

	.g {
		font: 600 var(--text-grade) / 1 var(--font-head);
		letter-spacing: -0.02em;
		font-variant-numeric: tabular-nums;
	}

	.g small {
		margin-left: 2px;
		font: 500 var(--text-caption) var(--font-body);
		color: var(--muted);
		letter-spacing: 0;
	}

	.b {
		font-size: var(--text-caption);
		font-weight: 600;
	}

	.sc {
		color: var(--muted);
		font-weight: 500;
	}

	.d {
		font-size: var(--text-caption);
		color: var(--muted);
	}

	.crit {
		color: var(--s-crit);
	}
	.watch {
		color: var(--x-watch);
	}
	.ok {
		color: var(--x-ok);
	}
	.top {
		color: var(--s-top);
	}
	.none {
		color: var(--muted);
	}

	@media (max-width: 760px) {
		.review {
			grid-template-columns: minmax(0, 1fr);
			padding: var(--space-3) var(--space-4) var(--space-4);
		}

		.margin {
			order: -1;
			flex-direction: row;
			align-items: baseline;
			gap: var(--space-3);
			margin-bottom: var(--space-2);
			padding-left: 0;
			border-left: 0;
		}

		.g {
			font-size: 1.125rem;
		}
	}
</style>

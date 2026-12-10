<script lang="ts">
	// Sessions d'une fiche, de la plus récente à la plus ancienne
	import { base } from '$app/paths';
	import { count, day, rawGrade } from '$lib/format';
	import type { SessionRow } from '$lib/types';
	import GradeChip from './GradeChip.svelte';
	import { t } from '$lib/i18n.svelte';

	let { rows, showMasterclass = true }: { rows: SessionRow[]; showMasterclass?: boolean } = $props();
	const NEXUS = 'https://nexus.datascientest.com';
</script>

<table>
	<thead>
		<tr>
			<th scope="col">{t('Date', 'Date')}</th>
			{#if showMasterclass}<th scope="col">Masterclass</th>{/if}
			<th scope="col" class="r">{t('Note', 'Rating')}</th>
			<th scope="col" class="r hide-m">{t('Avis', 'Reviews')}</th>
			<th scope="col" class="hide-m">{t('Notes', 'Ratings')}</th>
			<th scope="col"><span class="visually-hidden">{t('Lien Nexus', 'Nexus link')}</span></th>
		</tr>
	</thead>
	<tbody>
		{#each rows as s (s.meeting_id)}
			<tr>
				<td class="nowrap">{day(s.date)}</td>
				{#if showMasterclass}<td><a href="{base}/masterclasses/{encodeURIComponent(s.masterclass)}">{s.masterclass}</a></td>{/if}
				<td class="r"><GradeChip value={s.average} /></td>
				<td class="r hide-m">{count(s.grades)}</td>
				<td class="notes hide-m">{s.notes.filter((n) => n != null).map((n) => rawGrade(n)).join(' ')}</td>
				<td class="r">
					<a href="{NEXUS}/meeting/{s.meeting_id}" target="_blank" rel="noopener noreferrer"
						>Nexus<span class="visually-hidden"
							>{t(` : session du ${day(s.date)} (nouvel onglet)`, `: session of ${day(s.date)} (new tab)`)}</span
						></a
					>
				</td>
			</tr>
		{/each}
	</tbody>
</table>

<style>
	table {
		font-size: var(--text-table);
	}

	/* Notes individuelles : chiffres alignés, sans retour à la ligne */
	.notes {
		color: var(--muted);
		font-variant-numeric: tabular-nums;
		word-spacing: 0.2em;
		white-space: nowrap;
	}

	th,
	td {
		padding: 7px var(--space-3);
		border-top: 1px solid var(--line);
		text-align: left;
		vertical-align: middle;
	}

	thead th {
		position: sticky;
		top: 0;
		border-top: 0;
		background: var(--surface);
		color: var(--muted);
		font-size: var(--text-caption);
		font-weight: 500;
	}

	th:first-child,
	td:first-child {
		padding-left: var(--space-5);
	}

	th:last-child,
	td:last-child {
		padding-right: var(--space-5);
	}

	.r {
		text-align: right;
	}

	@media (max-width: 560px) {
		.hide-m {
			display: none;
		}

		th,
		td {
			padding-inline: var(--space-2);
		}

		th:first-child,
		td:first-child {
			padding-left: var(--space-4);
		}

		th:last-child,
		td:last-child {
			padding-right: var(--space-4);
		}
	}

	.nowrap {
		white-space: nowrap;
	}
</style>

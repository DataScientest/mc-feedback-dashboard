<script lang="ts">
	// Liste d'animateurs notés sur l'échelle fixe (murs du tableau de bord)
	import { base } from '$app/paths';
	import { count, grade, personLabel, plural } from '$lib/format';
	import { t } from '$lib/i18n.svelte';
	import type { WallRow } from '$lib/types';
	import ScoreBar from './ScoreBar.svelte';

	let { rows, emptyText }: { rows: WallRow[]; emptyText: string } = $props();
</script>

{#if rows.length === 0}
	<p class="empty">{emptyText}</p>
{:else}
	<table>
		<thead>
			<tr>
				<th scope="col">{t('Animateur', 'Host')}</th>
				<th scope="col" class="bar-col"><span class="visually-hidden">{t("Note sur l'échelle de 1 à 5", 'Rating on the 1 to 5 scale')}</span></th>
				<th scope="col" class="r">{t('Note', 'Rating')}</th>
				<th scope="col" class="r">Sessions</th>
				<th scope="col" class="r rv">{t('Avis', 'Reviews')}</th>
			</tr>
		</thead>
		<tbody>
			{#each rows as r (r.animator)}
				<tr>
					<th scope="row">
						<a href="{base}/animateurs/{encodeURIComponent(r.animator)}">{personLabel(r.animator)}</a>
						<span class="streak mob">{plural(r.reviews, t('avis', 'review'), t('avis', 'reviews'))}</span>
						{#if r.streak_months > 1}<span class="streak">{t(`${r.streak_months} mois de suite`, `${r.streak_months} months in a row`)}</span>{/if}
					</th>
					<td class="bar-col"><ScoreBar value={r.average} /></td>
					<td class="r v">{grade(r.average)}</td>
					<td class="r">{count(r.sessions)}</td>
					<td class="r rv">{count(r.reviews)}</td>
				</tr>
			{/each}
		</tbody>
	</table>
{/if}

<style>
	table {
		font-size: var(--text-table);
	}

	th,
	td {
		padding: 8px var(--space-3);
		border-top: 1px solid var(--line);
		text-align: left;
		vertical-align: middle;
	}

	thead th {
		border-top: 0;
		padding-top: 0;
		color: var(--muted);
		font-size: var(--text-caption);
		font-weight: 500;
	}

	th:first-child {
		padding-left: var(--space-5);
		font-weight: 500;
	}

	td:last-child,
	th:last-child {
		padding-right: var(--space-5);
	}

	.bar-col {
		width: 38%;
	}

	.r {
		text-align: right;
	}

	.v {
		font-weight: 600;
	}

	.streak {
		display: block;
		color: var(--muted);
		font-size: var(--text-caption);
	}

	.mob {
		display: none;
	}

	.empty {
		padding: var(--space-2) var(--space-5) var(--space-5);
		color: var(--muted);
		font-size: var(--text-meta);
	}

	@media (max-width: 560px) {
		.bar-col {
			width: 80px;
			padding-inline: var(--space-2);
		}

		.rv {
			display: none;
		}

		.streak.mob {
			display: block;
		}

		th:first-child {
			padding-left: var(--space-4);
		}

		td:last-child,
		th:last-child {
			padding-right: var(--space-4);
		}
	}
</style>

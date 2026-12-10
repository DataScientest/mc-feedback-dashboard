<script lang="ts">
	/** Liste de notes sur l'échelle fixe 1–5 : libellé, barre, note, volume. */
	import { count, grade } from '$lib/format';
	import { t } from '$lib/i18n.svelte';
	import ScoreBar from './ScoreBar.svelte';
	import ScaleAxis from './ScaleAxis.svelte';

	let {
		rows,
		nameHeader,
		countUnit,
		limit,
		nowrapName = false
	}: {
		rows: { label: string; href?: string; average: number | null; count: number | null }[];
		nameHeader: string;
		countUnit?: [string, string];
		/** Lignes visibles avant « Voir les N autres » */
		limit?: number;
		/** Noms courts : jamais coupés en milieu de mot */
		nowrapName?: boolean;
	} = $props();

	let expanded = $state(false);
	const unit: [string, string] = $derived(countUnit ?? [t('session', 'session'), t('sessions', 'sessions')]);
	const shown = $derived(limit && !expanded ? rows.slice(0, limit) : rows);
</script>

<table class="bars">
	<thead>
		<tr>
			<th scope="col">{nameHeader}</th>
			<th scope="col" class="bar-col"><span class="visually-hidden">{t("Note sur l'échelle de 1 à 5", 'Rating on the 1 to 5 scale')}</span><ScaleAxis /></th>
			<th scope="col" class="r">{t('Note', 'Rating')}</th>
			<th scope="col" class="r c">{unit[1][0]!.toUpperCase() + unit[1].slice(1)}</th>
		</tr>
	</thead>
	<tbody>
		{#each shown as r (r.label)}
			<tr>
				<th scope="row" class:nowrap={nowrapName}>
					{#if r.href}<a href={r.href}>{r.label}</a>{:else}{r.label}{/if}
					<!-- Mobile : la barre passe sous le nom, qui garde toute la largeur -->
					<span class="bar-under" aria-hidden="true"><ScoreBar value={r.average} /></span>
				</th>
				<td class="bar-col"><ScoreBar value={r.average} /></td>
				<td class="r v">{grade(r.average)}</td>
				<td class="r c">{count(r.count)}</td>
			</tr>
		{/each}
	</tbody>
</table>
{#if limit && rows.length > limit}
	<button class="more" type="button" aria-expanded={expanded} onclick={() => (expanded = !expanded)}>
		{expanded ? t('Réduire la liste', 'Show less') : t(`Voir les ${rows.length - limit} autres`, `Show ${rows.length - limit} more`)}
	</button>
{/if}

<style>
	.bars {
		font-size: var(--text-table);
	}

	th,
	td {
		padding: 7px var(--space-3);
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
		vertical-align: bottom;
	}

	tbody th {
		font-weight: 500;
		overflow-wrap: anywhere;
	}

	tbody th.nowrap {
		overflow-wrap: normal;
		white-space: nowrap;
	}

	th:first-child {
		padding-left: var(--space-5);
		width: 36%;
	}

	td:last-child,
	th:last-child {
		padding-right: var(--space-5);
	}

	.bar-col {
		width: 40%;
	}

	.r {
		text-align: right;
		white-space: nowrap;
	}

	.v {
		font-weight: 600;
	}

	.c {
		color: var(--muted);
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

	.bar-under {
		display: none;
	}

	@media (max-width: 560px) {
		.bar-col {
			display: none;
		}

		.bar-under {
			display: block;
			max-width: 200px;
			margin-top: 6px;
		}

		th:first-child {
			width: auto;
			padding-left: var(--space-4);
		}

		td:last-child,
		th:last-child {
			padding-right: var(--space-4);
		}
	}
</style>

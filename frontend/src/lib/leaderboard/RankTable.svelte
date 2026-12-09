<script lang="ts">
	/** Un classement : rang, écart avec l'autre fenêtre, nom, barre à échelle fixe, note. */
	import { base } from '$app/paths';
	import { grade, personLabel } from '$lib/format';
	import type { BoardTable } from '$lib/types';
	import Icon from '$components/Icon.svelte';
	import ScoreBar from '$components/ScoreBar.svelte';

	let {
		table,
		gaps,
		gapLabel
	}: {
		table: BoardTable;
		/** Écart de rang par libellé : positif = mieux classé sur 30 jours */
		gaps: Map<string, number | null> | null;
		gapLabel: string;
	} = $props();

	const isAnim = $derived(table.type === 'animateur');
	const href = (label: string) =>
		`${base}/${isAnim ? 'animateurs' : 'masterclasses'}/${encodeURIComponent(label)}`;

	function gapText(g: number | null | undefined) {
		if (g == null) return { cls: 'e', text: '–', label: "absent de l'autre classement" };
		if (g === 0) return { cls: 'e', text: '=', label: 'même rang' };
		const n = Math.abs(g);
		return g > 0
			? { cls: 'u', text: String(n), label: `${n} place${n > 1 ? 's' : ''} de mieux sur 30 jours` }
			: { cls: 'd', text: String(n), label: `${n} place${n > 1 ? 's' : ''} de moins sur 30 jours` };
	}
</script>

{#if table.rows.length === 0}
	<p class="empty">Personne ne remplit les conditions de ce classement avec les filtres actuels.</p>
{:else}
	<div class="scroll">
		<table>
			<thead>
				<tr>
					<th scope="col" class="rk">Rang</th>
					{#if gaps}<th scope="col" class="dt" title={gapLabel}>Écart</th>{/if}
					<th scope="col">{isAnim ? 'Animateur' : 'Masterclass'}</th>
					<th scope="col" class="bar-col"><span class="visually-hidden">Note sur l'échelle de 1 à 5</span></th>
					<th scope="col" class="r">Note</th>
				</tr>
			</thead>
			<tbody>
				{#each table.rows as row (row.label)}
					{@const g = gaps ? gapText(gaps.get(row.label)) : null}
					<tr>
						<td class="rk num">{row.rank}</td>
						{#if g}
							<td class="dt {g.cls}">
								<span aria-hidden="true">
									{#if g.cls === 'u'}<Icon name="arrow-up" size={12} />{:else if g.cls === 'd'}<Icon name="arrow-down" size={12} />{/if}{g.text}
								</span>
								<span class="visually-hidden">{g.label}</span>
							</td>
						{/if}
						<th scope="row"><a href={href(row.label)}>{isAnim ? personLabel(row.label) : row.label}</a></th>
						<td class="bar-col"><ScoreBar value={row.average} /></td>
						<td class="r v">{grade(row.average)}</td>
					</tr>
				{/each}
			</tbody>
		</table>
	</div>
{/if}

<style>
	table {
		font-size: var(--text-table);
	}

	th,
	td {
		padding: 7px var(--space-2);
		border-top: 1px solid var(--line);
		text-align: left;
		vertical-align: middle;
	}

	thead th {
		position: sticky;
		top: 0;
		z-index: 1;
		border-top: 0;
		padding-top: 0;
		background: var(--surface);
		color: var(--muted);
		font-size: var(--text-caption);
		font-weight: 500;
	}

	tbody th {
		font-weight: 500;
		overflow-wrap: anywhere;
	}

	.rk {
		width: 48px;
		padding-left: var(--space-5);
		color: var(--muted);
	}

	.dt {
		width: 60px;
		font-size: var(--text-caption);
		font-weight: 600;
		white-space: nowrap;
	}

	.dt span {
		display: inline-flex;
		align-items: center;
		gap: 2px;
	}

	.u {
		color: var(--x-top);
	}

	.d {
		color: var(--x-crit);
	}

	.e {
		color: var(--muted);
	}

	.bar-col {
		width: 34%;
	}

	.r {
		padding-right: var(--space-5);
		text-align: right;
	}

	.v {
		font-weight: 600;
	}

	.empty {
		padding: var(--space-4) var(--space-5) var(--space-5);
		color: var(--muted);
		font-size: var(--text-meta);
	}

	@media (max-width: 560px) {
		.bar-col {
			width: 80px;
			padding-inline: var(--space-1);
		}

		.dt {
			width: 44px;
		}

		.rk {
			padding-left: var(--space-4);
		}

		.r {
			padding-right: var(--space-4);
		}
	}
</style>

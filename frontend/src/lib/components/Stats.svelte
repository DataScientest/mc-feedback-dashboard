<script lang="ts" module>
	export interface StatItem {
		label: string;
		value: string;
		unit?: string;
		/** Ligne de contexte sous le chiffre (fenêtre, comparaison) */
		note?: string;
		delta?: { text: string; direction: 'up' | 'down' | 'flat'; good: boolean | null; label: string };
		small?: boolean;
		chip?: number | null;
	}
</script>

<script lang="ts">
	import Icon from './Icon.svelte';
	import GradeChip from './GradeChip.svelte';

	let { items }: { items: StatItem[] } = $props();
</script>

<dl class="stats" style:--n={items.length}>
	{#each items as item (item.label)}
		<div class="stat">
			<dt>{item.label}</dt>
			<dd>
				<span class="v" class:small={item.small}>{item.value}{#if item.unit}<small>{item.unit}</small>{/if}</span>
				{#if item.delta || item.note || item.chip !== undefined}
					<span class="note">
						{#if item.chip !== undefined}<GradeChip value={item.chip} />{/if}
						{#if item.delta}
							<span
								class="delta"
								class:good={item.delta.good === true}
								class:bad={item.delta.good === false}
								aria-label={item.delta.label}
							>
								{#if item.delta.direction !== 'flat'}<Icon name={item.delta.direction === 'up' ? 'arrow-up' : 'arrow-down'} size={12} />{/if}
								{item.delta.text}
							</span>
						{/if}
						{#if item.note}<span>{item.note}</span>{/if}
					</span>
				{/if}
			</dd>
		</div>
	{/each}
</dl>

<style>
	.stats {
		display: grid;
		grid-template-columns: repeat(var(--n), minmax(0, 1fr));
		margin: 0;
		background: var(--surface);
		border: 1px solid var(--line);
		border-radius: var(--radius-lg);
	}

	.stat {
		padding: var(--space-4) var(--space-5);
		border-left: 1px solid var(--line);
		min-width: 0;
	}

	.stat:first-child {
		border-left: 0;
	}

	dt {
		margin-bottom: var(--space-2);
		color: var(--muted);
		font-size: var(--text-meta);
	}

	dd {
		margin: 0;
	}

	.v {
		display: block;
		font: 600 var(--text-figure) / 1.05 var(--font-head);
		letter-spacing: -0.02em;
		font-variant-numeric: tabular-nums;
	}

	.v.small {
		font-size: var(--text-title);
		line-height: 1.3;
		letter-spacing: 0;
		overflow-wrap: anywhere;
	}

	.v small {
		margin-left: 3px;
		font: 500 var(--text-meta) var(--font-body);
		color: var(--muted);
		letter-spacing: 0;
	}

	.note {
		display: flex;
		flex-wrap: wrap;
		align-items: center;
		gap: 4px 6px;
		margin-top: var(--space-2);
		color: var(--muted);
		font-size: var(--text-caption);
	}

	.delta {
		display: inline-flex;
		align-items: center;
		gap: 2px;
		font-weight: 600;
		color: var(--ink-2);
		font-variant-numeric: tabular-nums;
	}

	.delta.good {
		color: var(--s-top);
	}

	.delta.bad {
		color: var(--x-watch);
	}

	@media (max-width: 1100px) {
		.stats {
			grid-template-columns: repeat(2, minmax(0, 1fr));
		}

		.stat:nth-child(odd) {
			border-left: 0;
		}

		.stat:nth-child(n + 3) {
			border-top: 1px solid var(--line);
		}
	}

	@media (max-width: 560px) {
		.stats {
			grid-template-columns: minmax(0, 1fr);
		}

		.stat {
			border-left: 0;
			padding: var(--space-3) var(--space-4);
		}

		.stat + .stat {
			border-top: 1px solid var(--line);
		}
	}
</style>

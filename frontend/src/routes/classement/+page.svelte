<script lang="ts">
	import { api } from '$lib/api';
	import { firstLoad, resource } from '$lib/resource.svelte';
	import { readInt, writeParams } from '$lib/url-state';
	import { t } from '$lib/i18n.svelte';
	import { page } from '$app/state';
	import type { BoardKey, BoardTable, Leaderboard } from '$lib/types';
	import PageHeader from '$components/PageHeader.svelte';
	import PageSkeleton from '$components/PageSkeleton.svelte';
	import Panel from '$components/Panel.svelte';
	import Pill from '$components/Pill.svelte';
	import Field from '$components/Field.svelte';
	import Switch from '$components/Switch.svelte';
	import CheckChips from '$components/CheckChips.svelte';
	import FilterBar from '$components/FilterBar.svelte';
	import StateBlock from '$components/StateBlock.svelte';
	import Skeleton from '$components/Skeleton.svelte';
	import Button from '$components/Button.svelte';
	import RankTable from '$lib/leaderboard/RankTable.svelte';

	const KEYS: BoardKey[] = ['anim', 'anim30', 'mc', 'mc30'];
	// Fenêtre opposée du même classement, pour l'écart de rang
	const COUNTERPART: Record<BoardKey, BoardKey> = { anim: 'anim30', anim30: 'anim', mc: 'mc30', mc30: 'mc' };
	const DEFAULT_MIN = 20;

	const q = page.url.searchParams;
	const asKey = (v: string | null, d: BoardKey) => (KEYS.includes(v as BoardKey) ? (v as BoardKey) : d);
	const initLeft = asKey(q.get('gauche'), 'anim');
	const initRight = asKey(q.get('droite'), 'anim30');
	const initMin = readInt('min', DEFAULT_MIN);
	let left = $state<BoardKey>(initLeft);
	// Un même classement ne peut pas être affiché des deux côtés
	let right = $state<BoardKey>(initRight === initLeft ? (initLeft === 'anim30' ? 'anim' : 'anim30') : initRight);
	let minSessions = $state(initMin);
	let minInput = $state(String(initMin));
	let activeOnly = $state(q.get('actifs') !== '0');
	// null = rôles par défaut du serveur (Expert)
	let roles = $state<string[] | null>(q.has('roles') ? q.getAll('roles').filter(Boolean) : null);

	function params(l: BoardKey, r: BoardKey) {
		return {
			left: l,
			right: r,
			min_sessions: minSessions,
			active_set: 1,
			active_only: activeOnly ? 1 : 0,
			...(roles !== null ? { roles_set: 1, role: roles } : {})
		};
	}

	const board = resource(
		(signal) => api.get<Leaderboard>('/leaderboard', params(left, right), signal),
		() => [left, right, minSessions, activeOnly, roles?.join()]
	);

	// Fenêtres opposées absentes de l'écran : une requête de plus, mêmes filtres
	const missing = $derived(
		[COUNTERPART[left], COUNTERPART[right]].filter((k, i, a) => k !== left && k !== right && a.indexOf(k) === i)
	);
	const extra = resource(
		(signal) =>
			missing.length
				? api.get<Leaderboard>('/leaderboard', params(missing[0]!, missing[1] ?? missing[0]!), signal)
				: Promise.resolve(null),
		() => [missing.join(), minSessions, activeOnly, roles?.join()]
	);

	const tables = $derived.by(() => {
		const all = new Map<BoardKey, BoardTable>();
		for (const d of [extra.data, board.data]) {
			if (d) {
				all.set(d.left.key, d.left);
				all.set(d.right.key, d.right);
			}
		}
		return all;
	});

	function gapsFor(key: BoardKey): Map<string, number | null> | null {
		const self = tables.get(key);
		const other = tables.get(COUNTERPART[key]);
		if (!self || !other) return null;
		const otherRank = new Map(other.rows.map((r) => [r.label, r.rank]));
		const recent = key.endsWith('30');
		return new Map(
			self.rows.map((r) => {
				const o = otherRank.get(r.label);
				if (o == null) return [r.label, null];
				// Positif = mieux classé sur 30 jours que sur l'historique
				return [r.label, recent ? o - r.rank : r.rank - o];
			})
		);
	}

	const data = $derived(board.data);
	const selectedRoles = $derived(roles ?? data?.selected_roles ?? []);
	const isDefault = $derived(
		left === 'anim' && right === 'anim30' && minSessions === DEFAULT_MIN && activeOnly && roles === null
	);

	function sync() {
		writeParams({
			gauche: left === 'anim' ? null : left,
			droite: right === 'anim30' ? null : right,
			min: minSessions === DEFAULT_MIN ? null : minSessions,
			actifs: activeOnly ? null : 0,
			roles: roles === null ? null : roles.length ? roles : ['']
		});
	}

	function commitMin() {
		const n = Math.round(Number(minInput));
		if (Number.isFinite(n) && n >= 1 && n <= 1000) {
			minSessions = n;
			sync();
		} else minInput = String(minSessions);
	}

	function reset() {
		left = 'anim';
		right = 'anim30';
		minSessions = DEFAULT_MIN;
		minInput = String(DEFAULT_MIN);
		activeOnly = true;
		roles = null;
		sync();
	}

	function minNote(tb: BoardTable) {
		if (tb.min_sessions == null) return t('toutes les sessions', 'all sessions');
		return tb.min_sessions === 1 ? t('1 session minimum', '1 session minimum') : t(`${tb.min_sessions} sessions minimum`, `${tb.min_sessions} sessions minimum`);
	}

	const loaded = firstLoad(() => [board, extra]);
</script>

<PageHeader
	title={t('Classement', 'Leaderboard')}
	subtitle={t("L'écart compare le rang sur 30 jours au rang sur tout l'historique", 'The change compares the 30-day rank with the all-time rank')}
/>

{#if loaded.done}
	<FilterBar>
		<Field label={t('Classement de gauche', 'Left leaderboard')} id="lb-left">
			<select id="lb-left" bind:value={left} onchange={sync}>
				{#each data?.options ?? [] as o (o.key)}
					<option value={o.key} disabled={o.key === right}>{o.label}{o.key === right ? t(' (à droite)', ' (on the right)') : ''}</option>
				{/each}
			</select>
		</Field>
		<Field label={t('Classement de droite', 'Right leaderboard')} id="lb-right">
			<select id="lb-right" bind:value={right} onchange={sync}>
				{#each data?.options ?? [] as o (o.key)}
					<option value={o.key} disabled={o.key === left}>{o.label}{o.key === left ? t(' (à gauche)', ' (on the left)') : ''}</option>
				{/each}
			</select>
		</Field>
		<Field label={t('Sessions minimum (historique)', 'Minimum sessions (all time)')} id="lb-min">
			<input
				id="lb-min"
				class="min"
				type="number"
				inputmode="numeric"
				min="1"
				max="1000"
				bind:value={minInput}
				onchange={commitMin}
				onkeydown={(e) => e.key === 'Enter' && commitMin()}
			/>
		</Field>
		<div class="filter">
			<span class="filter-label">{t('Animateurs', 'Hosts')}</span>
			<Switch
				bind:checked={activeOnly}
				label={t(`Actifs ces ${data?.active_window_days ?? 30} derniers jours`, `Active in the last ${data?.active_window_days ?? 30} days`)}
				onchange={sync}
			/>
		</div>
		{#if data?.roles.length}
			<CheckChips
				legend={t('Rôles', 'Roles')}
				options={data.roles}
				value={selectedRoles}
				onchange={(v) => {
					roles = v;
					sync();
				}}
			/>
		{/if}
		{#snippet aside()}
			{#if !isDefault}<Button variant="ghost" size="sm" onclick={reset}>{t('Réinitialiser', 'Reset')}</Button>{/if}
		{/snippet}
	</FilterBar>

	{#if board.status === 'error'}
		<Panel><StateBlock error={board.error} onretry={() => board.load()} /></Panel>
	{:else}
		<div class="grid" aria-busy={board.refreshing} class:dim={board.refreshing}>
			{#each [left, right] as key (key)}
				{@const tb = tables.get(key)}
				<Panel title={tb?.label ?? t('Chargement…', 'Loading…')} headingLevel={2}>
					{#snippet aside()}{#if tb}<Pill>{minNote(tb)}</Pill>{/if}{/snippet}
					{#if !tb}
						<Skeleton lines={8} />
					{:else}
						<RankTable table={tb} gaps={gapsFor(key)} gapLabel={t("Rang sur l'historique moins rang sur 30 jours", 'All-time rank minus 30-day rank')} />
					{/if}
				</Panel>
			{/each}
		</div>
		{#if selectedRoles.length === 0 && data}
			<p class="hint">{t('Aucun rôle sélectionné : tous les rôles sont inclus.', 'No role selected: all roles are included.')}</p>
		{/if}
	{/if}
{:else}
	<PageSkeleton />
{/if}

<style>
	.min {
		width: 7rem;
	}

	.grid {
		display: grid;
		grid-template-columns: repeat(2, minmax(0, 1fr));
		gap: var(--space-5);
		align-items: start;
		transition: opacity var(--dur-fast) var(--ease-out);
	}

	.grid.dim {
		opacity: 0.6;
	}

	.hint {
		margin-top: var(--space-3);
		color: var(--muted);
		font-size: var(--text-caption);
	}

	@media (max-width: 1100px) {
		.grid {
			grid-template-columns: minmax(0, 1fr);
		}
	}
</style>

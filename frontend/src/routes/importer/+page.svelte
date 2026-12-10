<script lang="ts">
	import { api, ApiError } from '$lib/api';
	import { app } from '$lib/app-state.svelte';
	import { toasts } from '$lib/toasts.svelte';
	import { plural } from '$lib/format';
	import type { UploadResult } from '$lib/types';
	import PageHeader from '$components/PageHeader.svelte';
	import Panel from '$components/Panel.svelte';
	import Button from '$components/Button.svelte';
	import Icon from '$components/Icon.svelte';
	import { i18n, t } from '$lib/i18n.svelte';

	const SLOTS = [
		{ field: 'mc_file_fr', group: 'Masterclasses', lang: 'Français', langEn: 'French' },
		{ field: 'mc_file_en', group: 'Masterclasses', lang: 'Anglais', langEn: 'English' },
		{ field: 'ta_file_fr', group: 'TechAway', lang: 'Français', langEn: 'French' },
		{ field: 'ta_file_en', group: 'TechAway', lang: 'Anglais', langEn: 'English' }
	] as const;
	// Où trouver chaque export dans Nexus
	const SOURCES: Record<string, string> = {
		Masterclasses: 'post_meeting_masterclass',
		TechAway: 'techaway_post_tp'
	};
	type Field = (typeof SLOTS)[number]['field'];

	let files = $state<Partial<Record<Field, File>>>({});
	let busy = $state(false);
	let result = $state<UploadResult | null>(null);
	let failure = $state<{ message: string; rejected: UploadResult['rejected'] } | null>(null);
	const chosen = $derived(Object.values(files).filter(Boolean).length);

	const fileSize = (bytes: number) =>
		bytes < 1048576
			? `${Math.max(1, Math.round(bytes / 1024))} ${t('Ko', 'KB')}`
			: `${(bytes / 1048576).toLocaleString(i18n.intl, { maximumFractionDigits: 1 })} ${t('Mo', 'MB')}`;

	function pick(field: Field, input: HTMLInputElement) {
		const file = input.files?.[0];
		if (!file) return;
		if (!file.name.toLowerCase().endsWith('.csv')) {
			toasts.error(t(`« ${file.name} » n'est pas un fichier .csv.`, `“${file.name}” is not a .csv file.`));
			input.value = '';
			return;
		}
		files = { ...files, [field]: file };
	}

	function clear(field: Field) {
		const next = { ...files };
		delete next[field];
		files = next;
		const input = document.getElementById(field) as HTMLInputElement | null;
		if (input) input.value = '';
	}

	async function submit(event: SubmitEvent) {
		event.preventDefault();
		if (!chosen) return;
		const form = new FormData();
		for (const [field, file] of Object.entries(files)) if (file) form.append(field, file);
		busy = true;
		result = null;
		failure = null;
		try {
			result = await api.upload<UploadResult>('/upload', form);
			toasts.success(
				t(
					`${plural(result.saved.length, 'fichier importé', 'fichiers importés')}, données recalculées.`,
					`${plural(result.saved.length, 'file imported', 'files imported')}, data recalculated.`
				)
			);
			for (const s of SLOTS) clear(s.field);
			await app.dataChanged();
		} catch (e) {
			const err = e instanceof ApiError ? e : null;
			failure = {
				message: err?.message ?? t("L'import a échoué.", 'Import failed.'),
				rejected: ((err?.details as { rejected?: UploadResult['rejected'] } | undefined)?.rejected ?? [])
			};
		} finally {
			busy = false;
		}
	}

	const slotLabel = (field: string) => {
		const s = SLOTS.find((x) => x.field === field);
		return s ? `${s.group}, ${t(s.lang.toLowerCase(), s.langEn)}` : field;
	};
</script>

<PageHeader
	title={t('Importer des fichiers', 'Import files')}
	subtitle={t(
		'Exports CSV de Nexus Insights. Un fichier valide remplace la source correspondante, les autres sources sont conservées.',
		'CSV exports from Nexus Insights. A valid file replaces the matching source; other sources are kept.'
	)}
/>

<form onsubmit={submit} class="layout">
	<Panel title={t('Fichiers à importer', 'Files to import')} headingLevel={2}>
		<div class="slots">
			{#each ['Masterclasses', 'TechAway'] as group (group)}
				<fieldset>
					<legend>{group}</legend>
					<p class="source">Nexus › Insights › Surveys › <code>{SOURCES[group]}</code></p>
					{#each SLOTS.filter((s) => s.group === group) as s (s.field)}
						{@const f = files[s.field]}
						<div class="slot" class:filled={!!f}>
							<input id={s.field} type="file" accept=".csv,text/csv" class="visually-hidden" onchange={(e) => pick(s.field, e.currentTarget)} />
							<label for={s.field}>
								<Icon name={f ? 'file' : 'upload'} size={16} />
								<span class="txt">
									<b>{t(s.lang, s.langEn)}</b>
									<small>{f ? `${f.name} · ${fileSize(f.size)}` : t('Choisir un fichier .csv', 'Choose a .csv file')}</small>
								</span>
							</label>
							{#if f}
								<button type="button" class="rm" onclick={() => clear(s.field)}>
									<Icon name="close" size={14} /><span class="visually-hidden">{t(`Retirer ${f.name}`, `Remove ${f.name}`)}</span>
								</button>
							{/if}
						</div>
					{/each}
				</fieldset>
			{/each}
		</div>
		<div class="foot">
			<p>
				{chosen
					? plural(chosen, t('fichier sélectionné', 'file selected'), t('fichiers sélectionnés', 'files selected'))
					: t('Aucun fichier sélectionné', 'No file selected')}
			</p>
			<Button variant="primary" type="submit" icon="upload" loading={busy} disabled={!chosen}>
				{busy ? t('Import et recalcul…', 'Importing and recalculating…') : t('Importer et recalculer', 'Import and recalculate')}
			</Button>
		</div>
	</Panel>

	<div class="side">
		{#if failure}
			<div class="report bad" role="alert">
				<p><b>{failure.message}</b></p>
				{#if failure.rejected.length}
					<ul>
						{#each failure.rejected as r (r.field)}<li><b>{r.file}</b> ({slotLabel(r.field)}){t(' : ', ': ')}{r.reason}</li>{/each}
					</ul>
				{/if}
			</div>
		{/if}
		{#if result}
			<div class="report good" role="status">
				<p>
					<b>{plural(result.saved.length, t('fichier importé', 'file imported'), t('fichiers importés', 'files imported'))}</b>{t(
						', toutes les pages utilisent les nouvelles données.',
						', all pages now use the new data.'
					)}
				</p>
				<ul>
					{#each result.saved as s (s.field)}<li><Icon name="check" size={12} /> {s.file} ({slotLabel(s.field)})</li>{/each}
				</ul>
				{#if result.rejected.length}
					<p>{t('Ignorés :', 'Skipped:')}</p>
					<ul>
						{#each result.rejected as r (r.field)}<li><b>{r.file}</b>{t(' : ', ': ')}{r.reason}</li>{/each}
					</ul>
				{/if}
			</div>
		{/if}
		<Panel title={t('Ce qui est vérifié', 'What is checked')} headingLevel={2}>
			<ul class="rules">
				<li>{t('Extension', 'Extension')} <b>.csv</b> {t('uniquement.', 'only.')}</li>
				<li>
					{t(
						'Le fichier doit être un export Nexus Insights : les colonnes attendues sont contrôlées.',
						'The file must be a Nexus Insights export: the expected columns are checked.'
					)}
				</li>
				<li>{t('Un fichier refusé ne remplace jamais la source précédente.', 'A rejected file never replaces the previous source.')}</li>
				<li>{t("Après l'import, toutes les données sont recalculées.", 'After import, all data is recalculated.')}</li>
			</ul>
		</Panel>
	</div>
</form>

<style>
	.layout {
		display: grid;
		grid-template-columns: minmax(0, 3fr) minmax(0, 2fr);
		gap: var(--space-5);
		align-items: start;
	}

	.slots {
		display: grid;
		gap: var(--space-5);
		padding: 0 var(--space-5);
	}

	fieldset {
		margin: 0;
		padding: 0;
		border: 0;
		min-width: 0;
	}

	legend {
		margin-bottom: var(--space-2);
		padding: 0;
		color: var(--ink-2);
		font-size: var(--text-meta);
		font-weight: 600;
	}

	.source {
		margin: 0 0 var(--space-3);
		color: var(--muted);
		font-size: var(--text-caption);
	}

	.source code {
		font-family: var(--font-mono);
		color: var(--ink-2);
	}

	.slot {
		position: relative;
		display: flex;
		align-items: center;
	}

	.slot + .slot {
		margin-top: var(--space-2);
	}

	label {
		display: flex;
		flex: 1;
		align-items: center;
		gap: var(--space-3);
		min-width: 0;
		min-height: 52px;
		padding: var(--space-2) var(--space-4);
		border: 1px dashed var(--line-strong);
		border-radius: var(--radius-md);
		background: var(--ground);
		color: var(--muted);
		cursor: pointer;
		transition:
			border-color var(--dur-fast) var(--ease-out),
			background-color var(--dur-fast) var(--ease-out);
	}

	label:hover {
		border-color: var(--muted);
		color: var(--ink);
	}

	.slot:has(input:focus-visible) label {
		outline: 2px solid var(--focus);
		outline-offset: 2px;
	}

	.filled label {
		border-style: solid;
		border-color: var(--ink);
		background: var(--surface);
		color: var(--ink);
		padding-right: 44px;
	}

	.txt {
		min-width: 0;
	}

	.txt b {
		display: block;
		color: var(--ink);
		font-size: var(--text-meta);
		font-weight: 500;
	}

	.txt small {
		display: block;
		overflow: hidden;
		font-size: var(--text-caption);
		text-overflow: ellipsis;
		white-space: nowrap;
	}

	.rm {
		position: absolute;
		right: 8px;
		display: grid;
		place-items: center;
		width: 30px;
		height: 30px;
		border: 0;
		border-radius: var(--radius-sm);
		background: none;
		color: var(--muted);
	}

	.rm:hover {
		background: var(--surface-sunken);
		color: var(--ink);
	}

	.foot {
		display: flex;
		flex-wrap: wrap;
		align-items: center;
		justify-content: space-between;
		gap: var(--space-3);
		margin-top: var(--space-5);
		padding: var(--space-4) var(--space-5);
		border-top: 1px solid var(--line);
	}

	.foot p {
		color: var(--muted);
		font-size: var(--text-meta);
	}

	.side {
		display: grid;
		gap: var(--space-5);
	}

	.report {
		padding: var(--space-4) var(--space-5);
		border-radius: var(--radius-lg);
		font-size: var(--text-meta);
	}

	.report ul {
		margin: var(--space-2) 0 0;
		padding-left: var(--space-4);
	}

	.report li + li {
		margin-top: 4px;
	}

	.good {
		background: var(--t-top);
		color: var(--x-top);
	}

	.good ul {
		padding-left: 0;
		list-style: none;
	}

	.bad {
		background: var(--t-crit);
		color: var(--x-crit);
	}

	.rules {
		margin: 0;
		padding: 0 var(--space-5) var(--space-5) calc(var(--space-5) + var(--space-4));
		color: var(--ink-2);
		font-size: var(--text-meta);
	}

	.rules li + li {
		margin-top: var(--space-2);
	}

	@media (max-width: 1100px) {
		.layout {
			grid-template-columns: minmax(0, 1fr);
		}
	}

	@media (max-width: 760px) {
		.slots {
			padding: 0 var(--space-4);
		}
	}
</style>

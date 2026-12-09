<script lang="ts">
	import { base } from '$app/paths';
	import { api, ApiError } from '$lib/api';
	import { app } from '$lib/app-state.svelte';
	import { firstLoad, resource } from '$lib/resource.svelte';
	import { toasts } from '$lib/toasts.svelte';
	import { day, personLabel, plural } from '$lib/format';
	import type { SlackAction, SlackPreview } from '$lib/types';
	import PageHeader from '$components/PageHeader.svelte';
	import PageSkeleton from '$components/PageSkeleton.svelte';
	import Panel from '$components/Panel.svelte';
	import Button from '$components/Button.svelte';
	import Dialog from '$components/Dialog.svelte';
	import GradeChip from '$components/GradeChip.svelte';
	import StateBlock from '$components/StateBlock.svelte';
	import Skeleton from '$components/Skeleton.svelte';

	const RECAPS: { action: SlackAction; title: string; what: string }[] = [
		{
			action: 'wof',
			title: 'Animateurs au-dessus de 4,8',
			what: "Félicite les animateurs dont la note d'animation dépasse 4,8 sur les 30 derniers jours."
		},
		{
			action: 'wos',
			title: 'Animateurs sous 4,0',
			what: "Signale les animateurs dont la note d'animation est sous 4,0 sur les 30 derniers jours."
		},
		{
			action: 'bad',
			title: 'Sessions peu appréciées',
			what: 'Liste les sessions de la semaine dont la masterclass a reçu une note moyenne de 3 ou moins.'
		}
	];

	const previews = Object.fromEntries(
		RECAPS.map((r) => [
			r.action,
			resource((signal) => api.get<SlackPreview>('/slack/preview', { action: r.action }, signal))
		])
	) as Record<SlackAction, ReturnType<typeof resource<SlackPreview>>>;

	const channel = $derived(app.session?.slack_channel ?? null);
	let confirming = $state<SlackAction | null>(null);
	let sending = $state(false);
	const current = $derived(RECAPS.find((r) => r.action === confirming));
	const currentItems = $derived(confirming ? (previews[confirming].data?.items.length ?? 0) : 0);

	async function send() {
		if (!confirming) return;
		const action = confirming;
		sending = true;
		try {
			await api.post('/slack/send', { action });
			toasts.success(`Récap « ${RECAPS.find((r) => r.action === action)?.title} » publié sur ${channel}.`);
			confirming = null;
		} catch (e) {
			toasts.error(e instanceof ApiError ? e.message : "L'envoi a échoué.");
		} finally {
			sending = false;
		}
	}

	const str = (v: unknown) => (v == null ? '' : String(v));
	const num = (v: unknown) => (typeof v === 'number' ? v : null);

	const loaded = firstLoad(() => Object.values(previews));
</script>

<PageHeader
	title="Récaps Slack"
	subtitle={channel ? `Publiés dans ${channel}. Vérifiez l'aperçu avant d'envoyer.` : 'Aucun canal Slack configuré'}
/>

{#if !channel && app.session}
	<Panel>
		<StateBlock
			kind="empty"
			title="Aucun canal Slack configuré"
			message="Renseignez la variable SLACK_CHANNEL sur le serveur pour activer l'envoi. Les aperçus restent consultables."
			compact
		/>
	</Panel>
{/if}

{#if loaded.done}
	<div class="recaps">
		{#each RECAPS as r (r.action)}
			{@const p = previews[r.action]}
			{@const items = p.data?.items ?? []}
			<Panel title={r.title} headingLevel={2}>
				<p class="what">{r.what}</p>
				{#if p.status === 'loading'}
					<Skeleton lines={3} />
				{:else if p.status === 'error'}
					<StateBlock error={p.error} onretry={() => p.load()} compact />
				{:else if items.length === 0}
					<p class="none">Rien à publier pour l'instant : le message serait vide, l'envoi est désactivé.</p>
				{:else}
					<p class="count">Aperçu : {plural(items.length, 'ligne', 'lignes')}</p>
					<ul class="items">
						{#each items as it, i (i)}
							<li>
								{#if r.action === 'bad'}
									<span class="main">
										<a href="{base}/masterclasses/{encodeURIComponent(str(it.masterclass))}">{str(it.masterclass)}</a>
										<small>{personLabel(str(it.animator))} · {day(str(it.date))} · {plural(num(it.reviews) ?? 0, 'avis', 'avis')}</small>
									</span>
								{:else}
									<span class="main">
										<a href="{base}/animateurs/{encodeURIComponent(str(it.animator))}">{personLabel(str(it.animator))}</a>
										<small>{plural(num(it.sessions) ?? 0, 'session', 'sessions')}{(num(it.streak_months) ?? 0) > 1 ? ` · ${it.streak_months} mois de suite` : ''}</small>
									</span>
								{/if}
								<GradeChip value={num(it.average)} />
							</li>
						{/each}
					</ul>
				{/if}
				<div class="send">
					<Button
						variant="primary"
						size="sm"
						icon="send"
						disabled={!channel || p.status !== 'ready' || items.length === 0}
						onclick={() => (confirming = r.action)}
					>
						Envoyer sur Slack…
					</Button>
				</div>
			</Panel>
		{/each}
	</div>

	<Dialog
		open={confirming !== null}
		title="Publier ce récap sur Slack ?"
		size="sm"
		dismissible={!sending}
		onclose={() => (confirming = null)}
	>
		{#if current}
			<p class="confirm">
				Le récap <b>{current.title}</b> ({plural(currentItems, 'ligne', 'lignes')}) sera publié dans <b>{channel}</b>, visible
				par tous les membres du canal. Un message publié ne peut pas être retiré depuis ce tableau de bord.
			</p>
		{/if}
		{#snippet actions()}
			<Button onclick={() => (confirming = null)} disabled={sending}>Annuler</Button>
			<Button variant="primary" icon="send" loading={sending} onclick={send}>
				{sending ? 'Publication…' : `Publier dans ${channel}`}
			</Button>
		{/snippet}
	</Dialog>
{:else}
	<PageSkeleton />
{/if}

<style>
	.recaps {
		display: grid;
		grid-template-columns: repeat(3, minmax(0, 1fr));
		gap: var(--space-5);
		align-items: start;
		margin-top: var(--space-2);
	}

	.what,
	.count,
	.none {
		padding: 0 var(--space-5);
		color: var(--muted);
		font-size: var(--text-meta);
	}

	.count {
		margin-top: var(--space-3);
		color: var(--ink-2);
		font-size: var(--text-caption);
		font-weight: 500;
	}

	.none {
		padding-block: var(--space-3) var(--space-5);
	}

	.items {
		margin: var(--space-2) 0 0;
		padding: 0;
		list-style: none;
	}

	.send {
		padding: var(--space-4) var(--space-5);
		border-top: 1px solid var(--line);
	}

	li {
		display: flex;
		align-items: center;
		justify-content: space-between;
		gap: var(--space-3);
		padding: 7px var(--space-5);
		border-top: 1px solid var(--line);
		font-size: var(--text-table);
	}

	.main {
		min-width: 0;
	}

	.main a {
		font-weight: 500;
		overflow-wrap: anywhere;
	}

	small {
		display: block;
		color: var(--muted);
		font-size: var(--text-caption);
	}

	.confirm {
		font-size: var(--text-body);
	}

	@media (max-width: 1100px) {
		.recaps {
			grid-template-columns: minmax(0, 1fr);
		}
	}
</style>

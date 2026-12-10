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
	import { i18n, t } from '$lib/i18n.svelte';

	// Textes en getters : t() est relu à chaque rendu, donc suit la langue
	const RECAPS: { action: SlackAction; readonly title: string; readonly what: string }[] = [
		{
			action: 'wof',
			get title() {
				return t('Animateurs au-dessus de 4,8', 'Hosts above 4.8');
			},
			get what() {
				return t(
					"Félicite les animateurs dont la note d'animation dépasse 4,8 sur les 30 derniers jours.",
					'Congratulates hosts whose hosting rating is above 4.8 over the last 30 days.'
				);
			}
		},
		{
			action: 'wos',
			get title() {
				return t('Animateurs sous 4,0', 'Hosts below 4.0');
			},
			get what() {
				return t(
					"Signale les animateurs dont la note d'animation est sous 4,0 sur les 30 derniers jours.",
					'Flags hosts whose hosting rating is below 4.0 over the last 30 days.'
				);
			}
		},
		{
			action: 'bad',
			get title() {
				return t('Sessions peu appréciées', 'Poorly rated sessions');
			},
			get what() {
				return t(
					'Liste les sessions de la semaine dont la masterclass a reçu une note moyenne sous 4,0.',
					"Lists this week's sessions whose masterclass received an average rating below 4.0."
				);
			}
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
			const title = RECAPS.find((r) => r.action === action)?.title;
			toasts.success(t(`Récap « ${title} » publié sur ${channel}.`, `Recap “${title}” posted to ${channel}.`));
			confirming = null;
		} catch (e) {
			toasts.error(e instanceof ApiError ? e.message : t("L'envoi a échoué.", 'Sending failed.'));
		} finally {
			sending = false;
		}
	}

	let pinging = $state(false);
	async function ping() {
		pinging = true;
		try {
			await api.post('/slack/ping', {});
			toasts.success(t(`Message « test » envoyé dans ${channel}.`, `“test” message sent to ${channel}.`));
		} catch (e) {
			toasts.error(e instanceof ApiError ? e.message : t("Le test Slack a échoué.", 'Slack test failed.'));
		} finally {
			pinging = false;
		}
	}

	const str = (v: unknown) => (v == null ? '' : String(v));
	const num = (v: unknown) => (typeof v === 'number' ? v : null);

	const loaded = firstLoad(() => Object.values(previews));
</script>

<PageHeader
	title={t('Récaps Slack', 'Slack recaps')}
	subtitle={channel
		? t(`Publiés dans ${channel}. Vérifiez l'aperçu avant d'envoyer.`, `Posted to ${channel}. Check the preview before sending.`)
		: t('Aucun canal Slack configuré', 'No Slack channel configured')}
>
	{#snippet tools()}
		{#if channel}
			<Button variant="ghost" size="sm" loading={pinging} onclick={ping} title={t(`Envoie « test » dans ${channel}`, `Sends “test” to ${channel}`)}>
				{t('Tester Slack', 'Test Slack')}
			</Button>
		{/if}
	{/snippet}
</PageHeader>

{#if !channel && app.session}
	<Panel>
		<StateBlock
			kind="empty"
			title={t('Aucun canal Slack configuré', 'No Slack channel configured')}
			message={t(
				"Renseignez la variable SLACK_CHANNEL sur le serveur pour activer l'envoi. Les aperçus restent consultables.",
				'Set the SLACK_CHANNEL variable on the server to enable sending. Previews remain available.'
			)}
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
					<p class="none">
						{t(
							"Rien à publier pour l'instant : le message serait vide, l'envoi est désactivé.",
							'Nothing to post yet: the message would be empty, so sending is disabled.'
						)}
					</p>
				{:else}
					<p class="count">{t('Aperçu :', 'Preview:')} {plural(items.length, t('ligne', 'line'), t('lignes', 'lines'))}</p>
					<ul class="items">
						{#each items as it, i (i)}
							<li>
								{#if r.action === 'bad'}
									<span class="main">
										<a href="{base}/masterclasses/{encodeURIComponent(str(it.masterclass))}">{str(it.masterclass)}</a>
										<small>{personLabel(str(it.animator))} · {day(str(it.date))} · {plural(num(it.reviews) ?? 0, t('avis', 'review'), t('avis', 'reviews'))}</small>
									</span>
								{:else}
									<span class="main">
										<a href="{base}/animateurs/{encodeURIComponent(str(it.animator))}">{personLabel(str(it.animator))}</a>
										<small>{plural(num(it.sessions) ?? 0, 'session', 'sessions')}{(num(it.streak_months) ?? 0) > 1 ? t(` · ${it.streak_months} mois de suite`, ` · ${it.streak_months} months in a row`) : ''}</small>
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
						{t('Envoyer sur Slack…', 'Send to Slack…')}
					</Button>
				</div>
			</Panel>
		{/each}
	</div>

	<Dialog
		open={confirming !== null}
		title={t('Publier ce récap sur Slack ?', 'Post this recap to Slack?')}
		size="sm"
		dismissible={!sending}
		onclose={() => (confirming = null)}
	>
		{#if current}
			<p class="confirm">
				{#if i18n.locale === 'en'}
					The recap <b>{current.title}</b> ({plural(currentItems, 'line', 'lines')}) will be posted to <b>{channel}</b>, visible
					to all channel members. A posted message cannot be removed from this dashboard.
				{:else}
					Le récap <b>{current.title}</b> ({plural(currentItems, 'ligne', 'lignes')}) sera publié dans <b>{channel}</b>, visible
					par tous les membres du canal. Un message publié ne peut pas être retiré depuis ce tableau de bord.
				{/if}
			</p>
		{/if}
		{#snippet actions()}
			<Button onclick={() => (confirming = null)} disabled={sending}>{t('Annuler', 'Cancel')}</Button>
			<Button variant="primary" icon="send" loading={sending} onclick={send}>
				{sending ? t('Publication…', 'Posting…') : t(`Publier dans ${channel}`, `Post to ${channel}`)}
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

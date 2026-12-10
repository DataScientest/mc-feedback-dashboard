<script lang="ts">
	import '@fontsource-variable/inter';
	import '@fontsource-variable/work-sans';
	import '$lib/styles/base.css';

	import type { Snippet } from 'svelte';
	import { onMount } from 'svelte';
	import { base } from '$app/paths';
	import { afterNavigate, goto } from '$app/navigation';
	import { page } from '$app/state';
	import { app } from '$lib/app-state.svelte';
	import { api, setUnauthorizedHandler } from '$lib/api';
	import Shell from '$components/Shell.svelte';
	import Toaster from '$components/Toaster.svelte';
	import CredentialsDialog from '$components/CredentialsDialog.svelte';
	import StateBlock from '$components/StateBlock.svelte';
	import { t } from '$lib/i18n.svelte';

	let { children }: { children: Snippet } = $props();

	const LOGIN = `${base}/connexion`;
	const onLogin = $derived(page.url.pathname === LOGIN);
	let ready = $state(false);

	function toLogin() {
		if (page.url.pathname === LOGIN) return;
		const next = page.url.pathname + page.url.search;
		goto(`${LOGIN}?suite=${encodeURIComponent(next)}`, { replaceState: true });
	}

	onMount(async () => {
		setUnauthorizedHandler(() => {
			if (app.session) app.session.authenticated = false;
			toLogin();
		});
		// Polices prêtes avant le premier rendu : leur échange ne décale pas la
		// page. Elles se chargent pendant la lecture de la session ; plafond 1,5 s.
		const fonts = Promise.race([
			Promise.all(['1em "Inter Variable"', '600 1em "Work Sans Variable"'].map((f) => document.fonts.load(f))),
			new Promise((resolve) => setTimeout(resolve, 1500))
		]).catch(() => {});
		const [session] = await Promise.all([app.loadSession(), fonts]);
		if (session && !session.authenticated) toLogin();
		else recordVisit(page.route.id, page.params, page.url.pathname);
		ready = true;
	});

	// Pages vues pour `make visits` : une navigation = une visite, chargement initial compris
	function recordVisit(route: string | null | undefined, params: Partial<Record<string, string>> | null | undefined, path: string) {
		if (!route || !app.session?.authenticated) return;
		api.post('/visit', { route, params, path }).catch(() => {});
	}

	// Le chargement initial est compté après la lecture de la session (onMount)
	// Un filtre (URL réécrite) ou une ancre sur la même page n'est pas une nouvelle visite
	afterNavigate(({ from, to, type }) => {
		if (type === 'enter' || !to || from?.url.pathname === to.url.pathname) return;
		recordVisit(to.route.id, to.params, to.url.pathname);
	});

	// Thème saisonnier : chargé à la demande, aucun octet quand il est désactivé
	const theme = $derived(app.session?.seasonal_theme ?? null);
</script>

{#if !ready}
	<div class="boot" aria-busy="true"></div>
{:else if app.sessionError && !app.session}
	<main class="boot-error">
		<StateBlock kind="error" title={t('Le serveur ne répond pas', 'The server is not responding')} error={app.sessionError} onretry={() => location.reload()} />
	</main>
{:else if onLogin}
	{@render children()}
{:else if app.session?.authenticated}
	<Shell>{@render children()}</Shell>
	<CredentialsDialog />
{/if}

{#if ready && theme === 'christmas'}
	{#await import('$lib/themes/christmas/Christmas.svelte') then { default: Christmas }}
		<Christmas />
	{/await}
{/if}

<Toaster />

<style>
	.boot {
		min-height: 100dvh;
		background: linear-gradient(90deg, var(--rail) var(--rail-width), var(--ground) var(--rail-width));
	}

	@media (max-width: 900px) {
		.boot {
			background: var(--ground);
		}
	}

	.boot-error {
		max-width: 560px;
		margin: 15vh auto 0;
		padding: 0 var(--space-4);
	}
</style>

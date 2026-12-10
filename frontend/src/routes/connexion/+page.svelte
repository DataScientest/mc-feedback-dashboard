<script lang="ts">
	import { base } from '$app/paths';
	import { goto } from '$app/navigation';
	import { page } from '$app/state';
	import { api, ApiError } from '$lib/api';
	import { app } from '$lib/app-state.svelte';
	import Button from '$components/Button.svelte';
	import Field from '$components/Field.svelte';
	import { t } from '$lib/i18n.svelte';

	let email = $state('');
	let password = $state('');
	let error = $state<string | null>(null);
	let missing = $state<{ email?: boolean; password?: boolean }>({});
	let busy = $state(false);

	function nextUrl() {
		const next = page.url.searchParams.get('suite');
		// Seulement un chemin interne à l'application (pas de redirection ouverte)
		return next && next.startsWith(`${base}/`) && !next.startsWith('//') ? next : `${base}/`;
	}

	$effect(() => {
		if (app.session?.authenticated) goto(nextUrl(), { replaceState: true });
	});

	async function submit(event: SubmitEvent) {
		event.preventDefault();
		missing = { email: !email.trim(), password: !password };
		if (missing.email || missing.password) {
			error = t("Saisissez l'adresse e-mail et le mot de passe.", 'Enter your email address and password.');
			return;
		}
		busy = true;
		error = null;
		try {
			await api.post('/login', { email: email.trim(), password });
			password = '';
			await app.loadSession();
		} catch (e) {
			error = e instanceof ApiError ? e.message : t('Connexion impossible.', 'Unable to sign in.');
		} finally {
			busy = false;
		}
	}
</script>

<svelte:head><title>{t('Connexion · Qualité des masterclasses', 'Sign in · Masterclass quality')}</title></svelte:head>

<main class="login">
	<div class="card">
		<p class="brand"><b>liora</b><span>{t('Qualité des masterclasses', 'Masterclass quality')}</span></p>
		<h1>{t('Se connecter', 'Sign in')}</h1>
		<p class="lead">
			{t(
				"Utilisez vos identifiants Nexus. Ils sont vérifiés par Nexus, chiffrés sur le serveur, puis partagés par toute l'équipe pour l'actualisation des données.",
				'Use your Nexus credentials. They are verified by Nexus, encrypted on the server, then shared by the whole team to refresh the data.'
			)}
		</p>

		<form onsubmit={submit} novalidate>
			{#if error}
				<p class="error" role="alert">{error}</p>
			{/if}
			<Field label={t('Adresse e-mail Nexus', 'Nexus email address')} id="email">
				<input
					id="email"
					type="email"
					autocomplete="username"
					bind:value={email}
					aria-invalid={missing.email || undefined}
					required
				/>
			</Field>
			<Field label={t('Mot de passe', 'Password')} id="password">
				<input
					id="password"
					type="password"
					autocomplete="current-password"
					bind:value={password}
					aria-invalid={missing.password || undefined}
					required
				/>
			</Field>
			<Button variant="primary" type="submit" loading={busy}>{busy ? t('Vérification…', 'Verifying…') : t('Se connecter', 'Sign in')}</Button>
		</form>
	</div>
</main>

<style>
	/* Fond navy jusque sous la gouttière de défilement, seulement sur cet écran */
	:global(html:has(.login)) {
		background: var(--rail);
	}

	.login {
		display: grid;
		place-items: center;
		min-height: 100dvh;
		padding: var(--space-6) var(--space-4);
		background: var(--rail);
	}

	.card {
		width: min(100%, 400px);
		padding: var(--space-8);
		border-radius: var(--radius-lg);
		background: var(--surface);
		box-shadow: var(--shadow-overlay);
	}

	.brand {
		margin-bottom: var(--space-8);
	}

	.brand b {
		display: block;
		font: 700 1.5rem / 1 var(--font-head);
		letter-spacing: -0.03em;
	}

	.brand span {
		display: block;
		margin-top: 4px;
		color: var(--muted);
		font-size: var(--text-caption);
	}

	h1 {
		font-size: 1.375rem;
		font-weight: 600;
		letter-spacing: -0.02em;
	}

	.lead {
		margin-top: var(--space-2);
		color: var(--muted);
		font-size: var(--text-meta);
	}

	form {
		display: flex;
		flex-direction: column;
		gap: var(--space-4);
		margin-top: var(--space-6);
	}

	form :global(.btn) {
		min-height: 40px;
		margin-top: var(--space-2);
	}

	.error {
		padding: var(--space-3);
		border-radius: var(--radius-md);
		background: var(--t-crit);
		color: var(--x-crit);
		font-size: var(--text-meta);
		font-weight: 500;
	}

	@media (max-width: 480px) {
		.card {
			padding: var(--space-6) var(--space-5);
		}
	}
</style>

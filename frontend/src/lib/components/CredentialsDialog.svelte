<script lang="ts">
	// Identifiants Nexus demandés quand l'actualisation n'en trouve pas d'enregistrés
	import { app } from '$lib/app-state.svelte';
	import Button from './Button.svelte';
	import Dialog from './Dialog.svelte';
	import Field from './Field.svelte';
	import { t } from '$lib/i18n.svelte';

	let email = $state('');
	let password = $state('');
	// Drapeau plutôt que texte : le message suit la langue d'interface
	let missing = $state(false);
	const error = $derived(
		missing ? t("Saisissez l'adresse e-mail et le mot de passe Nexus.", 'Enter your Nexus email address and password.') : null
	);

	let open = $derived(app.credentialsTarget !== null);

	async function submit(event: SubmitEvent) {
		event.preventDefault();
		if (!email.trim() || !password) {
			missing = true;
			return;
		}
		const target = app.credentialsTarget ?? 'data';
		app.credentialsTarget = null;
		const creds = { email: email.trim(), password };
		password = '';
		missing = false;
		await app.refresh(target, creds);
	}
</script>

<Dialog
	{open}
	title={t('Identifiants Nexus requis', 'Nexus credentials required')}
	description={t(
		"L'actualisation télécharge les exports depuis Nexus. Les identifiants sont chiffrés sur le serveur et partagés par toute l'équipe.",
		'Refreshing downloads the exports from Nexus. Credentials are encrypted on the server and shared by the whole team.'
	)}
	size="sm"
	onclose={() => (app.credentialsTarget = null)}
>
	<form id="creds-form" class="form" onsubmit={submit} novalidate>
		<Field label={t('Adresse e-mail Nexus', 'Nexus email address')} id="creds-email" error={error && !email.trim() ? error : null}>
			<input id="creds-email" type="email" autocomplete="username" bind:value={email} required />
		</Field>
		<Field label={t('Mot de passe', 'Password')} id="creds-password" error={error && !password ? error : null}>
			<input id="creds-password" type="password" autocomplete="current-password" bind:value={password} required />
		</Field>
	</form>
	{#snippet actions()}
		<Button onclick={() => (app.credentialsTarget = null)}>{t('Annuler', 'Cancel')}</Button>
		<Button variant="primary" type="submit" form="creds-form">{t('Enregistrer et actualiser', 'Save and refresh')}</Button>
	{/snippet}
</Dialog>

<style>
	.form {
		display: flex;
		flex-direction: column;
		gap: var(--space-4);
	}
</style>

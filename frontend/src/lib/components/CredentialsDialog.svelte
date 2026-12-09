<script lang="ts">
	// Identifiants Nexus demandés quand l'actualisation n'en trouve pas d'enregistrés
	import { app } from '$lib/app-state.svelte';
	import Button from './Button.svelte';
	import Dialog from './Dialog.svelte';
	import Field from './Field.svelte';

	let email = $state('');
	let password = $state('');
	let error = $state<string | null>(null);

	let open = $derived(app.credentialsTarget !== null);

	async function submit(event: SubmitEvent) {
		event.preventDefault();
		if (!email.trim() || !password) {
			error = "Saisissez l'adresse e-mail et le mot de passe Nexus.";
			return;
		}
		const target = app.credentialsTarget ?? 'data';
		app.credentialsTarget = null;
		const creds = { email: email.trim(), password };
		password = '';
		error = null;
		await app.refresh(target, creds);
	}
</script>

<Dialog
	{open}
	title="Identifiants Nexus requis"
	description="L'actualisation télécharge les exports depuis Nexus. Les identifiants sont chiffrés sur le serveur et partagés par toute l'équipe."
	size="sm"
	onclose={() => (app.credentialsTarget = null)}
>
	<form id="creds-form" class="form" onsubmit={submit} novalidate>
		<Field label="Adresse e-mail Nexus" id="creds-email" error={error && !email.trim() ? error : null}>
			<input id="creds-email" type="email" autocomplete="username" bind:value={email} required />
		</Field>
		<Field label="Mot de passe" id="creds-password" error={error && !password ? error : null}>
			<input id="creds-password" type="password" autocomplete="current-password" bind:value={password} required />
		</Field>
	</form>
	{#snippet actions()}
		<Button onclick={() => (app.credentialsTarget = null)}>Annuler</Button>
		<Button variant="primary" type="submit" form="creds-form">Enregistrer et actualiser</Button>
	{/snippet}
</Dialog>

<style>
	.form {
		display: flex;
		flex-direction: column;
		gap: var(--space-4);
	}
</style>

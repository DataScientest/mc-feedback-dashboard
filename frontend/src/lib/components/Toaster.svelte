<script lang="ts">
	import { toasts } from '$lib/toasts.svelte';
	import Icon from './Icon.svelte';
	import { t } from '$lib/i18n.svelte';
</script>

<!-- Deux régions : les erreurs interrompent (assertive), le reste attend (polite) -->
<div class="toaster">
	<div aria-live="polite" class="stack">
		{#each toasts.items.filter((x) => x.kind !== 'error') as toast (toast.id)}
			<div class="toast {toast.kind}">
				<Icon name={toast.kind === 'success' ? 'check' : 'info'} />
				<p>{toast.message}</p>
				<button type="button" onclick={() => toasts.dismiss(toast.id)} aria-label={t('Fermer la notification', 'Dismiss notification')}>
					<Icon name="close" size={14} />
				</button>
			</div>
		{/each}
	</div>
	<div aria-live="assertive" class="stack">
		{#each toasts.items.filter((x) => x.kind === 'error') as toast (toast.id)}
			<div class="toast error" role="alert">
				<Icon name="alert" />
				<p>{toast.message}</p>
				<button type="button" onclick={() => toasts.dismiss(toast.id)} aria-label={t('Fermer la notification', 'Dismiss notification')}>
					<Icon name="close" size={14} />
				</button>
			</div>
		{/each}
	</div>
</div>

<style>
	.toaster {
		position: fixed;
		right: var(--space-4);
		bottom: var(--space-4);
		z-index: 50;
		display: flex;
		flex-direction: column;
		gap: var(--space-2);
		width: min(380px, calc(100vw - 2rem));
		pointer-events: none;
	}

	.stack {
		display: flex;
		flex-direction: column;
		gap: var(--space-2);
	}

	.toast {
		pointer-events: auto;
		display: grid;
		grid-template-columns: auto minmax(0, 1fr) auto;
		gap: var(--space-3);
		align-items: start;
		padding: var(--space-3) var(--space-3) var(--space-3) var(--space-4);
		border-radius: var(--radius-md);
		background: var(--ink);
		color: #fff;
		box-shadow: var(--shadow-overlay);
		font-size: var(--text-meta);
		line-height: 1.45;
		animation: enter var(--dur) var(--ease-out);
	}

	.toast :global(.icon) {
		margin-top: 2px;
	}

	.toast.error {
		background: var(--danger-ink);
	}

	button {
		display: grid;
		place-items: center;
		width: 24px;
		height: 24px;
		border: 0;
		border-radius: var(--radius-sm);
		background: none;
		color: rgb(255 255 255 / 0.8);
	}

	button:hover {
		background: rgb(255 255 255 / 0.12);
		color: #fff;
	}

	button:focus-visible {
		outline-color: #fff;
	}

	@keyframes enter {
		from {
			opacity: 0;
			transform: translateY(6px);
		}
	}
</style>

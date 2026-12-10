<script lang="ts">
	/**
	 * Fenêtre modale sur <dialog> natif : showModal() rend le reste de la page
	 * inerte (focus piégé), Échap ferme, le focus revient au déclencheur.
	 */
	import type { Snippet } from 'svelte';
	import Icon from './Icon.svelte';
	import { t } from '$lib/i18n.svelte';

	interface Props {
		open: boolean;
		title: string;
		description?: string;
		size?: 'sm' | 'md' | 'lg';
		/** false pendant une action en cours : Échap et « Fermer » sont ignorés */
		dismissible?: boolean;
		onclose?: () => void;
		children: Snippet;
		actions?: Snippet;
	}

	let { open = $bindable(), title, description, size = 'md', dismissible = true, onclose, children, actions }: Props =
		$props();

	let dialog: HTMLDialogElement;
	const titleId = `dlg-${Math.random().toString(36).slice(2, 9)}`;

	$effect(() => {
		if (open && !dialog.open) dialog.showModal();
		else if (!open && dialog.open) dialog.close();
	});

	function close() {
		if (!dismissible) return;
		open = false;
		onclose?.();
	}

	function onCancel(event: Event) {
		event.preventDefault();
		close();
	}
</script>

<dialog
	bind:this={dialog}
	class={size}
	aria-labelledby={titleId}
	aria-describedby={description ? `${titleId}-d` : undefined}
	oncancel={onCancel}
	onclose={() => {
		if (open) {
			open = false;
			onclose?.();
		}
	}}
>
	<header>
		<div>
			<h2 id={titleId}>{title}</h2>
			{#if description}<p id="{titleId}-d">{description}</p>{/if}
		</div>
		<button class="close" type="button" onclick={close} disabled={!dismissible} aria-label={t('Fermer', 'Close')}>
			<Icon name="close" />
		</button>
	</header>
	<div class="body">{@render children()}</div>
	{#if actions}<footer>{@render actions()}</footer>{/if}
</dialog>

<style>
	dialog {
		width: min(100% - 2rem, 520px);
		max-height: min(100dvh - 2rem, 760px);
		padding: 0;
		border: 0;
		border-radius: var(--radius-lg);
		background: var(--surface);
		color: var(--ink);
		box-shadow: var(--shadow-overlay);
		overflow: auto;
		overscroll-behavior: contain;
	}

	dialog.sm {
		width: min(100% - 2rem, 420px);
	}

	dialog.lg {
		width: min(100% - 2rem, 720px);
	}

	dialog[open] {
		animation: rise var(--dur) var(--ease-out);
	}

	dialog::backdrop {
		background: rgb(26 26 51 / 0.42);
		animation: fade var(--dur) var(--ease-out);
	}

	header {
		display: flex;
		align-items: flex-start;
		justify-content: space-between;
		gap: var(--space-4);
		padding: var(--space-5) var(--space-6) 0;
	}

	h2 {
		font-size: var(--text-section);
		font-weight: 600;
		letter-spacing: -0.01em;
		line-height: 1.3;
	}

	header p {
		margin-top: var(--space-1);
		color: var(--muted);
		font-size: var(--text-meta);
	}

	.close {
		display: grid;
		place-items: center;
		width: 32px;
		height: 32px;
		margin: -4px -8px 0 0;
		border: 0;
		border-radius: var(--radius-md);
		background: none;
		color: var(--muted);
	}

	.close:hover:not(:disabled) {
		background: var(--surface-sunken);
		color: var(--ink);
	}

	.body {
		padding: var(--space-4) var(--space-6) var(--space-5);
	}

	footer {
		display: flex;
		flex-wrap: wrap;
		justify-content: flex-end;
		gap: var(--space-2);
		padding: var(--space-4) var(--space-6);
		border-top: 1px solid var(--line);
		background: var(--ground);
	}

	@keyframes rise {
		from {
			opacity: 0;
			transform: translateY(8px) scale(0.985);
		}
	}

	@keyframes fade {
		from {
			opacity: 0;
		}
	}
</style>

<script lang="ts">
	import type { Snippet } from 'svelte';
	import type { HTMLButtonAttributes } from 'svelte/elements';
	import Icon, { type IconName } from './Icon.svelte';

	interface Props extends HTMLButtonAttributes {
		variant?: 'primary' | 'secondary' | 'ghost' | 'danger';
		size?: 'md' | 'sm';
		icon?: IconName;
		loading?: boolean;
		href?: string;
		children: Snippet;
	}

	let {
		variant = 'secondary',
		size = 'md',
		icon,
		loading = false,
		href,
		disabled,
		type = 'button',
		children,
		...rest
	}: Props = $props();
</script>

{#if href}
	<a class="btn {variant} {size}" {href}>
		{#if icon}<Icon name={icon} />{/if}
		{@render children()}
	</a>
{:else}
	<button class="btn {variant} {size}" {type} disabled={disabled || loading} aria-busy={loading || undefined} {...rest}>
		{#if loading}
			<span class="spinner" aria-hidden="true"></span>
		{:else if icon}
			<Icon name={icon} />
		{/if}
		{@render children()}
	</button>
{/if}

<style>
	.btn {
		display: inline-flex;
		align-items: center;
		justify-content: center;
		gap: var(--space-2);
		min-height: 36px;
		padding: 0 var(--space-3);
		border-radius: var(--radius-md);
		border: 1px solid var(--line-strong);
		background: var(--surface);
		color: var(--ink);
		font: 600 var(--text-meta) / 1 var(--font-body);
		text-decoration: none;
		white-space: nowrap;
		transition:
			background-color var(--dur-fast) var(--ease-out),
			border-color var(--dur-fast) var(--ease-out),
			transform var(--dur-fast) var(--ease-out);
	}

	.btn.sm {
		min-height: 30px;
		padding: 0 var(--space-2);
		font-size: var(--text-caption);
	}

	.btn:hover:not(:disabled) {
		border-color: var(--ink);
	}

	.btn:active:not(:disabled) {
		transform: scale(0.98);
	}

	.btn.primary {
		background: var(--ink);
		border-color: var(--ink);
		color: #fff;
	}

	.btn.primary:hover:not(:disabled) {
		background: #2a2a52;
	}

	.btn.ghost {
		border-color: transparent;
		background: transparent;
	}

	.btn.ghost:hover:not(:disabled) {
		background: var(--surface-sunken);
		border-color: transparent;
	}

	.btn.danger {
		background: var(--danger);
		border-color: var(--danger);
		color: #fff;
	}

	.btn:disabled {
		opacity: 0.55;
	}

	.spinner {
		width: 14px;
		height: 14px;
		border-radius: 50%;
		border: 2px solid currentColor;
		border-right-color: transparent;
		animation: spin 0.8s linear infinite;
	}

	@keyframes spin {
		to {
			transform: rotate(360deg);
		}
	}
</style>

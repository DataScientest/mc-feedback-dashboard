<script lang="ts">
	// Interrupteur binaire : un vrai <button role="switch">, libellé cliquable
	let {
		checked = $bindable(false),
		label,
		onchange
	}: { checked: boolean; label: string; onchange?: (v: boolean) => void } = $props();
</script>

<button
	type="button"
	role="switch"
	class="switch"
	aria-checked={checked}
	onclick={() => {
		checked = !checked;
		onchange?.(checked);
	}}
>
	<i aria-hidden="true"></i>{label}
</button>

<style>
	.switch {
		display: inline-flex;
		align-items: center;
		gap: var(--space-2);
		min-height: 32px;
		padding: 0;
		border: 0;
		background: none;
		color: var(--ink);
		font: 500 var(--text-meta) var(--font-body);
		text-align: left;
	}

	i {
		position: relative;
		flex: none;
		width: 32px;
		height: 18px;
		border-radius: var(--radius-pill);
		background: var(--line-strong);
		transition: background-color var(--dur-fast) var(--ease-out);
	}

	i::after {
		content: '';
		position: absolute;
		top: 2px;
		left: 2px;
		width: 14px;
		height: 14px;
		border-radius: 50%;
		background: #fff;
		box-shadow: 0 1px 2px rgb(26 26 51 / 0.25);
		transition: transform var(--dur-fast) var(--ease-out);
	}

	[aria-checked='true'] i {
		background: var(--ink);
	}

	[aria-checked='true'] i::after {
		transform: translateX(14px);
	}
</style>

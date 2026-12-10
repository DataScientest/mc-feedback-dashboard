<script lang="ts" generics="T extends string | number">
	// Choix unique parmi quelques options courtes (période, tri…)
	let {
		options,
		value = $bindable(),
		label,
		onchange
	}: {
		options: { value: T; label: string; title?: string }[];
		value: T;
		label: string;
		onchange?: (v: T) => void;
	} = $props();
</script>

<div class="seg" role="group" aria-label={label}>
	{#each options as o (o.value)}
		<button
			type="button"
			aria-pressed={value === o.value}
			title={o.title}
			onclick={() => {
				value = o.value;
				onchange?.(o.value);
			}}>{o.label}</button
		>
	{/each}
</div>

<style>
	.seg {
		display: inline-flex;
		flex-wrap: wrap;
		padding: 2px;
		border: 1px solid var(--line-strong);
		border-radius: var(--radius-pill);
		background: var(--surface);
	}

	button {
		min-height: 30px;
		padding: 0 var(--space-3);
		border: 0;
		border-radius: var(--radius-pill);
		background: none;
		color: var(--muted);
		font: 500 var(--text-meta) / 1 var(--font-body);
		font-variant-numeric: tabular-nums;
		transition:
			background-color var(--dur-fast) var(--ease-out),
			color var(--dur-fast) var(--ease-out);
	}

	button:hover {
		color: var(--ink);
	}

	button[aria-pressed='true'] {
		background: var(--ink);
		color: #fff;
	}
</style>

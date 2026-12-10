<script lang="ts">
	// Cases à cocher en pastilles (choix multiple dans une petite liste)
	let {
		options,
		value = $bindable(),
		legend,
		onchange
	}: { options: string[]; value: string[]; legend: string; onchange?: (v: string[]) => void } = $props();

	function toggle(o: string, on: boolean) {
		value = on ? [...value, o] : value.filter((v) => v !== o);
		onchange?.(value);
	}
</script>

<fieldset>
	<legend>{legend}</legend>
	<div class="chips">
		{#each options as o (o)}
			<label class:on={value.includes(o)}>
				<input type="checkbox" checked={value.includes(o)} onchange={(e) => toggle(o, e.currentTarget.checked)} />
				{o}
			</label>
		{/each}
	</div>
</fieldset>

<style>
	fieldset {
		min-width: 0;
		margin: 0;
		padding: 0;
		border: 0;
	}

	legend {
		margin-bottom: 6px;
		padding: 0;
		color: var(--ink-2);
		font-size: var(--text-caption);
		font-weight: 500;
	}

	.chips {
		display: flex;
		flex-wrap: wrap;
		gap: 6px;
	}

	label {
		position: relative;
		display: inline-flex;
		align-items: center;
		min-height: 32px;
		padding: 0 var(--space-3);
		border: 1px solid var(--line-strong);
		border-radius: var(--radius-pill);
		background: var(--surface);
		color: var(--muted);
		font: 500 var(--text-meta) / 1 var(--font-body);
		cursor: pointer;
		transition:
			border-color var(--dur-fast) var(--ease-out),
			background-color var(--dur-fast) var(--ease-out);
	}

	label:hover {
		border-color: var(--muted);
		color: var(--ink);
	}

	label.on {
		border-color: var(--ink);
		background: var(--lav-2);
		color: var(--ink);
	}

	input {
		position: absolute;
		opacity: 0;
		pointer-events: none;
	}

	label:has(input:focus-visible) {
		outline: 2px solid var(--focus);
		outline-offset: 2px;
	}
</style>

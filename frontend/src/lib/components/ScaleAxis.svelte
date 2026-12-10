<script lang="ts">
	// Graduation de l'échelle fixe, alignée sur la colonne des ScoreBar
	import { scalePercent } from '$lib/grades';
</script>

<div class="axis" aria-hidden="true">
	{#each [1, 2, 3, 4, 5] as v (v)}
		<span style:left="{scalePercent(v)}%">{v}</span>
	{/each}
</div>

<style>
	.axis {
		position: relative;
		height: 14px;
		font-size: var(--text-caption);
		color: var(--muted);
		font-variant-numeric: tabular-nums;
	}

	span {
		position: absolute;
		transform: translateX(-50%);
	}

	span:first-child {
		transform: none;
	}

	span:last-child {
		transform: translateX(-100%);
	}
</style>

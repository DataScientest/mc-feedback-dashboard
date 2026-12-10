<script lang="ts" module>
	// Pictogrammes au trait 1,5 px sur une grille de 16 : un seul style partout
	const PATHS = {
		menu: 'M2.5 4.5h11M2.5 8h11M2.5 11.5h11',
		close: 'M4 4l8 8M12 4l-8 8',
		refresh: 'M13 8a5 5 0 1 1-1.5-3.6M13 2.5V5h-2.5',
		external: 'M6.5 3.5H3.5v9h9v-3M9 3.5h3.5V7M12.5 3.5 7.5 8.5',
		'arrow-up': 'M8 13V3M4 7l4-4 4 4',
		'arrow-down': 'M8 3v10M4 9l4 4 4-4',
		'chevron-down': 'M4 6l4 4 4-4',
		'chevron-right': 'M6 4l4 4-4 4',
		check: 'M3.5 8.5 6.5 11.5 12.5 4.5',
		alert: 'M8 5.5v3.5M8 11.2v.1M7.1 2.6 1.9 12a1 1 0 0 0 .9 1.5h10.4a1 1 0 0 0 .9-1.5L8.9 2.6a1 1 0 0 0-1.8 0z',
		info: 'M8 7.5v4M8 5v.1M8 14.5a6.5 6.5 0 1 0 0-13 6.5 6.5 0 0 0 0 13z',
		upload: 'M8 10.5V2.5M5 5.5l3-3 3 3M2.5 10v2.5a1 1 0 0 0 1 1h9a1 1 0 0 0 1-1V10',
		send: 'M14 2 7 9M14 2l-4.5 12-2.5-5-5-2.5L14 2z',
		search: 'M7 12a5 5 0 1 0 0-10 5 5 0 0 0 0 10zM14 14l-3.5-3.5',
		file: 'M9 1.5H4a1 1 0 0 0-1 1v11a1 1 0 0 0 1 1h8a1 1 0 0 0 1-1v-8L9 1.5zM9 1.5v4h4',
		table: 'M2 3.5h12v9H2zM2 6.5h12M2 9.5h12M6.5 3.5v9',
		logout: 'M6 2.5H3.5a1 1 0 0 0-1 1v9a1 1 0 0 0 1 1H6M10.5 11 13.5 8l-3-3M13.5 8H6'
	} as const;
	export type IconName = keyof typeof PATHS;
</script>

<script lang="ts">
	let { name, size = 16, label }: { name: IconName; size?: number; label?: string } = $props();
</script>

<svg
	class="icon"
	width={size}
	height={size}
	viewBox="0 0 16 16"
	fill="none"
	stroke="currentColor"
	stroke-width="1.5"
	stroke-linecap="round"
	stroke-linejoin="round"
	aria-hidden={label ? undefined : 'true'}
	role={label ? 'img' : undefined}
	aria-label={label}
>
	<path d={PATHS[name]} />
</svg>

<style>
	.icon {
		flex: none;
		display: inline-block;
		vertical-align: -0.15em;
	}
</style>

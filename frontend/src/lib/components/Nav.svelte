<script lang="ts" module>
	export const NAV_MAIN = [
		{ label: 'Tableau de bord', path: '/' },
		{ label: 'Commentaires', path: '/commentaires' },
		{ label: 'Classement', path: '/classement' },
		{ label: 'Animateurs', path: '/animateurs' },
		{ label: 'Masterclasses', path: '/masterclasses' },
		{ label: 'TechAway', path: '/techaway' }
	];
	export const NAV_TOOLS = [
		{ label: 'Récaps Slack', path: '/slack' },
		{ label: 'Importer des fichiers', path: '/importer' }
	];
</script>

<script lang="ts">
	import { base } from '$app/paths';
	import { page } from '$app/state';

	let { onnavigate }: { onnavigate?: () => void } = $props();

	function isCurrent(path: string) {
		const here = page.url.pathname.slice(base.length) || '/';
		if (path === '/') return here === '/';
		return here === path || here.startsWith(`${path}/`);
	}
</script>

<ul class="nav">
	{#each NAV_MAIN as item (item.path)}
		<li>
			<a href="{base}{item.path === '/' ? '/' : item.path}" aria-current={isCurrent(item.path) ? 'page' : undefined} onclick={onnavigate}
				>{item.label}</a
			>
		</li>
	{/each}
	<li class="sep" aria-hidden="true"></li>
	<!-- Module Jinja séparé : rechargement complet de la page -->
	<li><a class="dim" href="/reeval/" data-sveltekit-reload>Réévaluation des temps</a></li>
	{#each NAV_TOOLS as item (item.path)}
		<li>
			<a class="dim" href="{base}{item.path}" aria-current={isCurrent(item.path) ? 'page' : undefined} onclick={onnavigate}
				>{item.label}</a
			>
		</li>
	{/each}
</ul>

<style>
	.nav {
		display: flex;
		flex-direction: column;
		gap: 2px;
		margin: 0;
		padding: 0;
		list-style: none;
	}

	a {
		display: block;
		padding: 7px var(--space-3);
		border-radius: var(--radius-md);
		color: var(--rail-ink);
		font-size: var(--text-body);
		text-decoration: none;
		transition: background-color var(--dur-fast) var(--ease-out);
	}

	a:hover {
		background: var(--rail-hover);
	}

	a[aria-current='page'] {
		background: var(--rail-current);
		font-weight: 600;
	}

	a:focus-visible {
		outline-color: var(--rail-ink);
	}

	.dim {
		color: var(--rail-muted);
	}

	.dim[aria-current='page'] {
		color: var(--rail-ink);
	}

	.sep {
		height: 1px;
		margin: var(--space-3) var(--space-3);
		background: var(--rail-line);
	}
</style>

<script lang="ts">
	/**
	 * Cadre de l'application : rail de navigation (bureau), barre et menu
	 * repliable (mobile, <= 900 px), lien d'évitement vers le contenu.
	 */
	import type { Snippet } from 'svelte';
	import { base } from '$app/paths';
	import { afterNavigate } from '$app/navigation';
	import { app } from '$lib/app-state.svelte';
	import { dayTime } from '$lib/format';
	import Icon from './Icon.svelte';
	import Nav from './Nav.svelte';
	import LocaleSwitch from './LocaleSwitch.svelte';
	import { t } from '$lib/i18n.svelte';

	let { children }: { children: Snippet } = $props();

	let menu: HTMLDialogElement;
	let menuOpen = $state(false);

	function openMenu() {
		menu.showModal();
		menuOpen = true;
	}

	function closeMenu() {
		menu.close();
	}

	afterNavigate(({ from, to }) => {
		if (menu?.open) menu.close();
		// Le focus revient en haut du contenu après un changement de page,
		// jamais après un filtre (même page, URL réécrite) : il reste sur le contrôle
		if (from?.url.pathname === to?.url.pathname) return;
		document.getElementById('contenu')?.focus({ preventScroll: true });
	});
</script>

<a class="skip" href="#contenu">{t('Aller au contenu', 'Skip to content')}</a>

<div class="app">
	<nav class="rail" aria-label={t('Navigation principale', 'Main navigation')}>
		<a class="brand" href="{base}/">
			<b>liora</b>
			<span>{t('Qualité des masterclasses', 'Masterclass quality')}</span>
		</a>
		<Nav />
		<div class="foot">
			<p>
				{#if app.session?.has_data && app.session.last_update}
					{t('Données du', 'Data from')} <b class="date">{dayTime(app.session.last_update)}</b>
				{:else}
					{t('Aucune donnée importée', 'No data imported')}
				{/if}
			</p>
			<LocaleSwitch />
		</div>
	</nav>

	<div class="topbar">
		<a class="brand-m" href="{base}/">liora</a>
		<button type="button" aria-haspopup="dialog" aria-expanded={menuOpen} aria-controls="menu-mobile" onclick={openMenu}>
			<Icon name="menu" />{t('Menu', 'Menu')}
		</button>
	</div>

	<main id="contenu" tabindex="-1">
		{@render children()}
	</main>
</div>

<dialog id="menu-mobile" class="sheet" aria-label={t('Navigation', 'Navigation')} bind:this={menu} onclose={() => (menuOpen = false)}>
	<div class="sheet-head">
		<span class="brand-m">liora</span>
		<button type="button" onclick={closeMenu}><Icon name="close" />{t('Fermer', 'Close')}</button>
	</div>
	<nav aria-label={t('Navigation principale', 'Main navigation')}>
		<Nav onnavigate={closeMenu} />
	</nav>
	<div class="sheet-locale"><LocaleSwitch /></div>
</dialog>

<style>
	.skip {
		position: absolute;
		left: var(--space-3);
		top: -48px;
		z-index: 100;
		padding: var(--space-2) var(--space-3);
		border-radius: var(--radius-md);
		background: var(--ink);
		color: #fff;
		font-weight: 600;
		transition: top var(--dur-fast) var(--ease-out);
	}

	.skip:focus {
		top: var(--space-3);
	}

	.app {
		display: grid;
		grid-template-columns: var(--rail-width) minmax(0, 1fr);
		min-height: 100dvh;
	}

	.rail {
		position: sticky;
		top: 0;
		display: flex;
		flex-direction: column;
		gap: var(--space-6);
		height: 100dvh;
		padding: var(--space-6) var(--space-3);
		overflow-y: auto;
		background: var(--rail);
		color: var(--rail-ink);
		scrollbar-color: var(--rail-line) transparent;
	}

	.brand {
		display: block;
		padding: 0 var(--space-3);
		color: var(--rail-ink);
		text-decoration: none;
	}

	.brand b {
		display: block;
		font: 700 1.5rem / 1 var(--font-head);
		letter-spacing: -0.03em;
	}

	.brand span {
		display: block;
		margin-top: 6px;
		color: var(--rail-muted);
		font-size: var(--text-caption);
	}

	.brand:focus-visible,
	.topbar :focus-visible,
	.sheet :focus-visible {
		outline-color: var(--rail-ink);
	}

	.foot {
		display: flex;
		flex-direction: column;
		align-items: flex-start;
		gap: var(--space-3);
		margin-top: auto;
		padding: 0 var(--space-3);
		color: var(--rail-muted);
		font-size: var(--text-caption);
		line-height: 1.5;
	}

	/* Date à la ligne, l'espace reste dans le texte lu */
	.foot .date {
		display: block;
	}

	.foot b {
		color: var(--rail-ink);
		font-weight: 600;
	}

	main {
		width: 100%;
		max-width: var(--content-max);
		padding: var(--space-8) var(--space-10) var(--space-16);
		outline: none;
	}

	.topbar {
		display: none;
	}

	.brand-m {
		color: var(--rail-ink);
		font: 700 1.25rem / 1 var(--font-head);
		letter-spacing: -0.03em;
		text-decoration: none;
	}

	.topbar button,
	.sheet-head button {
		display: inline-flex;
		align-items: center;
		gap: var(--space-2);
		min-height: 36px;
		padding: 0 var(--space-3);
		border: 0;
		border-radius: var(--radius-md);
		background: var(--rail-current);
		color: var(--rail-ink);
		font: 600 var(--text-meta) / 1 var(--font-body);
	}

	.sheet {
		width: min(320px, 86vw);
		max-width: none;
		height: 100dvh;
		max-height: none;
		margin: 0;
		padding: var(--space-4) var(--space-3);
		border: 0;
		background: var(--rail);
		color: var(--rail-ink);
	}

	.sheet[open] {
		animation: slide var(--dur-slow) var(--ease-out);
	}

	.sheet::backdrop {
		background: rgb(26 26 51 / 0.42);
	}

	.sheet-locale {
		margin-top: var(--space-6);
		padding-left: var(--space-3);
	}

	.sheet-head {
		display: flex;
		align-items: center;
		justify-content: space-between;
		margin-bottom: var(--space-6);
		padding-left: var(--space-3);
	}

	@keyframes slide {
		from {
			transform: translateX(-24px);
			opacity: 0;
		}
	}

	@media (max-width: 1100px) {
		.app {
			--rail-width: 208px;
		}

		main {
			padding: var(--space-6) var(--space-6) var(--space-12);
		}
	}

	@media (max-width: 900px) {
		.app {
			display: block;
		}

		.rail {
			display: none;
		}

		.topbar {
			position: sticky;
			top: 0;
			z-index: 10;
			display: flex;
			align-items: center;
			justify-content: space-between;
			padding: var(--space-2) var(--space-4);
			background: var(--rail);
		}

		main {
			padding: var(--space-5) var(--space-4) var(--space-12);
		}
	}
</style>

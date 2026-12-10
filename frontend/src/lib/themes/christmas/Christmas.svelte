<script lang="ts">
	/**
	 * Thème de Noël (SEASONAL_THEME=christmas) : chargé par import dynamique,
	 * il ne pèse rien quand il est désactivé. Porté depuis l'ancien
	 * app/static/themes/christmas.js :
	 * - retour au clic : un ressort critiquement amorti, interruptible, sur la
	 *   propriété `scale` des boutons ;
	 * - neige sur un canevas derrière le contenu, plafonnée, en pause quand
	 *   l'onglet est caché, jamais lancée en mouvement réduit ; le choix de
	 *   l'utilisateur est gardé dans localStorage.
	 */
	import { onMount } from 'svelte';
	// Feuille en chaîne, injectée au montage : un import CSS classique serait
	// préchargé par SvelteKit dans toutes les pages, thème actif ou non.
	import css from './christmas.css?inline';
	import { i18n, t } from '$lib/i18n.svelte';

	const STORAGE_KEY = 'seasonal-theme:snow';
	const MAX_FLAKES = 60;
	const AREA_PER_FLAKE = 26000; // px² de fenêtre par flocon, avant plafond
	const PRESSABLE = '.btn:not(:disabled), .seg button, .xmas-snow-toggle';
	const PRESSED_SCALE = 0.97;
	const RESPONSE_PRESS = 0.12; // s : accusé quasi immédiat
	const RESPONSE_RELEASE = 0.35; // s : retour calme, sans rebond
	const STEP = 1 / 240; // pas d'intégration fixe, stable à toute fréquence

	// Le bouton est créé hors de Svelte : ses textes suivent la langue ici
	let syncLabels: (() => void) | undefined;
	$effect(() => {
		void i18n.locale;
		syncLabels?.();
	});

	onMount(() => {
		const root = document.documentElement;
		const sheet = document.createElement('style');
		sheet.dataset.theme = 'christmas';
		sheet.textContent = css;
		document.head.append(sheet);
		root.dataset.theme = 'christmas';
		const reducedMotion = matchMedia('(prefers-reduced-motion: reduce)');

		/* ---- Ressort ---------------------------------------------------- */

		type Spring = { x: number; v: number; target: number; omega: number };
		const states = new WeakMap<HTMLElement, Spring>();
		const active = new Set<HTMLElement>();
		let frame = 0;
		let lastTime = 0;

		function springTo(el: HTMLElement, target: number, response: number) {
			let s = states.get(el);
			if (!s) states.set(el, (s = { x: 1, v: 0, target: 1, omega: 0 }));
			// Toujours depuis la valeur et la vitesse courantes : jamais de saut
			s.target = target;
			s.omega = (2 * Math.PI) / response;
			active.add(el);
			if (!frame) {
				lastTime = 0;
				frame = requestAnimationFrame(tick);
			}
		}

		function tick(now: number) {
			const elapsed = lastTime ? Math.min((now - lastTime) / 1000, 0.05) : STEP;
			lastTime = now;
			for (const el of active) {
				const s = states.get(el)!;
				for (let t = 0; t < elapsed; t += STEP) {
					const accel = -s.omega * s.omega * (s.x - s.target) - 2 * s.omega * s.v;
					s.v += accel * STEP;
					s.x += s.v * STEP;
				}
				if (Math.abs(s.x - s.target) < 1e-4 && Math.abs(s.v) < 1e-3) {
					s.x = s.target;
					s.v = 0;
					active.delete(el);
				}
				el.style.scale = s.x === 1 ? '' : String(s.x);
			}
			frame = active.size ? requestAnimationFrame(tick) : 0;
		}

		let pressed: HTMLElement | null = null;
		function press(el: HTMLElement) {
			if (reducedMotion.matches) return;
			if (pressed && pressed !== el) release();
			pressed = el;
			springTo(el, PRESSED_SCALE, RESPONSE_PRESS);
		}
		function release() {
			if (!pressed) return;
			springTo(pressed, 1, RESPONSE_RELEASE);
			pressed = null;
		}
		const onPointerDown = (e: PointerEvent) => {
			if (e.button !== 0) return;
			const el = (e.target as Element | null)?.closest<HTMLElement>(PRESSABLE);
			if (el) press(el);
		};
		const onKeyDown = (e: KeyboardEvent) => {
			if (e.repeat || (e.key !== 'Enter' && e.key !== ' ')) return;
			const el = (e.target as Element | null)?.closest?.<HTMLElement>(PRESSABLE);
			if (el && el === document.activeElement) press(el);
		};

		/* ---- Neige ------------------------------------------------------ */

		type Flake = { x: number; y: number; r: number; speed: number; sway: number; phase: number; freq: number };
		let canvas: HTMLCanvasElement | null = null;
		let ctx: CanvasRenderingContext2D | null = null;
		let flakes: Flake[] = [];
		let snowFrame = 0;
		let snowLast = 0;
		let width = 0;
		let height = 0;
		let flakeColor = 'rgb(112 132 148 / 0.35)';

		const readPreference = () => {
			try {
				return localStorage.getItem(STORAGE_KEY) !== 'off';
			} catch {
				return true;
			}
		};
		const writePreference = (on: boolean) => {
			try {
				localStorage.setItem(STORAGE_KEY, on ? 'on' : 'off');
			} catch {
				/* stockage indisponible : le choix vaut pour cette page */
			}
		};

		const makeFlake = (anywhere: boolean): Flake => ({
			x: Math.random() * width,
			y: anywhere ? Math.random() * height : -6,
			r: 1 + Math.random() * 1.6,
			speed: 12 + Math.random() * 18,
			sway: 4 + Math.random() * 6,
			phase: Math.random() * Math.PI * 2,
			freq: 0.4 + Math.random() * 0.4
		});

		function resize() {
			if (!canvas || !ctx) return;
			const dpr = Math.min(devicePixelRatio || 1, 2);
			width = innerWidth;
			height = innerHeight;
			canvas.width = Math.round(width * dpr);
			canvas.height = Math.round(height * dpr);
			ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
			const target = Math.min(MAX_FLAKES, Math.round((width * height) / AREA_PER_FLAKE));
			while (flakes.length < target) flakes.push(makeFlake(true));
			flakes.length = target;
		}

		function drawSnow(now: number) {
			if (!ctx) return;
			const dt = snowLast ? Math.min((now - snowLast) / 1000, 0.05) : 0;
			snowLast = now;
			const t = now / 1000;
			ctx.clearRect(0, 0, width, height);
			ctx.fillStyle = flakeColor;
			// Deux plans : les petits flocons plus pâles donnent de la profondeur
			for (let layer = 0; layer < 2; layer++) {
				ctx.globalAlpha = layer === 0 ? 0.55 : 1;
				ctx.beginPath();
				for (let i = 0; i < flakes.length; i++) {
					let f = flakes[i]!;
					if (f.r >= 1.8 !== (layer === 1)) continue;
					f.y += f.speed * dt;
					if (f.y - f.r > height) flakes[i] = f = makeFlake(false);
					const x = f.x + Math.sin(t * f.freq + f.phase) * f.sway;
					ctx.moveTo(x + f.r, f.y);
					ctx.arc(x, f.y, f.r, 0, Math.PI * 2);
				}
				ctx.fill();
			}
			ctx.globalAlpha = 1;
			snowFrame = requestAnimationFrame(drawSnow);
		}

		function startSnow() {
			if (snowFrame || document.hidden) return;
			if (!canvas) {
				canvas = document.createElement('canvas');
				canvas.className = 'xmas-snow';
				canvas.setAttribute('aria-hidden', 'true');
				document.body.appendChild(canvas);
				ctx = canvas.getContext('2d');
				const token = getComputedStyle(root).getPropertyValue('--xmas-snowflake').trim();
				if (token) flakeColor = token;
				resize();
			}
			canvas.hidden = false;
			snowLast = 0;
			snowFrame = requestAnimationFrame(drawSnow);
		}

		function stopSnow(clear: boolean) {
			if (snowFrame) cancelAnimationFrame(snowFrame);
			snowFrame = 0;
			if (clear && canvas && ctx) {
				ctx.clearRect(0, 0, width, height);
				canvas.hidden = true;
			}
		}

		const snowWanted = () => !reducedMotion.matches && readPreference();

		/* ---- Bouton « Neige » dans le pied du menu ---------------------- */

		const SNOW_ICON =
			'<svg viewBox="0 0 16 16" width="14" height="14" aria-hidden="true" focusable="false">' +
			'<path d="M8 1.5v13M2.4 4.75l11.2 6.5M2.4 11.25l11.2-6.5M6.3 2.6 8 4.2l1.7-1.6M6.3 13.4 8 11.8l1.7 1.6" ' +
			'fill="none" stroke="currentColor" stroke-width="1.3" stroke-linecap="round" stroke-linejoin="round"/></svg>';

		function syncToggle(button: HTMLButtonElement) {
			const on = readPreference();
			button.hidden = reducedMotion.matches;
			button.setAttribute('aria-pressed', String(on));
			button.title = on ? t('Désactiver la neige', 'Turn snow off') : t('Activer la neige', 'Turn snow on');
			const label = button.querySelector('span');
			if (label) label.textContent = t('Neige', 'Snow');
		}

		function syncSnow() {
			if (snowWanted()) startSnow();
			else stopSnow(true);
			document.querySelectorAll<HTMLButtonElement>('.xmas-snow-toggle').forEach(syncToggle);
		}

		// Le menu apparaît après la connexion : on ajoute le bouton dès qu'il existe
		function ensureToggle() {
			const foot = document.querySelector('.rail .foot');
			if (!foot || foot.querySelector('.xmas-snow-toggle')) return;
			const button = document.createElement('button');
			button.type = 'button';
			button.className = 'xmas-snow-toggle';
			button.innerHTML = `${SNOW_ICON}<span></span>`;
			button.addEventListener('click', () => {
				writePreference(!readPreference());
				syncSnow();
			});
			foot.appendChild(button);
			syncToggle(button);
		}
		syncLabels = () => document.querySelectorAll<HTMLButtonElement>('.xmas-snow-toggle').forEach(syncToggle);
		const observer = new MutationObserver(ensureToggle);
		observer.observe(document.body, { childList: true, subtree: true });

		let resizeTimer: ReturnType<typeof setTimeout> | undefined;
		const onResize = () => {
			if (!canvas) return;
			clearTimeout(resizeTimer);
			resizeTimer = setTimeout(resize, 150);
		};
		const onVisibility = () => {
			if (document.hidden) stopSnow(false);
			else if (snowWanted()) startSnow();
		};
		const onStorage = (e: StorageEvent) => {
			if (e.key === STORAGE_KEY) syncSnow();
		};

		document.addEventListener('pointerdown', onPointerDown, { passive: true });
		for (const type of ['pointerup', 'pointercancel', 'dragstart', 'keyup'] as const)
			document.addEventListener(type, release, { passive: true });
		document.addEventListener('keydown', onKeyDown);
		addEventListener('blur', release);
		addEventListener('resize', onResize);
		addEventListener('storage', onStorage);
		document.addEventListener('visibilitychange', onVisibility);
		reducedMotion.addEventListener('change', syncSnow);

		ensureToggle();
		syncSnow();

		return () => {
			delete root.dataset.theme;
			sheet.remove();
			observer.disconnect();
			stopSnow(true);
			canvas?.remove();
			if (frame) cancelAnimationFrame(frame);
			document.querySelectorAll('.xmas-snow-toggle').forEach((b) => b.remove());
			document.removeEventListener('pointerdown', onPointerDown);
			for (const type of ['pointerup', 'pointercancel', 'dragstart', 'keyup'] as const)
				document.removeEventListener(type, release);
			document.removeEventListener('keydown', onKeyDown);
			removeEventListener('blur', release);
			removeEventListener('resize', onResize);
			removeEventListener('storage', onStorage);
			document.removeEventListener('visibilitychange', onVisibility);
			reducedMotion.removeEventListener('change', syncSnow);
		};
	});
</script>

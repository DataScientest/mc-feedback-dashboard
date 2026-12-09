import { sveltekit } from '@sveltejs/kit/vite';
import { defineConfig } from 'vite';

// En développement, Vite relaie l'API vers Flask (python run.py, port 5000)
const backend = process.env.BACKEND_URL ?? 'http://127.0.0.1:5000';

export default defineConfig({
	plugins: [sveltekit()],
	server: {
		port: 5173,
		strictPort: true,
		proxy: {
			'/api': { target: backend, changeOrigin: false },
			'/reeval': { target: backend, changeOrigin: false }
		}
	},
	build: { target: 'es2022', cssCodeSplit: true }
});

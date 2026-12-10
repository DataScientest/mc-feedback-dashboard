import type { HandleClientError } from '@sveltejs/kit';
import { t } from '$lib/i18n.svelte';

// Une URL inconnue est un cas prévu (page 404), pas une erreur à journaliser
export const handleError: HandleClientError = ({ error, status, message }) => {
	if (status !== 404) console.error(error);
	return { message: status === 404 ? t('Page introuvable', 'Page not found') : message };
};

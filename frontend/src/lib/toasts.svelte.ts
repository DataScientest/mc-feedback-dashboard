/** Notifications éphémères (remplacent alert()). Annoncées par une région aria-live. */
export type ToastKind = 'info' | 'success' | 'error';

export interface Toast {
	id: number;
	kind: ToastKind;
	message: string;
}

let nextId = 1;

class ToastStore {
	items = $state<Toast[]>([]);

	push(message: string, kind: ToastKind = 'info', timeout = kind === 'error' ? 8000 : 5000) {
		const id = nextId++;
		this.items.push({ id, kind, message });
		if (timeout > 0) setTimeout(() => this.dismiss(id), timeout);
		return id;
	}

	success(message: string) {
		return this.push(message, 'success');
	}

	error(message: string) {
		return this.push(message, 'error');
	}

	dismiss(id: number) {
		this.items = this.items.filter((t) => t.id !== id);
	}
}

export const toasts = new ToastStore();

/** Schémas des réponses de /api/v1 (cf. app/api.py). Dates ISO, null si absente. */

export interface SessionInfo {
	authenticated: boolean;
	lang?: Lang;
	last_update?: string | null;
	has_data?: boolean;
	has_techaway?: boolean;
	seasonal_theme?: string | null;
	slack_channel?: string | null;
}

export type Lang = 'ALL' | 'FR' | 'EN';

export interface WallRow {
	animator: string;
	average: number;
	sessions: number;
	reviews: number;
	streak_months: number;
}

export interface NegativeComment {
	meeting_id: string;
	date: string | null;
	animator: string;
	comment: string;
	user_fullname: string;
	user_id: string;
	content_grade: number;
}

export interface NegativeGroup {
	masterclass: string;
	negative_count: number;
	sessions_30d: number;
	comments: NegativeComment[];
}

export interface Dashboard {
	negative_feedback: NegativeGroup[];
	top_animators: WallRow[];
	low_animators: WallRow[];
	thresholds: { top: number; low: number; negative: number };
}

export interface PeriodRow {
	start: string;
	complete: boolean;
	average: number | null;
	grades: number;
	sessions: number;
	low_grades: number;
}

export interface WeeklyTrend {
	grade: string;
	weeks: PeriodRow[];
}

export interface MonthlyTrend {
	grade: string;
	months: PeriodRow[];
}

export interface Distribution {
	grade: string;
	days: number;
	total: number;
	counts: { grade: number; count: number }[];
}

export interface RecentPoint {
	date: string | null;
	average: number | null;
}

export interface AnimateurListItem {
	email: string;
	active: boolean;
	average_30d: number | null;
	recent_sessions: RecentPoint[];
}

export interface AnimateurList {
	query: string;
	active_window_days: number;
	roles: { role: string; animateurs: AnimateurListItem[] }[];
}

export interface McSummary {
	name: string;
	average: number | null;
	sessions: number | null;
}

export interface SessionRow {
	meeting_id: string;
	date: string | null;
	masterclass: string;
	average: number | null;
	grades: number | null;
	/** Notes individuelles de la session */
	notes: (number | null)[];
}

export interface Review {
	meeting_id: string;
	date: string | null;
	masterclass: string;
	animator: string;
	user_id: string;
	user_fullname: string;
	comment: string;
	content_grade: number | null;
	animator_grade: number | null;
}

export interface RankStats {
	average: number | null;
	average_30d: number | null;
	sessions: number | null;
	sessions_30d: number | null;
	rank: number | null;
	ranked: number;
	rank_min_sessions: number;
	rank_30d: number | null;
	ranked_30d: number;
}

export interface AnimateurDetail {
	email: string;
	role: string | null;
	active: boolean;
	last_session: string | null;
	stats: RankStats;
	best_masterclass: McSummary | null;
	worst_masterclass: McSummary | null;
	masterclasses: McSummary[];
	recent_sessions: SessionRow[];
	window: { days: number; negative_only: boolean };
	sessions: SessionRow[];
	comments: Review[];
}

export interface McListItem {
	name: string;
	average: number | null;
	sessions: number;
}

export interface MasterclassList {
	grade: string;
	poles: { pole: string; average: number | null; masterclasses: McListItem[] }[];
	others: McListItem[];
}

export interface AnimatorRow {
	animator: string;
	average: number | null;
	sessions: number | null;
}

export interface MasterclassDetail {
	name: string;
	poles: string[];
	stats: RankStats;
	animators: AnimatorRow[];
	animators_30d: AnimatorRow[];
	window: { days: number; negative_only: boolean };
	comments: Review[];
}

export type BoardKey = 'anim' | 'anim30' | 'mc' | 'mc30';

export interface BoardOption {
	key: BoardKey;
	label: string;
	type: 'animateur' | 'masterclass';
	window: 'all' | '30d';
}

export interface BoardTable extends BoardOption {
	min_sessions: number | null;
	rows: { rank: number; label: string; average: number | null }[];
}

export interface Leaderboard {
	options: BoardOption[];
	left: BoardTable;
	right: BoardTable;
	roles: string[];
	selected_roles: string[];
	active_only: boolean;
	active_window_days: number;
	min_sessions: number;
}

export interface TechAwayCell {
	tp: number;
	masterclass: string;
	average: number | null;
	grades: number;
}

export interface TechAway {
	available: boolean;
	grade?: string;
	verticals: {
		name: string;
		average: number | null;
		levels: { code: string; average: number | null; tps: TechAwayCell[] }[];
	}[];
}

export interface CommentsResult {
	filters: { grades: number[]; min_words: number; days: number };
	comments: Review[];
}

export interface RefreshState {
	status: 'idle' | 'running' | 'success' | 'error' | 'credentials_required';
	message?: string;
}

export type SlackAction = 'wof' | 'wos' | 'bad';

export interface SlackPreview {
	action: SlackAction;
	label: string;
	channel: string | null;
	items: Record<string, string | number | null>[];
}

export interface UploadResult {
	saved: { field: string; file: string }[];
	rejected: { field: string; file: string; reason: string }[];
}

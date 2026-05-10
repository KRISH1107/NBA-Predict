export const API_URL = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

export type Health = { status: string; service: string; env: string };

export type Team = {
  id: string;
  abbr: string;
  name: string;
  conference: string;
};

export type GamePrediction = {
  home_win_prob: number;
  away_win_prob: number;
  projected_spread: number;
  projected_total: number;
  model_version: string;
};

export type Game = {
  id: string;
  home_team_id: string;
  away_team_id: string;
  tipoff_at: string;
  status: string;
  prediction: GamePrediction;
};

async function json<T>(path: string): Promise<T> {
  const res = await fetch(`${API_URL}${path}`, { cache: "no-store" });
  if (!res.ok) throw new Error(`${path} failed: ${res.status}`);
  return res.json() as Promise<T>;
}

export const fetchHealth = () => json<Health>("/health");
export const fetchTeams = () => json<Team[]>("/api/v1/teams");
export const fetchUpcomingGames = () => json<Game[]>("/api/v1/games/upcoming");

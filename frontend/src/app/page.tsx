"use client";

import { useEffect, useState } from "react";
import {
  API_URL,
  fetchHealth,
  fetchTeams,
  fetchUpcomingGames,
  type Game,
  type Team,
} from "@/lib/api";

type HealthState =
  | { status: "loading" }
  | { status: "ok"; service: string; env: string }
  | { status: "error"; message: string };

export default function HomePage() {
  const [health, setHealth] = useState<HealthState>({ status: "loading" });
  const [teams, setTeams] = useState<Team[]>([]);
  const [games, setGames] = useState<Game[]>([]);

  useEffect(() => {
    fetchHealth()
      .then((d) => setHealth({ status: "ok", service: d.service, env: d.env }))
      .catch((err: Error) =>
        setHealth({ status: "error", message: err.message })
      );
    fetchTeams().then(setTeams).catch(() => {});
    fetchUpcomingGames().then(setGames).catch(() => {});
  }, []);

  const teamsById = Object.fromEntries(teams.map((t) => [t.id, t]));

  return (
    <main className="min-h-screen px-6 py-16">
      <div className="mx-auto max-w-5xl">
        <header className="mb-12">
          <p className="text-sm uppercase tracking-widest text-accent">
            nba predict
          </p>
          <h1 className="mt-2 text-4xl font-bold tracking-tight">
            Predictive analytics for NBA games
          </h1>
          <p className="mt-3 text-gray-400">
            Win probabilities, player projections, and trends — currently
            served by a mock predictor.
          </p>
        </header>

        <section className="rounded-2xl border border-white/5 bg-card p-6 shadow-lg">
          <div className="flex items-center justify-between">
            <h2 className="text-lg font-semibold">Backend status</h2>
            <StatusPill state={health} />
          </div>
          <dl className="mt-6 grid grid-cols-1 gap-4 sm:grid-cols-2">
            <Field label="API URL" value={API_URL} mono />
            <Field
              label="Service"
              value={health.status === "ok" ? health.service : "—"}
              mono
            />
            <Field
              label="Environment"
              value={health.status === "ok" ? health.env : "—"}
            />
            <Field
              label="Docs"
              value={
                <a
                  href={`${API_URL}/docs`}
                  target="_blank"
                  rel="noreferrer"
                  className="text-accent underline underline-offset-4"
                >
                  /docs
                </a>
              }
            />
          </dl>
          {health.status === "error" && (
            <p className="mt-6 text-sm text-red-400">
              Error: {health.message}
            </p>
          )}
        </section>

        <section className="mt-10">
          <div className="mb-4 flex items-baseline justify-between">
            <h2 className="text-lg font-semibold">Upcoming games</h2>
            <span className="text-xs text-gray-500">
              mock predictions · deterministic
            </span>
          </div>
          {games.length === 0 ? (
            <p className="text-sm text-gray-500">Loading…</p>
          ) : (
            <ul className="grid grid-cols-1 gap-4 md:grid-cols-2">
              {games.map((g) => (
                <GameCard
                  key={g.id}
                  game={g}
                  home={teamsById[g.home_team_id]}
                  away={teamsById[g.away_team_id]}
                />
              ))}
            </ul>
          )}
        </section>

        <footer className="mt-12 text-xs text-gray-500">
          Real ML pipeline is stubbed — see <code>ml/README.md</code>.
        </footer>
      </div>
    </main>
  );
}

function GameCard({
  game,
  home,
  away,
}: {
  game: Game;
  home?: Team;
  away?: Team;
}) {
  const homePct = Math.round(game.prediction.home_win_prob * 100);
  const awayPct = 100 - homePct;
  const favored = homePct >= 50 ? home : away;
  const spread = game.prediction.projected_spread;
  const tipoff = new Date(game.tipoff_at).toLocaleString(undefined, {
    weekday: "short",
    month: "short",
    day: "numeric",
    hour: "numeric",
    minute: "2-digit",
  });

  return (
    <li className="rounded-2xl border border-white/5 bg-card p-5">
      <div className="flex items-center justify-between text-xs text-gray-500">
        <span>{tipoff}</span>
        <span className="font-mono">{game.prediction.model_version}</span>
      </div>

      <div className="mt-3 flex items-center justify-between">
        <TeamLine team={away} pct={awayPct} />
        <span className="mx-2 text-xs text-gray-600">@</span>
        <TeamLine team={home} pct={homePct} align="right" />
      </div>

      <div className="mt-4 h-2 overflow-hidden rounded-full bg-white/5">
        <div
          className="h-full bg-accent"
          style={{ width: `${homePct}%` }}
          title={`${home?.abbr ?? "home"} ${homePct}%`}
        />
      </div>

      <div className="mt-4 grid grid-cols-2 gap-3 text-xs">
        <div>
          <div className="text-gray-500">Favored</div>
          <div className="mt-0.5 text-gray-200">
            {favored?.abbr ?? "—"}{" "}
            <span className="text-gray-500">
              ({Math.abs(spread).toFixed(1)})
            </span>
          </div>
        </div>
        <div className="text-right">
          <div className="text-gray-500">Total</div>
          <div className="mt-0.5 text-gray-200">
            {game.prediction.projected_total.toFixed(1)}
          </div>
        </div>
      </div>
    </li>
  );
}

function TeamLine({
  team,
  pct,
  align = "left",
}: {
  team?: Team;
  pct: number;
  align?: "left" | "right";
}) {
  return (
    <div className={`flex-1 ${align === "right" ? "text-right" : "text-left"}`}>
      <div className="text-sm font-semibold text-gray-100">
        {team?.abbr ?? "?"}
      </div>
      <div className="text-xs text-gray-500">{team?.name ?? "Unknown"}</div>
      <div className="mt-1 text-xs text-accent">{pct}%</div>
    </div>
  );
}

function StatusPill({ state }: { state: HealthState }) {
  const map = {
    loading: { label: "Checking…", color: "bg-gray-500/20 text-gray-300" },
    ok: { label: "Online", color: "bg-emerald-500/15 text-emerald-400" },
    error: { label: "Offline", color: "bg-red-500/15 text-red-400" },
  } as const;
  const { label, color } = map[state.status];
  return (
    <span className={`rounded-full px-3 py-1 text-xs font-medium ${color}`}>
      {label}
    </span>
  );
}

function Field({
  label,
  value,
  mono = false,
}: {
  label: string;
  value: React.ReactNode;
  mono?: boolean;
}) {
  return (
    <div>
      <dt className="text-xs uppercase tracking-wide text-gray-500">{label}</dt>
      <dd
        className={`mt-1 text-sm text-gray-200 ${
          mono ? "font-mono" : ""
        } break-all`}
      >
        {value}
      </dd>
    </div>
  );
}

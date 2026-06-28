import { useMutation, useQuery } from "@tanstack/react-query";
import { createRoute } from "@tanstack/react-router";

import { fetchGames, launchGame, type Game } from "../api";
import { Route as rootRoute } from "./__root";

function GameCard({ game }: { game: Game }) {
  const launch = useMutation({ mutationFn: () => launchGame(game.id) });
  return (
    <div style={{ border: "1px solid #ccc", borderRadius: 8, padding: 16 }}>
      {game.thumbnail && (
        <img
          src={`/api/games/${game.id}/thumbnail`}
          alt={game.title}
          style={{ width: "100%", borderRadius: 4 }}
        />
      )}
      <h3>{game.title}</h3>
      <p>{game.description}</p>
      <button onClick={() => launch.mutate()} disabled={launch.isPending}>
        {launch.isPending ? "启动中…" : "启动"}
      </button>
      {launch.isError && <p style={{ color: "red" }}>启动失败</p>}
      {launch.isSuccess && <p style={{ color: "green" }}>已启动</p>}
    </div>
  );
}

function Gallery() {
  const { data, isLoading, isError } = useQuery({ queryKey: ["games"], queryFn: fetchGames });

  if (isLoading) return <p>Loading…</p>;
  if (isError) return <p>无法加载游戏列表,请确认后端已启动。</p>;
  if (!data || data.length === 0) return <p>还没有游戏。往 games/ 里加一个吧。</p>;

  return (
    <div
      style={{
        display: "grid",
        gridTemplateColumns: "repeat(auto-fill, minmax(220px, 1fr))",
        gap: 16,
      }}
    >
      {data.map((game) => (
        <GameCard key={game.id} game={game} />
      ))}
    </div>
  );
}

export const Route = createRoute({
  getParentRoute: () => rootRoute,
  path: "/",
  component: Gallery,
});

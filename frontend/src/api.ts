export type Game = {
  id: string;
  title: string;
  description: string;
  entry: string;
  thumbnail: string | null;
};

export async function fetchGames(): Promise<Game[]> {
  const resp = await fetch("/api/games");
  if (!resp.ok) throw new Error("failed to load games");
  return resp.json();
}

export async function launchGame(id: string): Promise<void> {
  const resp = await fetch(`/api/games/${id}/launch`, { method: "POST" });
  if (!resp.ok) throw new Error("failed to launch game");
}

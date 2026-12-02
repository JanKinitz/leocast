// Fallback ohne Service Worker: gespeicherte Folge einfach direkt vom Podcast-Server holen
export const dynamic = "force-dynamic";

export function GET(req: Request) {
  const u = new URL(req.url).searchParams.get("u") || "";
  if (!/^https?:\/\//i.test(u)) return new Response("Ungültige Adresse", { status: 400 });
  return Response.redirect(u, 302);
}

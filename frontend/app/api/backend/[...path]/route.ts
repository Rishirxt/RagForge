import { NextResponse } from "next/server";
import { backendBaseUrl } from "@/lib/backend";
type Context = { params: Promise<{ path: string[] }> };

async function forward(request: Request, context: Context) {
  const { path } = await context.params;
  const incoming = new URL(request.url);
  const target = new URL(`${backendBaseUrl}/api/${path.map(encodeURIComponent).join("/")}`);
  target.search = incoming.search;
  try {
    const response = await fetch(target, {
      method: request.method,
      headers: request.headers.get("content-type") ? { "Content-Type": request.headers.get("content-type")! } : undefined,
      body: request.method === "GET" || request.method === "HEAD" ? undefined : await request.arrayBuffer(),
      cache: "no-store",
    });
    const body = await response.arrayBuffer();
    if (response.status === 204) return new NextResponse(null, { status: 204 });
    return new NextResponse(body, {
      status: response.status,
      headers: { "Content-Type": response.headers.get("content-type") || "application/json" },
    });
  } catch {
    return NextResponse.json({ detail: "Could not connect to the RAG backend. Check that FastAPI is running." }, { status: 502 });
  }
}

export const GET = forward;
export const POST = forward;
export const DELETE = forward;

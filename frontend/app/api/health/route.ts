import { NextResponse } from "next/server";
import { backendBaseUrl } from "@/lib/backend";

export async function GET() {
  try {
    const response = await fetch(`${backendBaseUrl}/health`, { cache: "no-store" });
    const body = await response.json();
    return NextResponse.json(body, { status: response.status });
  } catch {
    return NextResponse.json({ detail: "Backend unavailable" }, { status: 502 });
  }
}

import { NextRequest } from "next/server";

const UPSTREAM_BASE = process.env.API_BASE || process.env.NEXT_PUBLIC_API_BASE || "http://localhost:8000";
const API_KEY = process.env.API_KEY || "dev-local-key";

function buildUpstreamURL(pathParts: string[], search: string) {
  const path = pathParts.join("/");
  return `${UPSTREAM_BASE.replace(/\/$/, "")}/${path}${search}`;
}

async function proxy(request: NextRequest, pathParts: string[]) {
  const upstreamURL = buildUpstreamURL(pathParts, request.nextUrl.search);
  const headers = new Headers();
  headers.set("X-API-Key", API_KEY);

  const contentType = request.headers.get("content-type");
  if (contentType) {
    headers.set("content-type", contentType);
  }

  const init: RequestInit = {
    method: request.method,
    headers,
    cache: "no-store",
  };

  if (request.method !== "GET" && request.method !== "HEAD") {
    init.body = await request.text();
  }

  const upstream = await fetch(upstreamURL, init);
  const responseHeaders = new Headers();

  for (const header of ["content-type", "content-disposition", "cache-control"]) {
    const value = upstream.headers.get(header);
    if (value) {
      responseHeaders.set(header, value);
    }
  }

  return new Response(await upstream.arrayBuffer(), {
    status: upstream.status,
    headers: responseHeaders,
  });
}

export async function GET(request: NextRequest, context: { params: Promise<{ path: string[] }> }) {
  const { path } = await context.params;
  return proxy(request, path);
}

export async function POST(request: NextRequest, context: { params: Promise<{ path: string[] }> }) {
  const { path } = await context.params;
  return proxy(request, path);
}

export async function DELETE(request: NextRequest, context: { params: Promise<{ path: string[] }> }) {
  const { path } = await context.params;
  return proxy(request, path);
}

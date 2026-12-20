const STRIPPED_REQUEST_HEADERS = new Set([
  "host",
  "cdn-loop",
  "cf-ray",
  "cf-visitor",
  "cf-ipcountry",
  "cf-connecting-ip",
  "connection",
  "keep-alive",
  "transfer-encoding",
]);

const STRIPPED_RESPONSE_HEADERS = new Set([
  "connection",
  "keep-alive",
  "transfer-encoding",
]);

export async function onRequest(context) {
  const backendBase = (context.env.BACKEND_URL || "").trim().replace(/\/+$/, "");
  if (!backendBase) {
    return new Response(
      JSON.stringify({
        error: "BACKEND_URL is not configured in Cloudflare Pages Environment Variables",
      }),
      {
        status: 500,
        headers: { "Content-Type": "application/json; charset=utf-8" },
      }
    );
  }

  const incomingUrl = new URL(context.request.url);
  const targetUrl = `${backendBase}${incomingUrl.pathname}${incomingUrl.search}`;

  const headers = new Headers();
  for (const [key, value] of context.request.headers.entries()) {
    if (!STRIPPED_REQUEST_HEADERS.has(key.toLowerCase())) {
      headers.set(key, value);
    }
  }

  headers.set("X-Forwarded-Host", incomingUrl.host);
  headers.set("X-Forwarded-Proto", incomingUrl.protocol.replace(":", ""));

  const clientIp = context.request.headers.get("CF-Connecting-IP");
  if (clientIp) {
    const existing = headers.get("X-Forwarded-For");
    headers.set("X-Forwarded-For", existing ? `${existing}, ${clientIp}` : clientIp);
  }

  const method = context.request.method.toUpperCase();
  const init = {
    method,
    headers,
    redirect: "manual",
  };

  if (method !== "GET" && method !== "HEAD") {
    init.body = context.request.body;
  }

  try {
    const upstream = await fetch(targetUrl, init);
    const respHeaders = new Headers();
    for (const [key, value] of upstream.headers.entries()) {
      if (!STRIPPED_RESPONSE_HEADERS.has(key.toLowerCase())) {
        respHeaders.set(key, value);
      }
    }

    return new Response(upstream.body, {
      status: upstream.status,
      statusText: upstream.statusText,
      headers: respHeaders,
    });
  } catch (err) {
    return new Response(
      JSON.stringify({
        error: "Failed to reach VPS backend",
        detail: String(err),
      }),
      {
        status: 502,
        headers: { "Content-Type": "application/json; charset=utf-8" },
      }
    );
  }
}

const DEFAULT_BACKEND_URL = "https://abdoquiz.135-126-199-130.sslip.io";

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

function getBackendBase(env) {
  return (env?.BACKEND_URL || DEFAULT_BACKEND_URL).trim().replace(/\/+$/, "");
}

function jsonResponse(data, status = 200) {
  return new Response(JSON.stringify(data), {
    status,
    headers: { "Content-Type": "application/json; charset=utf-8" },
  });
}

async function handleHealth(env) {
  const backendBase = getBackendBase(env);
  try {
    const upstream = await fetch(`${backendBase}/health`, {
      method: "GET",
      redirect: "manual",
    });

    return jsonResponse(
      {
        worker: "ok",
        backend_url: backendBase,
        backend_status: upstream.status,
        backend_ok: upstream.ok,
      },
      upstream.ok ? 200 : 502
    );
  } catch (err) {
    return jsonResponse(
      {
        worker: "ok",
        backend_url: backendBase,
        backend_ok: false,
        error: String(err),
      },
      502
    );
  }
}

async function proxyApi(request, env, incomingUrl) {
  const backendBase = getBackendBase(env);
  const targetUrl = `${backendBase}${incomingUrl.pathname}${incomingUrl.search}`;

  const headers = new Headers();
  for (const [key, value] of request.headers.entries()) {
    if (!STRIPPED_REQUEST_HEADERS.has(key.toLowerCase())) {
      headers.set(key, value);
    }
  }

  headers.set("X-Forwarded-Host", incomingUrl.host);
  headers.set("X-Forwarded-Proto", incomingUrl.protocol.replace(":", ""));

  const clientIp = request.headers.get("CF-Connecting-IP");
  if (clientIp) {
    const existing = headers.get("X-Forwarded-For");
    headers.set("X-Forwarded-For", existing ? `${existing}, ${clientIp}` : clientIp);
  }

  const method = request.method.toUpperCase();
  const init = {
    method,
    headers,
    redirect: "manual",
  };

  if (method !== "GET" && method !== "HEAD") {
    init.body = request.body;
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
    return jsonResponse(
      {
        error: "Failed to reach VPS backend",
        detail: String(err),
      },
      502
    );
  }
}

export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    const { pathname } = url;

    if (pathname === "/health") {
      return handleHealth(env);
    }

    if (pathname === "/api" || pathname.startsWith("/api/")) {
      return proxyApi(request, env, url);
    }

    return env.ASSETS.fetch(request);
  },
};

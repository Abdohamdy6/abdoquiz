export async function onRequestGet(context) {
  const backendBase = (context.env.BACKEND_URL || "").trim().replace(/\/+$/, "");
  if (!backendBase) {
    return new Response(
      JSON.stringify({
        pages: "ok",
        backend_configured: false,
        error: "Set BACKEND_URL in Cloudflare Pages Environment Variables",
      }),
      {
        status: 500,
        headers: { "Content-Type": "application/json; charset=utf-8" },
      }
    );
  }

  try {
    const upstream = await fetch(`${backendBase}/health`, {
      method: "GET",
      redirect: "manual",
    });

    return new Response(
      JSON.stringify({
        pages: "ok",
        backend_configured: true,
        backend_status: upstream.status,
        backend_ok: upstream.ok,
      }),
      {
        status: upstream.ok ? 200 : 502,
        headers: { "Content-Type": "application/json; charset=utf-8" },
      }
    );
  } catch (err) {
    return new Response(
      JSON.stringify({
        pages: "ok",
        backend_configured: true,
        backend_ok: false,
        error: String(err),
      }),
      {
        status: 502,
        headers: { "Content-Type": "application/json; charset=utf-8" },
      }
    );
  }
}

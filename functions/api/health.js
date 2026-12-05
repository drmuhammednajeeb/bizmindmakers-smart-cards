export async function onRequestGet({ env }) {
  try {
    if (!env.DB) {
      return json({ status: "degraded", database: "not_configured" }, 503);
    }

    await env.DB.prepare("SELECT 1 AS ok").first();
    return json({ status: "ok", database: "connected" }, 200);
  } catch {
    return json({ status: "degraded", database: "unavailable" }, 503);
  }
}

function json(body, status) {
  return new Response(JSON.stringify(body), {
    status,
    headers: {
      "content-type": "application/json; charset=utf-8",
      "cache-control": "no-store",
      "x-content-type-options": "nosniff",
      "referrer-policy": "no-referrer"
    }
  });
}

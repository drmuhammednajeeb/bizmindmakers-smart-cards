const SLUG_PATTERN = /^[a-z0-9](?:[a-z0-9-]{0,78}[a-z0-9])?$/;

export async function onRequestGet({ env, params }) {
  const slug = String(params.slug || "").toLowerCase();

  if (!SLUG_PATTERN.test(slug) || !env.DB) {
    return json({ error: "Card not found" }, 404);
  }

  try {
    const card = await env.DB.prepare(
      `SELECT
        c.id,
        c.display_name,
        c.job_title,
        c.bio,
        c.avatar_url,
        CASE WHEN c.phone_is_public = 1 THEN c.phone ELSE NULL END AS phone,
        CASE WHEN c.email_is_public = 1 THEN c.email ELSE NULL END AS email,
        CASE WHEN c.whatsapp_is_public = 1 THEN c.whatsapp ELSE NULL END AS whatsapp,
        CASE WHEN c.website_is_public = 1 THEN c.website_url ELSE NULL END AS website_url,
        CASE WHEN c.location_is_public = 1 THEN c.location_label ELSE NULL END AS location_label,
        CASE WHEN c.location_is_public = 1 THEN c.location_url ELSE NULL END AS location_url,
        c.theme_key
      FROM cards c
      INNER JOIN tenants t ON t.id = c.tenant_id
      WHERE c.slug = ?1
        AND c.status = 'published'
        AND t.status = 'active'
      LIMIT 1`
    ).bind(slug).first();

    if (!card) return json({ error: "Card not found" }, 404);

    const linksResult = await env.DB.prepare(
      `SELECT label, link_type, url
       FROM card_links
       WHERE card_id = ?1
         AND is_public = 1
         AND is_active = 1
       ORDER BY sort_order ASC, created_at ASC`
    ).bind(card.id).all();

    const { id, ...publicCard } = card;
    return json({
      card: publicCard,
      links: (linksResult.results || []).map(({ label, link_type, url }) => ({
        label,
        type: link_type,
        url
      }))
    }, 200);
  } catch {
    return json({ error: "Unable to load card" }, 503);
  }
}

function json(body, status) {
  return new Response(JSON.stringify(body), {
    status,
    headers: {
      "content-type": "application/json; charset=utf-8",
      "cache-control": "no-store",
      "x-content-type-options": "nosniff",
      "referrer-policy": "strict-origin-when-cross-origin",
      "content-security-policy": "default-src 'none'; frame-ancestors 'none'"
    }
  });
}

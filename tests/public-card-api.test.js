import test from "node:test";
import assert from "node:assert/strict";
import { onRequestGet as getPublicCard } from "../functions/api/cards/[slug].js";
import { onRequestGet as getHealth } from "../functions/api/health.js";

function makeDb({ card = null, links = [] } = {}) {
  return {
    prepare(sql) {
      return {
        bind() {
          return {
            async first() {
              if (sql.includes("FROM cards")) return card;
              return { ok: 1 };
            },
            async all() {
              if (sql.includes("FROM card_links")) return { results: links };
              return { results: [] };
            }
          };
        }
      };
    }
  };
}

const publishedCard = {
  id: "internal-card-id",
  display_name: "Demo Person",
  job_title: "Consultant",
  bio: "A fictional test profile",
  avatar_url: null,
  phone: null,
  email: "public@example.test",
  whatsapp: null,
  website_url: "https://example.test",
  location_label: null,
  location_url: null,
  theme_key: "quantum-gold"
};

test("public endpoint returns only public card fields and active public links", async () => {
  const env = {
    DB: makeDb({
      card: publishedCard,
      links: [{ label: "LinkedIn", link_type: "social", url: "https://linkedin.com/in/demo" }]
    })
  };

  const response = await getPublicCard({ env, params: { slug: "demo-person" } });
  const body = await response.json();

  assert.equal(response.status, 200);
  assert.equal(body.card.display_name, "Demo Person");
  assert.equal(body.card.email, "public@example.test");
  assert.equal("id" in body.card, false);
  assert.equal("tenant_id" in body.card, false);
  assert.equal(body.links.length, 1);
  assert.equal(body.links[0].type, "social");
});

test("unknown or unpublished cards return not found", async () => {
  const response = await getPublicCard({
    env: { DB: makeDb({ card: null }) },
    params: { slug: "not-published" }
  });

  assert.equal(response.status, 404);
  assert.deepEqual(await response.json(), { error: "Card not found" });
});

test("invalid slugs are rejected before querying the database", async () => {
  const response = await getPublicCard({
    env: { DB: makeDb({ card: publishedCard }) },
    params: { slug: "../private" }
  });

  assert.equal(response.status, 404);
});

test("health endpoint reports a reachable database", async () => {
  const response = await getHealth({ env: { DB: makeDb() } });
  const body = await response.json();

  assert.equal(response.status, 200);
  assert.equal(body.status, "ok");
  assert.equal(body.database, "connected");
});

test("health endpoint reports missing database binding without exposing internals", async () => {
  const response = await getHealth({ env: {} });
  const body = await response.json();

  assert.equal(response.status, 503);
  assert.deepEqual(body, { status: "degraded", database: "not_configured" });
});

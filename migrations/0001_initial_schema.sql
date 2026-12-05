PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS tenants (
  id TEXT PRIMARY KEY,
  name TEXT NOT NULL CHECK (length(trim(name)) BETWEEN 1 AND 120),
  slug TEXT NOT NULL UNIQUE CHECK (length(slug) BETWEEN 2 AND 60 AND slug NOT GLOB '*[^a-z0-9-]*' AND substr(slug, 1, 1) GLOB '[a-z0-9]' AND substr(slug, -1, 1) GLOB '[a-z0-9]'),
  status TEXT NOT NULL DEFAULT 'active' CHECK (status IN ('active', 'suspended')),
  created_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ', 'now')),
  updated_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ', 'now'))
);

CREATE TABLE IF NOT EXISTS users (
  id TEXT PRIMARY KEY,
  auth_subject TEXT NOT NULL UNIQUE,
  email TEXT NOT NULL COLLATE NOCASE UNIQUE,
  display_name TEXT,
  status TEXT NOT NULL DEFAULT 'active' CHECK (status IN ('active', 'disabled')),
  created_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ', 'now')),
  updated_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ', 'now'))
);

CREATE TABLE IF NOT EXISTS memberships (
  id TEXT PRIMARY KEY,
  tenant_id TEXT NOT NULL,
  user_id TEXT NOT NULL,
  role TEXT NOT NULL CHECK (role IN ('owner', 'admin', 'editor', 'viewer')),
  status TEXT NOT NULL DEFAULT 'active' CHECK (status IN ('invited', 'active', 'suspended')),
  created_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ', 'now')),
  UNIQUE (tenant_id, user_id),
  FOREIGN KEY (tenant_id) REFERENCES tenants(id) ON DELETE RESTRICT,
  FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE RESTRICT
);

CREATE INDEX IF NOT EXISTS idx_memberships_user_status ON memberships(user_id, status);
CREATE INDEX IF NOT EXISTS idx_memberships_tenant_status ON memberships(tenant_id, status);

CREATE TABLE IF NOT EXISTS themes (
  id TEXT PRIMARY KEY,
  theme_key TEXT NOT NULL UNIQUE,
  name TEXT NOT NULL,
  config_json TEXT NOT NULL DEFAULT '{}' CHECK (json_valid(config_json)),
  is_active INTEGER NOT NULL DEFAULT 1 CHECK (is_active IN (0, 1)),
  created_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ', 'now'))
);

CREATE TABLE IF NOT EXISTS cards (
  id TEXT PRIMARY KEY,
  tenant_id TEXT NOT NULL,
  slug TEXT NOT NULL UNIQUE CHECK (length(slug) BETWEEN 2 AND 80 AND slug NOT GLOB '*[^a-z0-9-]*' AND substr(slug, 1, 1) GLOB '[a-z0-9]' AND substr(slug, -1, 1) GLOB '[a-z0-9]'),
  status TEXT NOT NULL DEFAULT 'draft' CHECK (status IN ('draft', 'published', 'disabled')),
  display_name TEXT NOT NULL CHECK (length(trim(display_name)) BETWEEN 1 AND 100),
  job_title TEXT,
  bio TEXT,
  avatar_url TEXT,
  phone TEXT,
  phone_is_public INTEGER NOT NULL DEFAULT 0 CHECK (phone_is_public IN (0, 1)),
  email TEXT,
  email_is_public INTEGER NOT NULL DEFAULT 0 CHECK (email_is_public IN (0, 1)),
  whatsapp TEXT,
  whatsapp_is_public INTEGER NOT NULL DEFAULT 0 CHECK (whatsapp_is_public IN (0, 1)),
  website_url TEXT,
  website_is_public INTEGER NOT NULL DEFAULT 0 CHECK (website_is_public IN (0, 1)),
  location_label TEXT,
  location_url TEXT,
  location_is_public INTEGER NOT NULL DEFAULT 0 CHECK (location_is_public IN (0, 1)),
  theme_key TEXT NOT NULL DEFAULT 'quantum-gold',
  published_at TEXT,
  created_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ', 'now')),
  updated_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ', 'now')),
  UNIQUE (id, tenant_id),
  FOREIGN KEY (tenant_id) REFERENCES tenants(id) ON DELETE RESTRICT,
  FOREIGN KEY (theme_key) REFERENCES themes(theme_key) ON DELETE RESTRICT
);

CREATE INDEX IF NOT EXISTS idx_cards_tenant_status ON cards(tenant_id, status);
CREATE INDEX IF NOT EXISTS idx_cards_public_slug_status ON cards(slug, status);

CREATE TABLE IF NOT EXISTS card_links (
  id TEXT PRIMARY KEY,
  tenant_id TEXT NOT NULL,
  card_id TEXT NOT NULL,
  label TEXT NOT NULL CHECK (length(trim(label)) BETWEEN 1 AND 80),
  link_type TEXT NOT NULL CHECK (link_type IN ('social', 'website', 'booking', 'portfolio', 'document', 'other')),
  url TEXT NOT NULL,
  is_public INTEGER NOT NULL DEFAULT 1 CHECK (is_public IN (0, 1)),
  is_active INTEGER NOT NULL DEFAULT 1 CHECK (is_active IN (0, 1)),
  sort_order INTEGER NOT NULL DEFAULT 0,
  created_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ', 'now')),
  updated_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ', 'now')),
  FOREIGN KEY (card_id, tenant_id) REFERENCES cards(id, tenant_id) ON DELETE CASCADE,
  FOREIGN KEY (tenant_id) REFERENCES tenants(id) ON DELETE RESTRICT
);

CREATE INDEX IF NOT EXISTS idx_card_links_public_order ON card_links(card_id, tenant_id, is_public, is_active, sort_order);

CREATE TABLE IF NOT EXISTS analytics_events (
  id TEXT PRIMARY KEY,
  tenant_id TEXT NOT NULL,
  card_id TEXT NOT NULL,
  event_type TEXT NOT NULL CHECK (event_type IN ('view', 'whatsapp_click', 'call_click', 'email_click', 'website_click', 'share', 'vcard_download', 'link_click')),
  occurred_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ', 'now')),
  referrer_host TEXT,
  country_code TEXT,
  visitor_token_hash TEXT,
  metadata_json TEXT NOT NULL DEFAULT '{}' CHECK (json_valid(metadata_json)),
  FOREIGN KEY (card_id, tenant_id) REFERENCES cards(id, tenant_id) ON DELETE CASCADE,
  FOREIGN KEY (tenant_id) REFERENCES tenants(id) ON DELETE RESTRICT
);

CREATE INDEX IF NOT EXISTS idx_analytics_tenant_time ON analytics_events(tenant_id, occurred_at);
CREATE INDEX IF NOT EXISTS idx_analytics_card_time ON analytics_events(card_id, occurred_at);

CREATE TABLE IF NOT EXISTS audit_logs (
  id TEXT PRIMARY KEY,
  tenant_id TEXT NOT NULL,
  actor_user_id TEXT,
  action TEXT NOT NULL,
  entity_type TEXT NOT NULL,
  entity_id TEXT,
  occurred_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ', 'now')),
  metadata_json TEXT NOT NULL DEFAULT '{}' CHECK (json_valid(metadata_json)),
  FOREIGN KEY (tenant_id) REFERENCES tenants(id) ON DELETE RESTRICT,
  FOREIGN KEY (actor_user_id) REFERENCES users(id) ON DELETE SET NULL
);

CREATE INDEX IF NOT EXISTS idx_audit_tenant_time ON audit_logs(tenant_id, occurred_at);

INSERT OR IGNORE INTO themes (id, theme_key, name, config_json)
VALUES ('theme-quantum-gold', 'quantum-gold', 'Quantum Gold', '{"surface":"midnight","accent":"gold","mode":"dark"}');

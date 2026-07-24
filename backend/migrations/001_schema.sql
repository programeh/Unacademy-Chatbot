-- =============================================================
-- Migration 001 — schema
-- Sessions/messages are Redis-only (ephemeral, cheap).
-- Postgres stores only config & versioned prompts.
-- Run via: python scripts/migrate.py
-- =============================================================

-- ── Prompt versions ───────────────────────────────────────────
-- goal = NULL  → base system prompt
-- goal = 'neet' → goal-specific context suffix (appended to base)
-- Only one row per goal slot may have is_active = TRUE.
CREATE TABLE IF NOT EXISTS prompt_versions (
    id          SERIAL      PRIMARY KEY,
    goal        TEXT,
    version     INTEGER     NOT NULL,
    content     TEXT        NOT NULL,
    is_active   BOOLEAN     NOT NULL DEFAULT FALSE,
    notes       TEXT,
    created_by  TEXT,
    created_at  TIMESTAMPTZ DEFAULT NOW(),
    UNIQUE (goal, version)
);
-- Enforce single active prompt per goal slot
CREATE UNIQUE INDEX IF NOT EXISTS uidx_prompt_active
    ON prompt_versions (COALESCE(goal, '__base__'))
    WHERE is_active = TRUE;

-- ── Goal detection keywords ───────────────────────────────────
CREATE TABLE IF NOT EXISTS goal_keywords (
    id      SERIAL  PRIMARY KEY,
    goal    TEXT    NOT NULL,
    keyword TEXT    NOT NULL,
    UNIQUE (goal, keyword)
);

-- ── Natural-language goal-switch trigger phrases ──────────────
CREATE TABLE IF NOT EXISTS goal_switch_phrases (
    id      SERIAL  PRIMARY KEY,
    phrase  TEXT    NOT NULL UNIQUE
);

-- ── Scripted confirmation messages shown after a goal switch ─
CREATE TABLE IF NOT EXISTS goal_confirmations (
    goal     TEXT PRIMARY KEY,
    message  TEXT NOT NULL
);

-- ── Quick-reply chip rules ────────────────────────────────────
CREATE TABLE IF NOT EXISTS quick_reply_rules (
    id      SERIAL  PRIMARY KEY,
    keyword TEXT    NOT NULL UNIQUE,
    chips   TEXT[]  NOT NULL
);

-- ── Misc config (default quick replies, feature flags, etc.) ──
CREATE TABLE IF NOT EXISTS config (
    key        TEXT PRIMARY KEY,
    value      JSONB NOT NULL,
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

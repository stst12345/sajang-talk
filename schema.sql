-- 🏪 사장톡 (sajang.1yeol.com) — Cloudflare D1 / SQLite schema
-- 계정의 D1 무료 슬롯(10개)이 가득 차 있어 kw-analyzer-db 안에 sj_ 프리픽스로 공용 저장한다.
-- 적용: python3 work/sajang-talk-deploy/cf.py schema  (각 문장을 D1 HTTP API로 순서대로 실행)

CREATE TABLE IF NOT EXISTS sj_posts (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  category TEXT NOT NULL DEFAULT 'free' CHECK (category IN ('vent', 'money', 'tax', 'staff', 'free')),
  industry TEXT NOT NULL DEFAULT 'etc' CHECK (industry IN ('food', 'cafe', 'delivery', 'retail', 'beauty', 'service', 'etc')),
  title TEXT NOT NULL,
  body TEXT NOT NULL,
  author_nick TEXT NOT NULL DEFAULT 'ㅇㅇ',
  ip_prefix TEXT NOT NULL DEFAULT '',
  ip_hash TEXT NOT NULL DEFAULT '',
  password_hash TEXT NOT NULL DEFAULT 'seed-account-disabled',
  password_salt TEXT NOT NULL DEFAULT '',
  views INTEGER NOT NULL DEFAULT 0,
  is_notice INTEGER NOT NULL DEFAULT 0,
  is_hidden INTEGER NOT NULL DEFAULT 0,
  is_seed INTEGER NOT NULL DEFAULT 0,
  created_at TEXT NOT NULL,
  updated_at TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS sj_idx_posts_feed ON sj_posts (is_hidden, is_notice DESC, created_at DESC, id DESC);
CREATE INDEX IF NOT EXISTS sj_idx_posts_cat ON sj_posts (category, industry, created_at DESC);
CREATE INDEX IF NOT EXISTS sj_idx_posts_ip ON sj_posts (ip_hash, created_at DESC);

CREATE TABLE IF NOT EXISTS sj_comments (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  post_id INTEGER NOT NULL,
  parent_id INTEGER,
  body TEXT NOT NULL,
  author_nick TEXT NOT NULL DEFAULT 'ㅇㅇ',
  ip_prefix TEXT NOT NULL DEFAULT '',
  ip_hash TEXT NOT NULL DEFAULT '',
  password_hash TEXT NOT NULL DEFAULT 'seed-account-disabled',
  password_salt TEXT NOT NULL DEFAULT '',
  is_hidden INTEGER NOT NULL DEFAULT 0,
  is_seed INTEGER NOT NULL DEFAULT 0,
  created_at TEXT NOT NULL,
  updated_at TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS sj_idx_comments_post ON sj_comments (post_id, is_hidden, created_at ASC, id ASC);
CREATE INDEX IF NOT EXISTS sj_idx_comments_parent ON sj_comments (parent_id);
CREATE INDEX IF NOT EXISTS sj_idx_comments_ip ON sj_comments (ip_hash, created_at DESC);

CREATE TABLE IF NOT EXISTS sj_votes (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  target_type TEXT NOT NULL CHECK (target_type IN ('post', 'comment')),
  target_id INTEGER NOT NULL,
  voter_key TEXT NOT NULL,
  value INTEGER NOT NULL CHECK (value IN (1, -1)),
  created_at TEXT NOT NULL,
  updated_at TEXT NOT NULL,
  UNIQUE (target_type, target_id, voter_key)
);
CREATE INDEX IF NOT EXISTS sj_idx_votes_target ON sj_votes (target_type, target_id);
CREATE INDEX IF NOT EXISTS sj_idx_votes_voter ON sj_votes (voter_key);

CREATE TABLE IF NOT EXISTS sj_reports (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  target_type TEXT NOT NULL CHECK (target_type IN ('post', 'comment')),
  target_id INTEGER NOT NULL,
  reporter_key TEXT NOT NULL,
  reason TEXT NOT NULL CHECK (reason IN ('spam', 'abuse', 'sexual', 'illegal', 'other')),
  detail TEXT NOT NULL DEFAULT '',
  status TEXT NOT NULL DEFAULT 'open' CHECK (status IN ('open', 'resolved')),
  created_at TEXT NOT NULL,
  UNIQUE (target_type, target_id, reporter_key)
);
CREATE INDEX IF NOT EXISTS sj_idx_reports_target ON sj_reports (target_type, target_id, status);
CREATE INDEX IF NOT EXISTS sj_idx_reports_status ON sj_reports (status, created_at DESC);

CREATE TABLE IF NOT EXISTS sj_rate_events (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  client_key TEXT NOT NULL,
  action TEXT NOT NULL,
  created_at TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS sj_idx_rate_events ON sj_rate_events (client_key, action, created_at);

CREATE TABLE IF NOT EXISTS sj_views_daily (
  day TEXT PRIMARY KEY,
  views INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE IF NOT EXISTS sj_blocks (
  ip_hash TEXT PRIMARY KEY,
  ip_prefix TEXT NOT NULL DEFAULT '',
  reason TEXT NOT NULL DEFAULT '',
  created_at TEXT NOT NULL
);

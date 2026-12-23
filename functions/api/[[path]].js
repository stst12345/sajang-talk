// 🏪 사장톡 — 자영업자 익명 커뮤니티 · Cloudflare Pages Functions API (D1)
// 라우트: /api/*  (functions/api/[[path]].js)
// 로컬 검증은 local_server.py(SQLite)의 동일 계약 구현으로 수행한다.
//
// D1은 계정 슬롯(10개)이 가득 차 있어 kw-analyzer-db 안에 sj_ 프리픽스 테이블로 저장한다.
// 비밀 값: env.SAJANG_ADMIN_PASSWORD (관리자 비밀번호), env.TURNSTILE_SECRET_KEY (Turnstile 비밀 키)

const SITE_URL = 'https://sajang.1yeol.com';
const SITE_NAME = '사장톡';
const ADSENSE_CLIENT = 'ca-pub-3132562341790872';
const ADSENSE_SLOTS = { top: '__AD_TOP__', mid: '__AD_MID__', bottom: '__AD_BOTTOM__' };
const ADSENSE_ENABLED = true;

const CATEGORIES = {
  vent: { emoji: '😤', label: '오늘 장사 한탄' },
  money: { emoji: '💰', label: '매출·정산·수수료' },
  tax: { emoji: '📋', label: '세무·대출·지원금' },
  staff: { emoji: '🙋', label: '알바·손님·진상' },
  free: { emoji: '☕', label: '자유·노하우' },
};
const CATEGORY_KEYS = Object.keys(CATEGORIES);
const INDUSTRIES = {
  food: '음식점',
  cafe: '카페',
  delivery: '배달',
  retail: '소매',
  beauty: '미용·뷰티',
  service: '서비스',
  etc: '기타',
};
const INDUSTRY_KEYS = Object.keys(INDUSTRIES);
const REPORT_REASONS = {
  spam: '광고·스팸',
  abuse: '욕설·비방',
  sexual: '음란·성적',
  illegal: '불법·사기',
  other: '기타',
};
const REPORT_REASON_KEYS = Object.keys(REPORT_REASONS);
const REPORT_BLIND_THRESHOLD = 3;
const CONCEPT_MIN_UP = 5;
const BEST_WINDOW_HOURS = 48;
const PAGE_SIZE = 20;
const SEARCH_MAX_LEN = 40;
const TITLE_MAX = 60;
const TITLE_MIN = 2;
const BODY_MAX = 3000;
const BODY_MIN = 10;
const COMMENT_MAX = 500;
const NICK_MAX = 12;
const RESERVED_NICKS = ['사장톡지기', '관리자', '운영자', 'admin', '사장톡'];
const PASSWORD_RE = /^\d{4}$/;
const VOTER_RE = /^[A-Za-z0-9_-]{8,64}$/;
const ADMIN_COOKIE = 'sj_admin';
const ADMIN_SESSION_TTL = 60 * 60 * 12; // 12시간

// 금칙어 — 불법 사금융 · 도박 · 성인 · 스팸 유도
const BAD_WORDS = [
  '무직자대출', '신용불량자대출', '당일대출', '선불수수료', '무담보대출', '소액결제현금화',
  '휴대폰소액결제', '상품권현금화', '리볼빙현금화', '저신용대출', '일수대출',
  '토토사이트', '토토', '바카라', '카지노', '먹튀', '스포츠토토', '온라인카지노', '슬롯머신',
  '성인광고', '출장안마', '키스방', '룸싸롱', '조건만남', '비아그라', '오피사이트', '오피가이드',
  '텔레그램', '카톡문의', '카카오톡문의', '오픈채팅', '수익보장', '재택알바',
  '시발', '씨발', '병신', '개새끼',
];
const BAD_PATTERNS = [
  /t\.me\//i,
  /telegram\.me\//i,
  /open\.kakao\.com/i,
  /kakaoopen/i,
  /bit\.ly\/|tinyurl\.com|goo\.gl\/|cutt\.ly\/|linktr\.ee\//i,
  /(카톡|카카오톡|텔레그램|오픈채팅|위챗|라인)\s*(문의|주소|아이디|추가|입장)/i,
  /(010|011|016|017|018|019)[-\s.]?\d{3,4}[-\s.]?\d{4}/,
  /(\S)\1{14,}/,
];

const JSON_HEADERS = {
  'Content-Type': 'application/json; charset=utf-8',
  'Cache-Control': 'no-store',
  'X-Content-Type-Options': 'nosniff',
  'Referrer-Policy': 'strict-origin-when-cross-origin',
};

const POST_AGG = `
SELECT p.*,
  (SELECT COUNT(*) FROM sj_votes v WHERE v.target_type = 'post' AND v.target_id = p.id AND v.value = 1) AS upvotes,
  (SELECT COUNT(*) FROM sj_votes v WHERE v.target_type = 'post' AND v.target_id = p.id AND v.value = -1) AS downvotes,
  (SELECT COUNT(*) FROM sj_comments c WHERE c.post_id = p.id AND c.is_hidden = 0) AS comment_count
FROM sj_posts p
`;

const COMMENT_AGG = `
SELECT c.*,
  (SELECT COUNT(*) FROM sj_votes v WHERE v.target_type = 'comment' AND v.target_id = c.id AND v.value = 1) AS upvotes,
  (SELECT COUNT(*) FROM sj_votes v WHERE v.target_type = 'comment' AND v.target_id = c.id AND v.value = -1) AS downvotes
FROM sj_comments c
`;

// ───────────────────────────── 기본 유틸 ─────────────────────────────

function json(data, status = 200) {
  return new Response(JSON.stringify(data), { status, headers: JSON_HEADERS });
}

function jsonError(status, code, message, extra = {}) {
  return json({ ok: false, error: code, message, ...extra }, status);
}

function utcNow() {
  return new Date().toISOString();
}

function utcIsoBefore(seconds) {
  return new Date(Date.now() - seconds * 1000).toISOString();
}

function kstDayKey(tsMs = Date.now()) {
  return new Date(tsMs + 9 * 3600 * 1000).toISOString().slice(0, 10);
}

function kstDayKeyOf(iso) {
  const ms = Date.parse(iso);
  if (!Number.isFinite(ms)) return '';
  return kstDayKey(ms);
}

function round1(value) {
  return Math.round(value * 10) / 10;
}

function hotScore(up, down, comments, views) {
  return up * 8 + comments * 4 + Math.min(views, 2000) * 0.05 - down * 4;
}

function normalizeQuery(value) {
  if (typeof value !== 'string') return '';
  return value.replace(/\s+/g, ' ').trim().slice(0, SEARCH_MAX_LEN);
}

function likeEscape(text) {
  return text.replace(/[\\%_]/g, '\\$&');
}

function categoryLabel(key) {
  return CATEGORIES[key] ? `${CATEGORIES[key].emoji} ${CATEGORIES[key].label}` : key;
}

function categoryEmoji(key) {
  return CATEGORIES[key] ? CATEGORIES[key].emoji : '💬';
}

function industryLabel(key) {
  return INDUSTRIES[key] || key;
}

function authorDisplay(nick, prefix) {
  const n = nick || 'ㅇㅇ';
  return prefix ? `${n}(${prefix})` : n;
}

function makeExcerpt(body, maxLen = 70) {
  const flat = String(body || '').replace(/\s+/g, ' ').trim();
  if (flat.length <= maxLen) return flat;
  return flat.slice(0, maxLen).trimEnd() + '…';
}

function cleanLine(value, maxLen, minLen = 0) {
  if (typeof value !== 'string') return null;
  const text = value.replace(/\s+/g, ' ').trim();
  if (text.length < minLen || text.length > maxLen) return null;
  return text;
}

function cleanMemo(value, maxLen, minLen = 0) {
  if (typeof value !== 'string') return null;
  let text = value.replace(/\r\n/g, '\n').replace(/\r/g, '\n');
  text = text.split('\n').map((line) => line.replace(/[ \t]+/g, ' ').trim()).join('\n');
  text = text.replace(/\n{3,}/g, '\n\n').trim();
  if (text.length < minLen || text.length > maxLen) return null;
  return text;
}

// 금칙어·스팸 분류: null(통과) | 'banned_word' | 'spam'
function classifyText(...values) {
  const joined = values.filter((v) => typeof v === 'string' && v).join('\n').toLowerCase();
  if (!joined) return null;
  if (BAD_WORDS.some((word) => joined.includes(word.toLowerCase()))) return 'banned_word';
  if (BAD_PATTERNS.some((re) => re.test(joined))) return 'spam';
  const links = joined.match(/https?:\/\/[^\s]+/g) || [];
  if (links.length >= 4) return 'spam';
  return null;
}

function bannedMessage(code) {
  if (code === 'banned_word') return '광고·불법 금융·도박·성인·욕설 표현은 등록할 수 없어요.';
  return '도배·스팸(반복 문자·연락처·단축 링크)으로 보여 등록할 수 없어요.';
}

function validVoter(value) {
  if (typeof value === 'string' && VOTER_RE.test(value.trim())) return value.trim();
  return null;
}

function clientIp(request) {
  const cf = request.headers.get('CF-Connecting-IP');
  if (cf && cf.trim()) return cf.trim();
  const xff = request.headers.get('X-Forwarded-For');
  if (xff && xff.trim()) return xff.split(',')[0].trim();
  return '127.0.0.1';
}

function ipPrefix(ip) {
  if (!ip) return '';
  if (ip.includes(':')) {
    const parts = ip.split(':').filter((p) => p !== '');
    return parts.slice(0, 2).join(':').toLowerCase();
  }
  const parts = ip.split('.');
  return parts.length >= 2 ? `${parts[0]}.${parts[1]}` : ip;
}

// ───────────────────────────── DB 헬퍼 ─────────────────────────────

async function dbAll(env, sql, params = []) {
  const stmt = env.DB.prepare(sql);
  const bound = params.length ? stmt.bind(...params) : stmt;
  const result = await bound.all();
  return result.results || [];
}

async function dbFirst(env, sql, params = []) {
  const stmt = env.DB.prepare(sql);
  const bound = params.length ? stmt.bind(...params) : stmt;
  return await bound.first();
}

async function dbRun(env, sql, params = []) {
  const stmt = env.DB.prepare(sql);
  const bound = params.length ? stmt.bind(...params) : stmt;
  return await bound.run();
}

function hexFromBytes(bytes) {
  return Array.from(bytes, (b) => b.toString(16).padStart(2, '0')).join('');
}

async function sha256Hex(text) {
  const digest = await crypto.subtle.digest('SHA-256', new TextEncoder().encode(text));
  return hexFromBytes(new Uint8Array(digest));
}

async function hashPassword(password, salt) {
  return await sha256Hex(`${salt}:${password}`);
}

function randomSalt() {
  const bytes = crypto.getRandomValues(new Uint8Array(8));
  return hexFromBytes(bytes);
}

async function ipHash(ip) {
  return (await sha256Hex(`sajang-talk:${ip}`)).slice(0, 32);
}

async function actorKey(request, voter) {
  const ip = clientIp(request);
  const raw = `${ip}|${voter || '-'}`;
  return (await sha256Hex(raw)).slice(0, 32);
}

async function checkRate(env, key, action, limit, windowSec) {
  const row = await dbFirst(
    env,
    'SELECT COUNT(*) AS n FROM sj_rate_events WHERE client_key = ? AND action = ? AND created_at >= ?',
    [key, action, utcIsoBefore(windowSec)],
  );
  return Number(row ? row.n : 0) < limit;
}

async function recordRate(env, key, action) {
  await dbRun(env, 'INSERT INTO sj_rate_events (client_key, action, created_at) VALUES (?, ?, ?)', [key, action, utcNow()]);
  await dbRun(env, 'DELETE FROM sj_rate_events WHERE created_at < ?', [utcIsoBefore(24 * 3600)]);
}

async function readBody(request) {
  try {
    const text = await request.text();
    if (!text) return { ok: true, data: {} };
    if (text.length > 30000) return { ok: false, response: jsonError(413, 'too_large', '요청이 너무 커요.') };
    const data = JSON.parse(text);
    if (!data || typeof data !== 'object' || Array.isArray(data)) {
      return { ok: false, response: jsonError(400, 'invalid_json', '요청 형식이 올바르지 않아요.') };
    }
    return { ok: true, data };
  } catch (err) {
    return { ok: false, response: jsonError(400, 'invalid_json', '요청 형식이 올바르지 않아요.') };
  }
}

async function checkTurnstile(request, env, body) {
  if (!env.TURNSTILE_SECRET_KEY) return null;
  const token = typeof body.turnstileToken === 'string' ? body.turnstileToken.trim() : '';
  const testMode = Boolean(env.TURNSTILE_TEST_MODE) && env.TURNSTILE_TEST_MODE !== '0' && env.TURNSTILE_TEST_MODE !== 'false';
  if (testMode && token === 'local-test-pass') return null;
  if (!token) return jsonError(400, 'turnstile_failed', '자동 등록 방지 인증을 완료해 주세요.');
  const verifyUrl = env.TURNSTILE_VERIFY_URL || 'https://challenges.cloudflare.com/turnstile/v0/siteverify';
  try {
    const form = new URLSearchParams();
    form.set('secret', env.TURNSTILE_SECRET_KEY);
    form.set('response', token);
    form.set('remoteip', request.headers.get('CF-Connecting-IP') || '');
    const res = await fetch(verifyUrl, { method: 'POST', body: form });
    const data = await res.json();
    if (!data || !data.success) {
      return jsonError(400, 'turnstile_failed', '자동 등록 방지 인증에 실패했어요. 다시 시도해 주세요.');
    }
  } catch (err) {
    return jsonError(503, 'turnstile_unavailable', '자동 등록 방지 확인에 실패했어요. 잠시 후 다시 시도해 주세요.');
  }
  return null;
}

// ───────────────────────────── 직렬화 ─────────────────────────────

function postCard(row) {
  const up = Number(row.upvotes || 0);
  const down = Number(row.downvotes || 0);
  const comments = Number(row.comment_count || 0);
  const views = Number(row.views || 0);
  return {
    id: Number(row.id),
    category: row.category,
    categoryLabel: categoryLabel(row.category),
    categoryEmoji: categoryEmoji(row.category),
    industry: row.industry,
    industryLabel: industryLabel(row.industry),
    title: row.title,
    excerpt: makeExcerpt(row.body, 70),
    authorNick: row.author_nick || 'ㅇㅇ',
    ipPrefix: row.ip_prefix || '',
    authorDisplay: authorDisplay(row.author_nick, row.ip_prefix),
    views,
    upvotes: up,
    downvotes: down,
    commentCount: comments,
    isNotice: Number(row.is_notice) === 1,
    isConcept: up >= CONCEPT_MIN_UP,
    hotScore: round1(hotScore(up, down, comments, views)),
    createdAt: row.created_at,
  };
}

function postDetail(row) {
  return { ...postCard(row), body: row.body };
}

function commentJson(row) {
  const up = Number(row.upvotes || 0);
  const down = Number(row.downvotes || 0);
  const hidden = Number(row.is_hidden) === 1;
  return {
    id: Number(row.id),
    postId: Number(row.post_id),
    parentId: row.parent_id === null || row.parent_id === undefined ? null : Number(row.parent_id),
    body: hidden ? '' : row.body,
    authorNick: hidden ? '' : (row.author_nick || 'ㅇㅇ'),
    ipPrefix: hidden ? '' : (row.ip_prefix || ''),
    authorDisplay: hidden ? '숨김' : authorDisplay(row.author_nick, row.ip_prefix),
    upvotes: up,
    downvotes: down,
    isHidden: hidden,
    createdAt: row.created_at,
  };
}

// ───────────────────────────── 입력 검증 ─────────────────────────────

function validatePost(body) {
  const category = typeof body.category === 'string' ? body.category.trim() : '';
  if (!CATEGORY_KEYS.includes(category)) {
    return { code: 'validation', field: 'category', message: '말머리를 골라 주세요.' };
  }
  const industry = typeof body.industry === 'string' ? body.industry.trim() : '';
  if (!INDUSTRY_KEYS.includes(industry)) {
    return { code: 'validation', field: 'industry', message: '업종을 골라 주세요.' };
  }
  const title = cleanLine(body.title, TITLE_MAX, TITLE_MIN);
  if (title === null) return { code: 'validation', field: 'title', message: `제목은 ${TITLE_MIN}~${TITLE_MAX}자로 적어 주세요.` };
  const text = cleanMemo(body.body, BODY_MAX, BODY_MIN);
  if (text === null) return { code: 'validation', field: 'body', message: `본문은 ${BODY_MIN}~${BODY_MAX.toLocaleString('en-US')}자로 적어 주세요.` };
  let nick = body.nickname === undefined || body.nickname === null || String(body.nickname).trim() === '' ? 'ㅇㅇ' : cleanLine(body.nickname, NICK_MAX, 1);
  if (nick === null) return { code: 'validation', field: 'nickname', message: `닉네임은 1~${NICK_MAX}자로 적어 주세요.` };
  if (RESERVED_NICKS.includes(nick.toLowerCase()) || RESERVED_NICKS.includes(nick)) {
    return { code: 'validation', field: 'nickname', message: '사용할 수 없는 닉네임이에요.' };
  }
  const password = typeof body.password === 'string' ? body.password.trim() : '';
  if (!PASSWORD_RE.test(password)) return { code: 'validation', field: 'password', message: '숫자 4자리 비밀번호를 입력해 주세요.' };
  const banned = classifyText(title, text, nick);
  if (banned) return { code: banned, field: 'body', message: bannedMessage(banned) };
  return { code: 'ok', data: { category, industry, title, body: text, nickname: nick, password } };
}

function validateComment(body) {
  const text = cleanMemo(body.body, COMMENT_MAX, 1);
  if (text === null) return { code: 'validation', field: 'body', message: `댓글은 1~${COMMENT_MAX}자로 적어 주세요.` };
  const nick = body.nickname === undefined || body.nickname === null || String(body.nickname).trim() === '' ? 'ㅇㅇ' : cleanLine(body.nickname, NICK_MAX, 1);
  if (nick === null) return { code: 'validation', field: 'nickname', message: `닉네임은 1~${NICK_MAX}자로 적어 주세요.` };
  if (RESERVED_NICKS.includes(nick.toLowerCase()) || RESERVED_NICKS.includes(nick)) {
    return { code: 'validation', field: 'nickname', message: '사용할 수 없는 닉네임이에요.' };
  }
  const password = typeof body.password === 'string' ? body.password.trim() : '';
  if (!PASSWORD_RE.test(password)) return { code: 'validation', field: 'password', message: '숫자 4자리 비밀번호를 입력해 주세요.' };
  const banned = classifyText(text, nick);
  if (banned) return { code: banned, field: 'body', message: bannedMessage(banned) };
  return { code: 'ok', data: { body: text, nickname: nick, password } };
}

async function passwordMatches(row, password) {
  if (typeof password !== 'string' || !PASSWORD_RE.test(password)) return false;
  if (!row || row.password_hash === 'seed-account-disabled') return false;
  const hash = await hashPassword(password, row.password_salt);
  return hash === row.password_hash;
}

// ───────────────────────────── 글 목록/상세 ─────────────────────────────

function buildListWhere(url) {
  const category = url.searchParams.get('category') || '';
  const industry = url.searchParams.get('industry') || '';
  const q = normalizeQuery(url.searchParams.get('q') || '');
  const where = ['p.is_hidden = 0'];
  const params = [];
  if (category && CATEGORY_KEYS.includes(category)) {
    where.push('p.category = ?');
    params.push(category);
  }
  if (industry && INDUSTRY_KEYS.includes(industry)) {
    where.push('p.industry = ?');
    params.push(industry);
  }
  if (q) {
    const like = `%${likeEscape(q)}%`;
    where.push("(p.title LIKE ? ESCAPE '\\' OR p.body LIKE ? ESCAPE '\\')");
    params.push(like, like);
  }
  return { whereSql: ` WHERE ${where.join(' AND ')}`, params, category, industry, q };
}

async function listPosts(env, url) {
  const tabRaw = (url.searchParams.get('tab') || 'all').trim();
  const tab = ['all', 'concept', 'best'].includes(tabRaw) ? tabRaw : 'all';
  const pageRaw = parseInt(url.searchParams.get('page') || '1', 10);
  const page = Number.isFinite(pageRaw) && pageRaw > 0 ? pageRaw : 1;
  const { whereSql, params } = buildListWhere(url);
  const offset = (page - 1) * PAGE_SIZE;

  if (tab === 'best') {
    const cutoff = new Date(Date.now() - BEST_WINDOW_HOURS * 3600 * 1000).toISOString();
    const rows = await dbAll(
      env,
      `${POST_AGG}${whereSql} AND p.created_at >= ? ORDER BY p.created_at DESC, p.id DESC LIMIT 200`,
      [...params, cutoff],
    );
    const scored = rows
      .map((r) => postCard(r))
      .filter((p) => hotScore(p.upvotes, p.downvotes, p.commentCount, p.views) > 0)
      .sort((a, b) => b.hotScore - a.hotScore || (a.createdAt < b.createdAt ? 1 : -1) || b.id - a.id);
    const total = scored.length;
    return json({
      ok: true, tab, page, pageSize: PAGE_SIZE, total, totalPages: Math.max(1, Math.ceil(total / PAGE_SIZE)),
      posts: scored.slice(offset, offset + PAGE_SIZE),
    });
  }

  if (tab === 'concept') {
    const conceptWhere = `${whereSql} AND (SELECT COUNT(*) FROM sj_votes v WHERE v.target_type = 'post' AND v.target_id = p.id AND v.value = 1) >= ?`;
    const conceptParams = [...params, CONCEPT_MIN_UP];
    const countRow = await dbFirst(env, `SELECT COUNT(*) AS n FROM sj_posts p${conceptWhere}`, conceptParams);
    const total = Number(countRow ? countRow.n : 0);
    const rows = await dbAll(
      env,
      `${POST_AGG}${conceptWhere} ORDER BY upvotes DESC, p.created_at DESC, p.id DESC LIMIT ? OFFSET ?`,
      [...conceptParams, PAGE_SIZE, offset],
    );
    return json({
      ok: true, tab, page, pageSize: PAGE_SIZE, total, totalPages: Math.max(1, Math.ceil(total / PAGE_SIZE)),
      posts: rows.map(postCard),
    });
  }

  const countRow = await dbFirst(env, `SELECT COUNT(*) AS n FROM sj_posts p${whereSql}`, params);
  const total = Number(countRow ? countRow.n : 0);
  const rows = await dbAll(
    env,
    `${POST_AGG}${whereSql} ORDER BY p.is_notice DESC, p.created_at DESC, p.id DESC LIMIT ? OFFSET ?`,
    [...params, PAGE_SIZE, offset],
  );
  return json({
    ok: true, tab, page, pageSize: PAGE_SIZE, total, totalPages: Math.max(1, Math.ceil(total / PAGE_SIZE)),
    posts: rows.map(postCard),
  });
}

async function getPostDetail(env, id) {
  const row = await dbFirst(env, `${POST_AGG} WHERE p.id = ?`, [id]);
  if (!row) return jsonError(404, 'not_found', '글을 찾을 수 없어요.');
  if (Number(row.is_hidden) === 1) {
    return jsonError(404, 'hidden', '신고가 누적되어 가려진 글이에요.');
  }
  await dbRun(env, 'UPDATE sj_posts SET views = views + 1 WHERE id = ?', [id]);
  const day = kstDayKey();
  await dbRun(
    env,
    'INSERT INTO sj_views_daily (day, views) VALUES (?, 1) ON CONFLICT(day) DO UPDATE SET views = views + 1',
    [day],
  );
  row.views = Number(row.views || 0) + 1;
  const comments = await dbAll(
    env,
    `${COMMENT_AGG} WHERE c.post_id = ? ORDER BY c.created_at ASC, c.id ASC LIMIT 500`,
    [id],
  );
  return json({ ok: true, post: postDetail(row), comments: comments.map(commentJson) });
}

// ───────────────────────────── 글 작성/삭제/추천/신고 ─────────────────────────────

async function createPost(request, env) {
  const parsed = await readBody(request);
  if (!parsed.ok) return parsed.response;
  const body = parsed.data;
  if (typeof body.website === 'string' && body.website.trim()) {
    return jsonError(400, 'spam', bannedMessage('spam'));
  }
  const turnstileError = await checkTurnstile(request, env, body);
  if (turnstileError) return turnstileError;

  const validated = validatePost(body);
  if (validated.code !== 'ok') {
    return jsonError(400, validated.code, validated.message, { fields: { [validated.field || 'body']: validated.message } });
  }
  const ip = clientIp(request);
  const hash = await ipHash(ip);
  const blocked = await dbFirst(env, 'SELECT ip_hash FROM sj_blocks WHERE ip_hash = ?', [hash]);
  if (blocked) return jsonError(403, 'blocked', '이 네트워크에서는 글을 작성할 수 없어요.');

  const ckey = await actorKey(request, null);
  if (!(await checkRate(env, ckey, 'post', 5, 600))) {
    return jsonError(429, 'rate_limited', '글은 10분에 5개까지 쓸 수 있어요. 잠시 후 다시 시도해 주세요.');
  }
  const dup = await dbFirst(
    env,
    'SELECT id FROM sj_posts WHERE ip_hash = ? AND title = ? AND body = ? AND created_at >= ?',
    [hash, validated.data.title, validated.data.body, utcIsoBefore(300)],
  );
  if (dup) return jsonError(429, 'duplicate', '같은 글을 짧게 반복 등록할 수 없어요.');

  const salt = randomSalt();
  const pwHash = await hashPassword(validated.data.password, salt);
  const now = utcNow();
  const result = await dbRun(
    env,
    'INSERT INTO sj_posts (category, industry, title, body, author_nick, ip_prefix, ip_hash, password_hash, password_salt, views, is_notice, is_hidden, is_seed, created_at, updated_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, 0, 0, 0, 0, ?, ?)',
    [validated.data.category, validated.data.industry, validated.data.title, validated.data.body, validated.data.nickname,
      ipPrefix(ip), hash, pwHash, salt, now, now],
  );
  const pid = Number(result.meta && result.meta.last_row_id ? result.meta.last_row_id : result.last_row_id);
  await recordRate(env, ckey, 'post');
  const inserted = await dbFirst(env, `${POST_AGG} WHERE p.id = ?`, [pid]);
  return json({ ok: true, post: postDetail(inserted), message: '글을 등록했어요.' }, 201);
}

async function verifyPostPassword(request, env, id) {
  const row = await dbFirst(env, 'SELECT * FROM sj_posts WHERE id = ?', [id]);
  if (!row) return jsonError(404, 'not_found', '글을 찾을 수 없어요.');
  const parsed = await readBody(request);
  if (!parsed.ok) return parsed.response;
  if (!(await passwordMatches(row, parsed.data.password))) {
    return jsonError(403, 'invalid_password', '비밀번호가 일치하지 않아요.');
  }
  return json({ ok: true, verified: true });
}

async function deleteRowsForPost(env, id) {
  await dbRun(env, "DELETE FROM sj_votes WHERE target_type = 'comment' AND target_id IN (SELECT id FROM sj_comments WHERE post_id = ?)", [id]);
  await dbRun(env, "DELETE FROM sj_reports WHERE target_type = 'comment' AND target_id IN (SELECT id FROM sj_comments WHERE post_id = ?)", [id]);
  await dbRun(env, "DELETE FROM sj_votes WHERE target_type = 'post' AND target_id = ?", [id]);
  await dbRun(env, "DELETE FROM sj_reports WHERE target_type = 'post' AND target_id = ?", [id]);
  await dbRun(env, 'DELETE FROM sj_comments WHERE post_id = ?', [id]);
  await dbRun(env, 'DELETE FROM sj_posts WHERE id = ?', [id]);
}

async function deleteOwnPost(request, env, id) {
  const row = await dbFirst(env, 'SELECT * FROM sj_posts WHERE id = ?', [id]);
  if (!row) return jsonError(404, 'not_found', '글을 찾을 수 없어요.');
  const parsed = await readBody(request);
  if (!parsed.ok) return parsed.response;
  if (!(await passwordMatches(row, parsed.data.password))) {
    return jsonError(403, 'invalid_password', '비밀번호가 일치하지 않아요.');
  }
  await deleteRowsForPost(env, id);
  return json({ ok: true, id, deleted: true, message: '글을 삭제했어요.' });
}

async function voteTarget(request, env, targetType, id) {
  const table = targetType === 'post' ? 'sj_posts' : 'sj_comments';
  const row = await dbFirst(env, `SELECT * FROM ${table} WHERE id = ?`, [id]);
  if (!row) return jsonError(404, 'not_found', targetType === 'post' ? '글을 찾을 수 없어요.' : '댓글을 찾을 수 없어요.');
  if (Number(row.is_hidden) === 1) return jsonError(404, 'hidden', '가려진 글에는 공감·비추천할 수 없어요.');
  const parsed = await readBody(request);
  if (!parsed.ok) return parsed.response;
  const body = parsed.data;
  const type = body.type === 'down' ? 'down' : body.type === 'up' ? 'up' : '';
  if (!type) return jsonError(400, 'validation', '공감 또는 비추천을 골라 주세요.');
  const value = type === 'up' ? 1 : -1;
  const voter = validVoter(body.voter);
  const ckey = await actorKey(request, voter);
  if (!(await checkRate(env, ckey, 'vote', 60, 600))) {
    return jsonError(429, 'rate_limited', '잠시 후 다시 시도해 주세요.');
  }
  const existing = await dbFirst(
    env, 'SELECT id, value FROM sj_votes WHERE target_type = ? AND target_id = ? AND voter_key = ?',
    [targetType, id, ckey],
  );
  let myVote = 0;
  const now = utcNow();
  if (!existing) {
    await dbRun(env, 'INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES (?, ?, ?, ?, ?, ?)',
      [targetType, id, ckey, value, now, now]);
    myVote = value;
  } else if (Number(existing.value) === value) {
    await dbRun(env, 'DELETE FROM sj_votes WHERE id = ?', [existing.id]);
    myVote = 0;
  } else {
    await dbRun(env, 'UPDATE sj_votes SET value = ?, updated_at = ? WHERE id = ?', [value, now, existing.id]);
    myVote = value;
  }
  await recordRate(env, ckey, 'vote');
  const counts = await dbFirst(
    env,
    'SELECT COALESCE(SUM(CASE WHEN value = 1 THEN 1 ELSE 0 END), 0) AS up, COALESCE(SUM(CASE WHEN value = -1 THEN 1 ELSE 0 END), 0) AS down FROM sj_votes WHERE target_type = ? AND target_id = ?',
    [targetType, id],
  );
  const up = Number(counts ? counts.up : 0);
  const down = Number(counts ? counts.down : 0);
  const out = { ok: true, targetType, targetId: id, upvotes: up, downvotes: down, myVote };
  if (targetType === 'post') out.isConcept = up >= CONCEPT_MIN_UP;
  return json(out);
}

async function reportTarget(request, env, targetType, id) {
  const table = targetType === 'post' ? 'sj_posts' : 'sj_comments';
  const row = await dbFirst(env, `SELECT * FROM ${table} WHERE id = ?`, [id]);
  if (!row) return jsonError(404, 'not_found', targetType === 'post' ? '글을 찾을 수 없어요.' : '댓글을 찾을 수 없어요.');
  if (Number(row.is_hidden) === 1) return jsonError(409, 'already_hidden', '이미 가려진 글·댓글이에요.');
  const parsed = await readBody(request);
  if (!parsed.ok) return parsed.response;
  const body = parsed.data;
  const reason = typeof body.reason === 'string' ? body.reason.trim() : '';
  if (!REPORT_REASON_KEYS.includes(reason)) return jsonError(400, 'validation', '신고 사유를 골라 주세요.');
  const detail = body.detail === undefined || body.detail === null || body.detail === '' ? '' : cleanLine(body.detail, 200, 0);
  if (detail === null) return jsonError(400, 'validation', '신고 설명은 200자 이하로 적어 주세요.');
  if (detail) {
    const banned = classifyText(detail);
    if (banned) return jsonError(400, banned, bannedMessage(banned));
  }
  const voter = validVoter(body.voter);
  const ckey = await actorKey(request, voter);
  if (!(await checkRate(env, ckey, 'report', 5, 600))) {
    return jsonError(429, 'rate_limited', '신고는 10분에 5건까지 할 수 있어요.');
  }
  const dup = await dbFirst(env, 'SELECT id FROM sj_reports WHERE target_type = ? AND target_id = ? AND reporter_key = ?', [targetType, id, ckey]);
  if (dup) return jsonError(409, 'already_reported', '이미 신고한 글이에요.');
  await dbRun(env, "INSERT INTO sj_reports (target_type, target_id, reporter_key, reason, detail, status, created_at) VALUES (?, ?, ?, ?, ?, 'open', ?)",
    [targetType, id, ckey, reason, detail, utcNow()]);
  await recordRate(env, ckey, 'report');
  const countRow = await dbFirst(env, "SELECT COUNT(*) AS n FROM sj_reports WHERE target_type = ? AND target_id = ? AND status = 'open'", [targetType, id]);
  const reportCount = Number(countRow ? countRow.n : 0);
  let autoBlinded = false;
  if (reportCount >= REPORT_BLIND_THRESHOLD) {
    await dbRun(env, `UPDATE ${table} SET is_hidden = 1, updated_at = ? WHERE id = ?`, [utcNow(), id]);
    autoBlinded = true;
  }
  return json({
    ok: true, targetType, targetId: id, reportCount, autoBlinded,
    message: autoBlinded ? '신고가 3회 누적되어 자동으로 가려졌어요.' : '신고가 접수됐어요. 검토 후 조치할게요.',
  }, 201);
}

// ───────────────────────────── 댓글 ─────────────────────────────

async function createComment(request, env, postId) {
  const post = await dbFirst(env, 'SELECT * FROM sj_posts WHERE id = ?', [postId]);
  if (!post) return jsonError(404, 'not_found', '글을 찾을 수 없어요.');
  if (Number(post.is_hidden) === 1) return jsonError(404, 'hidden', '가려진 글에는 댓글을 달 수 없어요.');
  const parsed = await readBody(request);
  if (!parsed.ok) return parsed.response;
  const body = parsed.data;
  if (typeof body.website === 'string' && body.website.trim()) {
    return jsonError(400, 'spam', bannedMessage('spam'));
  }
  const turnstileError = await checkTurnstile(request, env, body);
  if (turnstileError) return turnstileError;

  const validated = validateComment(body);
  if (validated.code !== 'ok') {
    return jsonError(400, validated.code, validated.message, { fields: { [validated.field || 'body']: validated.message } });
  }
  let parentId = null;
  if (body.parentId !== undefined && body.parentId !== null && body.parentId !== '') {
    const pid = Number(body.parentId);
    if (!Number.isInteger(pid) || pid <= 0) return jsonError(400, 'validation', '대댓글 대상이 올바르지 않아요.');
    const parent = await dbFirst(env, 'SELECT * FROM sj_comments WHERE id = ? AND post_id = ?', [pid, postId]);
    if (!parent) return jsonError(404, 'not_found', '대댓글을 달 댓글을 찾을 수 없어요.');
    if (Number(parent.is_hidden) === 1) return jsonError(400, 'validation', '가려진 댓글에는 답글을 달 수 없어요.');
    // 대댓글의 대댓글은 부모 댓글에 붙여 2단계 트리로 유지한다.
    parentId = parent.parent_id ? Number(parent.parent_id) : pid;
  }

  const ip = clientIp(request);
  const hash = await ipHash(ip);
  const blocked = await dbFirst(env, 'SELECT ip_hash FROM sj_blocks WHERE ip_hash = ?', [hash]);
  if (blocked) return jsonError(403, 'blocked', '이 네트워크에서는 댓글을 쓸 수 없어요.');

  const voter = validVoter(body.voter);
  const ckey = await actorKey(request, voter);
  if (!(await checkRate(env, ckey, 'comment', 10, 600))) {
    return jsonError(429, 'rate_limited', '댓글은 10분에 10개까지 쓸 수 있어요. 잠시 후 다시 시도해 주세요.');
  }
  const dup = await dbFirst(
    env, 'SELECT id FROM sj_comments WHERE ip_hash = ? AND body = ? AND created_at >= ?',
    [hash, validated.data.body, utcIsoBefore(300)],
  );
  if (dup) return jsonError(429, 'duplicate', '같은 댓글을 짧게 반복 등록할 수 없어요.');

  const salt = randomSalt();
  const pwHash = await hashPassword(validated.data.password, salt);
  const now = utcNow();
  const result = await dbRun(
    env,
    'INSERT INTO sj_comments (post_id, parent_id, body, author_nick, ip_prefix, ip_hash, password_hash, password_salt, is_hidden, is_seed, created_at, updated_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?, 0, 0, ?, ?)',
    [postId, parentId, validated.data.body, validated.data.nickname, ipPrefix(ip), hash, pwHash, salt, now, now],
  );
  const cid = Number(result.meta && result.meta.last_row_id ? result.meta.last_row_id : result.last_row_id);
  await recordRate(env, ckey, 'comment');
  const inserted = await dbFirst(env, `${COMMENT_AGG} WHERE c.id = ?`, [cid]);
  return json({ ok: true, comment: commentJson(inserted), message: '댓글을 등록했어요.' }, 201);
}

async function verifyCommentPassword(request, env, id) {
  const row = await dbFirst(env, 'SELECT * FROM sj_comments WHERE id = ?', [id]);
  if (!row) return jsonError(404, 'not_found', '댓글을 찾을 수 없어요.');
  const parsed = await readBody(request);
  if (!parsed.ok) return parsed.response;
  if (!(await passwordMatches(row, parsed.data.password))) {
    return jsonError(403, 'invalid_password', '비밀번호가 일치하지 않아요.');
  }
  return json({ ok: true, verified: true });
}

async function deleteOwnComment(request, env, id) {
  const row = await dbFirst(env, 'SELECT * FROM sj_comments WHERE id = ?', [id]);
  if (!row) return jsonError(404, 'not_found', '댓글을 찾을 수 없어요.');
  const parsed = await readBody(request);
  if (!parsed.ok) return parsed.response;
  if (!(await passwordMatches(row, parsed.data.password))) {
    return jsonError(403, 'invalid_password', '비밀번호가 일치하지 않아요.');
  }
  // 답글이 달린 댓글이면 답글까지 함께 삭제한다.
  const replies = await dbAll(env, 'SELECT id FROM sj_comments WHERE parent_id = ?', [id]);
  const ids = [id, ...replies.map((r) => Number(r.id))];
  for (const cid of ids) {
    await dbRun(env, "DELETE FROM sj_votes WHERE target_type = 'comment' AND target_id = ?", [cid]);
    await dbRun(env, "DELETE FROM sj_reports WHERE target_type = 'comment' AND target_id = ?", [cid]);
  }
  for (const cid of ids) await dbRun(env, 'DELETE FROM sj_comments WHERE id = ?', [cid]);
  return json({ ok: true, id, deletedIds: ids, deleted: true, message: replies.length ? '댓글과 답글을 삭제했어요.' : '댓글을 삭제했어요.' });
}

// ───────────────────────────── 관리자 인증 ─────────────────────────────

function b64urlEncodeBytes(bytes) {
  let binary = '';
  bytes.forEach((b) => { binary += String.fromCharCode(b); });
  return btoa(binary).replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/g, '');
}

function b64urlDecodeBytes(text) {
  const pad = text.length % 4 ? '='.repeat(4 - (text.length % 4)) : '';
  const binary = atob(text.replace(/-/g, '+').replace(/_/g, '/') + pad);
  const out = new Uint8Array(binary.length);
  for (let i = 0; i < binary.length; i += 1) out[i] = binary.charCodeAt(i);
  return out;
}

function constantTimeEqual(a, b) {
  if (!a || !b || a.length !== b.length) return false;
  let diff = 0;
  for (let i = 0; i < a.length; i += 1) diff |= a[i] ^ b[i];
  return diff === 0;
}

async function adminSessionKey(env) {
  const raw = new TextEncoder().encode(`${env.SAJANG_ADMIN_PASSWORD}|sajang-admin-session-v1`);
  return crypto.subtle.importKey('raw', raw, { name: 'HMAC', hash: 'SHA-256' }, false, ['sign']);
}

async function createAdminToken(env) {
  const now = Math.floor(Date.now() / 1000);
  const payload = b64urlEncodeBytes(new TextEncoder().encode(JSON.stringify({ v: 1, sub: 'admin', iat: now, exp: now + ADMIN_SESSION_TTL })));
  const sig = await crypto.subtle.sign('HMAC', await adminSessionKey(env), new TextEncoder().encode(payload));
  return `${payload}.${b64urlEncodeBytes(new Uint8Array(sig))}`;
}

async function verifyAdminToken(env, token) {
  if (typeof token !== 'string' || !token) return null;
  const parts = token.split('.');
  if (parts.length !== 2) return null;
  const [payload, sig] = parts;
  let given;
  try {
    given = b64urlDecodeBytes(sig);
  } catch (err) {
    return null;
  }
  const expected = new Uint8Array(await crypto.subtle.sign('HMAC', await adminSessionKey(env), new TextEncoder().encode(payload)));
  if (!constantTimeEqual(expected, given)) return null;
  try {
    const data = JSON.parse(new TextDecoder().decode(b64urlDecodeBytes(payload)));
    if (!data || data.sub !== 'admin') return null;
    if (!Number.isFinite(data.exp) || data.exp * 1000 <= Date.now()) return null;
    return data;
  } catch (err) {
    return null;
  }
}

function adminConfigured(env) {
  return typeof env.SAJANG_ADMIN_PASSWORD === 'string' && env.SAJANG_ADMIN_PASSWORD.length >= 8;
}

async function adminPasswordMatches(env, password) {
  if (!adminConfigured(env) || typeof password !== 'string' || !password) return false;
  const enc = new TextEncoder();
  const [a, b] = await Promise.all([
    crypto.subtle.digest('SHA-256', enc.encode(`admin-pass:${password}`)),
    crypto.subtle.digest('SHA-256', enc.encode(`admin-pass:${env.SAJANG_ADMIN_PASSWORD}`)),
  ]);
  return constantTimeEqual(new Uint8Array(a), new Uint8Array(b));
}

function parseCookies(header) {
  const out = {};
  if (!header) return out;
  header.split(';').forEach((part) => {
    const idx = part.indexOf('=');
    if (idx < 0) return;
    const key = part.slice(0, idx).trim();
    if (!key || key in out) return;
    out[key] = part.slice(idx + 1).trim();
  });
  return out;
}

function adminSetCookie(request, token, maxAge) {
  const url = new URL(request.url);
  const secure = url.protocol === 'https:' || request.headers.get('X-Forwarded-Proto') === 'https';
  const parts = [`${ADMIN_COOKIE}=${token}`, 'Path=/', 'HttpOnly', 'SameSite=Strict', `Max-Age=${maxAge}`];
  if (secure) parts.push('Secure');
  return parts.join('; ');
}

async function adminSession(request, env) {
  const token = parseCookies(request.headers.get('Cookie'))[ADMIN_COOKIE];
  return await verifyAdminToken(env, token);
}

async function adminLogin(request, env) {
  if (!adminConfigured(env)) {
    return jsonError(503, 'admin_not_configured', '관리자 비밀번호가 아직 설정되지 않았어요.');
  }
  const parsed = await readBody(request);
  if (!parsed.ok) return parsed.response;
  if (!(await adminPasswordMatches(env, parsed.data.password))) {
    return jsonError(401, 'invalid_credentials', '비밀번호가 올바르지 않아요.');
  }
  const token = await createAdminToken(env);
  return new Response(JSON.stringify({ ok: true, authenticated: true, expiresIn: ADMIN_SESSION_TTL }), {
    status: 200,
    headers: { ...JSON_HEADERS, 'Set-Cookie': adminSetCookie(request, token, ADMIN_SESSION_TTL) },
  });
}

function adminLogout(request) {
  return new Response(JSON.stringify({ ok: true, message: '로그아웃했어요.' }), {
    status: 200,
    headers: { ...JSON_HEADERS, 'Set-Cookie': adminSetCookie(request, '', 0) },
  });
}

// ───────────────────────────── 관리자 데이터 ─────────────────────────────

async function adminOverview(env) {
  const one = async (sql, params = []) => Number(((await dbFirst(env, sql, params)) || {}).n || 0);
  const totals = {
    posts: await one('SELECT COUNT(*) AS n FROM sj_posts WHERE is_hidden = 0'),
    comments: await one('SELECT COUNT(*) AS n FROM sj_comments WHERE is_hidden = 0'),
    views: await one('SELECT COALESCE(SUM(views), 0) AS n FROM sj_posts'),
    hiddenPosts: await one('SELECT COUNT(*) AS n FROM sj_posts WHERE is_hidden = 1'),
    hiddenComments: await one('SELECT COUNT(*) AS n FROM sj_comments WHERE is_hidden = 1'),
    openReports: await one("SELECT COUNT(*) AS n FROM sj_reports WHERE status = 'open'"),
    notices: await one('SELECT COUNT(*) AS n FROM sj_posts WHERE is_notice = 1 AND is_hidden = 0'),
    blockedIps: await one('SELECT COUNT(*) AS n FROM sj_blocks'),
  };

  const days = [];
  const baseMs = Date.now();
  for (let i = 13; i >= 0; i -= 1) days.push(kstDayKey(baseMs - i * 86400 * 1000));
  const sinceIso = new Date(baseMs - 14 * 86400 * 1000).toISOString();
  const dailyMap = {};
  days.forEach((d) => { dailyMap[d] = { day: d, posts: 0, comments: 0, views: 0 }; });

  const postRows = await dbAll(env, 'SELECT created_at FROM sj_posts WHERE created_at >= ? AND is_seed = 0', [sinceIso]);
  postRows.forEach((r) => { const d = kstDayKeyOf(r.created_at); if (dailyMap[d]) dailyMap[d].posts += 1; });
  const commentRows = await dbAll(env, 'SELECT created_at FROM sj_comments WHERE created_at >= ? AND is_seed = 0', [sinceIso]);
  commentRows.forEach((r) => { const d = kstDayKeyOf(r.created_at); if (dailyMap[d]) dailyMap[d].comments += 1; });
  const viewRows = await dbAll(env, 'SELECT day, views FROM sj_views_daily WHERE day >= ?', [days[0]]);
  viewRows.forEach((r) => { if (dailyMap[r.day]) dailyMap[r.day].views = Number(r.views || 0); });

  const topRows = await dbAll(
    env,
    `${POST_AGG} WHERE p.is_hidden = 0 ORDER BY p.views DESC, p.id DESC LIMIT 5`,
  );
  return {
    totals,
    daily: days.map((d) => dailyMap[d]),
    topPosts: topRows.map((r) => ({
      id: Number(r.id), title: r.title, views: Number(r.views || 0), upvotes: Number(r.upvotes || 0), commentCount: Number(r.comment_count || 0),
    })),
  };
}

function adminPostJson(row) {
  return {
    id: Number(row.id),
    category: row.category,
    categoryLabel: categoryLabel(row.category),
    industry: row.industry,
    industryLabel: industryLabel(row.industry),
    title: row.title,
    excerpt: makeExcerpt(row.body, 80),
    authorNick: row.author_nick || 'ㅇㅇ',
    ipPrefix: row.ip_prefix || '',
    ipHash: row.ip_hash || '',
    views: Number(row.views || 0),
    upvotes: Number(row.upvotes || 0),
    downvotes: Number(row.downvotes || 0),
    commentCount: Number(row.comment_count || 0),
    reportCount: Number(row.open_report_count || 0),
    isNotice: Number(row.is_notice) === 1,
    isHidden: Number(row.is_hidden) === 1,
    isSeed: Number(row.is_seed) === 1,
    createdAt: row.created_at,
  };
}

async function adminPosts(env, url) {
  const status = (url.searchParams.get('status') || 'all').trim();
  const q = normalizeQuery(url.searchParams.get('q') || '');
  const where = [];
  const params = [];
  if (status === 'hidden') where.push('p.is_hidden = 1');
  else if (status === 'notice') where.push('p.is_notice = 1 AND p.is_hidden = 0');
  else if (status === 'seed') where.push('p.is_seed = 1');
  if (q) {
    const like = `%${likeEscape(q)}%`;
    where.push("(p.title LIKE ? ESCAPE '\\' OR p.body LIKE ? ESCAPE '\\')");
    params.push(like, like);
  }
  const whereSql = where.length ? ` WHERE ${where.join(' AND ')}` : '';
  const rows = await dbAll(
    env,
    `SELECT p.*,
       (SELECT COUNT(*) FROM sj_votes v WHERE v.target_type = 'post' AND v.target_id = p.id AND v.value = 1) AS upvotes,
       (SELECT COUNT(*) FROM sj_votes v WHERE v.target_type = 'post' AND v.target_id = p.id AND v.value = -1) AS downvotes,
       (SELECT COUNT(*) FROM sj_comments c WHERE c.post_id = p.id AND c.is_hidden = 0) AS comment_count,
       (SELECT COUNT(*) FROM sj_reports r WHERE r.target_type = 'post' AND r.target_id = p.id AND r.status = 'open') AS open_report_count
     FROM sj_posts p${whereSql} ORDER BY p.created_at DESC, p.id DESC LIMIT 120`,
    params,
  );
  return json({ ok: true, posts: rows.map(adminPostJson) });
}

async function adminComments(env, url) {
  const status = (url.searchParams.get('status') || 'all').trim();
  const where = status === 'hidden' ? ' WHERE c.is_hidden = 1' : '';
  const rows = await dbAll(
    env,
    `SELECT c.*, p.title AS post_title,
       (SELECT COUNT(*) FROM sj_votes v WHERE v.target_type = 'comment' AND v.target_id = c.id AND v.value = 1) AS upvotes,
       (SELECT COUNT(*) FROM sj_votes v WHERE v.target_type = 'comment' AND v.target_id = c.id AND v.value = -1) AS downvotes,
       (SELECT COUNT(*) FROM sj_reports r WHERE r.target_type = 'comment' AND r.target_id = c.id AND r.status = 'open') AS open_report_count
     FROM sj_comments c LEFT JOIN sj_posts p ON p.id = c.post_id${where} ORDER BY c.created_at DESC, c.id DESC LIMIT 120`,
  );
  return json({
    ok: true,
    comments: rows.map((row) => ({
      id: Number(row.id),
      postId: Number(row.post_id),
      parentId: row.parent_id === null ? null : Number(row.parent_id),
      postTitle: row.post_title || '',
      body: row.body,
      authorNick: row.author_nick || 'ㅇㅇ',
      ipPrefix: row.ip_prefix || '',
      ipHash: row.ip_hash || '',
      upvotes: Number(row.upvotes || 0),
      downvotes: Number(row.downvotes || 0),
      reportCount: Number(row.open_report_count || 0),
      isHidden: Number(row.is_hidden) === 1,
      isSeed: Number(row.is_seed) === 1,
      createdAt: row.created_at,
    })),
  });
}

async function adminReports(env, url) {
  const status = (url.searchParams.get('status') || 'open').trim();
  const where = status === 'all' ? '' : " WHERE r.status = 'open'";
  const rows = await dbAll(env, `SELECT r.* FROM sj_reports r${where} ORDER BY r.created_at DESC, r.id DESC LIMIT 120`);
  const out = [];
  for (const r of rows) {
    let preview = '';
    let targetHidden = false;
    let authorNick = '';
    let ipPrefix = '';
    let ipHash = '';
    let reportCount = 0;
    if (r.target_type === 'post') {
      const t = await dbFirst(env, 'SELECT title, is_hidden, author_nick, ip_prefix, ip_hash FROM sj_posts WHERE id = ?', [r.target_id]);
      if (t) {
        preview = t.title; targetHidden = Number(t.is_hidden) === 1; authorNick = t.author_nick || '';
        ipPrefix = t.ip_prefix || ''; ipHash = t.ip_hash || '';
      }
    } else {
      const t = await dbFirst(env, 'SELECT body, is_hidden, author_nick, ip_prefix, ip_hash, post_id FROM sj_comments WHERE id = ?', [r.target_id]);
      if (t) {
        preview = makeExcerpt(t.body, 60); targetHidden = Number(t.is_hidden) === 1; authorNick = t.author_nick || '';
        ipPrefix = t.ip_prefix || ''; ipHash = t.ip_hash || '';
      }
    }
    const cnt = await dbFirst(env, "SELECT COUNT(*) AS n FROM sj_reports WHERE target_type = ? AND target_id = ? AND status = 'open'", [r.target_type, r.target_id]);
    reportCount = Number(cnt ? cnt.n : 0);
    out.push({
      id: Number(r.id), targetType: r.target_type, targetId: Number(r.target_id), reason: r.reason,
      reasonLabel: REPORT_REASONS[r.reason] || r.reason, detail: r.detail || '', status: r.status,
      createdAt: r.created_at, preview, targetHidden, authorNick, ipPrefix, ipHash, targetReportCount: reportCount,
    });
  }
  return json({ ok: true, reports: out });
}

async function adminBlocks(env) {
  const rows = await dbAll(env, 'SELECT * FROM sj_blocks ORDER BY created_at DESC LIMIT 200');
  return json({ ok: true, blocks: rows.map((r) => ({ ipHash: r.ip_hash, ipPrefix: r.ip_prefix || '', reason: r.reason || '', createdAt: r.created_at })) });
}

async function setPostFlag(env, id, action) {
  const row = await dbFirst(env, 'SELECT id FROM sj_posts WHERE id = ?', [id]);
  if (!row) return jsonError(404, 'not_found', '글을 찾을 수 없어요.');
  const now = utcNow();
  if (action === 'hide') {
    await dbRun(env, 'UPDATE sj_posts SET is_hidden = 1, updated_at = ? WHERE id = ?', [now, id]);
    return json({ ok: true, id, isHidden: true, message: '글을 가렸어요.' });
  }
  if (action === 'restore') {
    await dbRun(env, 'UPDATE sj_posts SET is_hidden = 0, updated_at = ? WHERE id = ?', [now, id]);
    await dbRun(env, "UPDATE sj_reports SET status = 'resolved' WHERE target_type = 'post' AND target_id = ? AND status = 'open'", [id]);
    return json({ ok: true, id, isHidden: false, message: '글을 다시 공개했어요.' });
  }
  if (action === 'pin') {
    await dbRun(env, 'UPDATE sj_posts SET is_notice = 1, updated_at = ? WHERE id = ?', [now, id]);
    return json({ ok: true, id, isNotice: true, message: '공지로 고정했어요.' });
  }
  if (action === 'unpin') {
    await dbRun(env, 'UPDATE sj_posts SET is_notice = 0, updated_at = ? WHERE id = ?', [now, id]);
    return json({ ok: true, id, isNotice: false, message: '공지 고정을 풀었어요.' });
  }
  return jsonError(400, 'invalid_action', '알 수 없는 동작이에요.');
}

async function deleteAdminPost(env, id) {
  const row = await dbFirst(env, 'SELECT id FROM sj_posts WHERE id = ?', [id]);
  if (!row) return jsonError(404, 'not_found', '글을 찾을 수 없어요.');
  await deleteRowsForPost(env, id);
  return json({ ok: true, id, deleted: true, message: '글을 삭제했어요.' });
}

async function setCommentHidden(env, id, hidden) {
  const row = await dbFirst(env, 'SELECT id FROM sj_comments WHERE id = ?', [id]);
  if (!row) return jsonError(404, 'not_found', '댓글을 찾을 수 없어요.');
  await dbRun(env, 'UPDATE sj_comments SET is_hidden = ?, updated_at = ? WHERE id = ?', [hidden ? 1 : 0, utcNow(), id]);
  if (!hidden) {
    await dbRun(env, "UPDATE sj_reports SET status = 'resolved' WHERE target_type = 'comment' AND target_id = ? AND status = 'open'", [id]);
  }
  return json({ ok: true, id, isHidden: hidden, message: hidden ? '댓글을 가렸어요.' : '댓글을 다시 공개했어요.' });
}

async function deleteAdminComment(env, id) {
  const row = await dbFirst(env, 'SELECT id FROM sj_comments WHERE id = ?', [id]);
  if (!row) return jsonError(404, 'not_found', '댓글을 찾을 수 없어요.');
  await dbRun(env, "DELETE FROM sj_votes WHERE target_type = 'comment' AND target_id = ?", [id]);
  await dbRun(env, "DELETE FROM sj_reports WHERE target_type = 'comment' AND target_id = ?", [id]);
  await dbRun(env, 'DELETE FROM sj_comments WHERE id = ?', [id]);
  return json({ ok: true, id, deleted: true, message: '댓글을 삭제했어요.' });
}

async function resolveReport(env, id, mode) {
  const row = await dbFirst(env, 'SELECT * FROM sj_reports WHERE id = ?', [id]);
  if (!row) return jsonError(404, 'not_found', '신고를 찾을 수 없어요.');
  const now = utcNow();
  await dbRun(env, "UPDATE sj_reports SET status = 'resolved' WHERE id = ?", [id]);
  if (mode === 'dismiss') {
    // 신고 기각: 남은 미처리 신고가 없으면 가려진 콘텐츠를 다시 공개한다.
    const remain = await dbFirst(env, "SELECT COUNT(*) AS n FROM sj_reports WHERE target_type = ? AND target_id = ? AND status = 'open'", [row.target_type, row.target_id]);
    if (Number(remain ? remain.n : 0) === 0) {
      const table = row.target_type === 'post' ? 'sj_posts' : 'sj_comments';
      await dbRun(env, `UPDATE ${table} SET is_hidden = 0, updated_at = ? WHERE id = ?`, [now, row.target_id]);
    }
    return json({ ok: true, id, status: 'resolved', dismissed: true, message: '신고를 기각했어요.' });
  }
  return json({ ok: true, id, status: 'resolved', dismissed: false, message: '신고를 처리 완료했어요.' });
}

async function addBlock(request, env) {
  const parsed = await readBody(request);
  if (!parsed.ok) return parsed.response;
  const body = parsed.data;
  let targetHash = typeof body.ipHash === 'string' ? body.ipHash.trim().toLowerCase() : '';
  let prefix = typeof body.ipPrefix === 'string' ? body.ipPrefix.trim().slice(0, 32) : '';
  if (!targetHash && (body.postId || body.commentId)) {
    const row = body.postId
      ? await dbFirst(env, 'SELECT ip_hash, ip_prefix FROM sj_posts WHERE id = ?', [Number(body.postId)])
      : await dbFirst(env, 'SELECT ip_hash, ip_prefix FROM sj_comments WHERE id = ?', [Number(body.commentId)]);
    if (row) {
      targetHash = (row.ip_hash || '').toLowerCase();
      prefix = row.ip_prefix || prefix;
    }
  }
  if (!/^[a-f0-9]{6,64}$/.test(targetHash)) return jsonError(400, 'validation', '차단할 IP 해시가 필요해요.');
  const reason = typeof body.reason === 'string' ? body.reason.trim().slice(0, 120) : '';
  await dbRun(env, 'INSERT INTO sj_blocks (ip_hash, ip_prefix, reason, created_at) VALUES (?, ?, ?, ?) ON CONFLICT(ip_hash) DO UPDATE SET reason = excluded.reason',
    [targetHash, prefix, reason, utcNow()]);
  return json({ ok: true, ipHash: targetHash, message: 'IP 해시를 차단했어요.' }, 201);
}

async function removeBlock(env, hash) {
  const h = String(hash || '').toLowerCase();
  if (!/^[a-f0-9]{6,64}$/.test(h)) return jsonError(400, 'validation', '올바른 IP 해시가 아니에요.');
  await dbRun(env, 'DELETE FROM sj_blocks WHERE ip_hash = ?', [h]);
  return json({ ok: true, ipHash: h, message: '차단을 해제했어요.' });
}

async function handleAdmin(request, env, url, path, method) {
  if (method === 'POST' && path === '/api/admin/login') return await adminLogin(request, env);
  if (method === 'POST' && path === '/api/admin/logout') return adminLogout(request);

  if (!adminConfigured(env)) {
    return jsonError(503, 'admin_not_configured', '관리자 비밀번호가 아직 설정되지 않았어요.');
  }
  const session = await adminSession(request, env);
  if (!session) return jsonError(401, 'unauthorized', '관리자 로그인이 필요해요.');

  if (method === 'GET' && path === '/api/admin/me') {
    return json({ ok: true, authenticated: true, expiresAt: new Date(session.exp * 1000).toISOString() });
  }
  if (method === 'GET' && path === '/api/admin/overview') {
    return json({ ok: true, stats: await adminOverview(env) });
  }
  if (method === 'GET' && path === '/api/admin/posts') return await adminPosts(env, url);
  if (method === 'GET' && path === '/api/admin/comments') return await adminComments(env, url);
  if (method === 'GET' && path === '/api/admin/reports') return await adminReports(env, url);
  if (method === 'GET' && path === '/api/admin/blocks') return await adminBlocks(env);
  if (method === 'POST' && path === '/api/admin/blocks') return await addBlock(request, env);

  let m = path.match(/^\/api\/admin\/blocks\/([a-f0-9]{6,64})$/i);
  if (m && method === 'DELETE') return await removeBlock(env, m[1]);

  m = path.match(/^\/api\/admin\/posts\/(\d+)\/(hide|restore|pin|unpin)$/);
  if (m && method === 'POST') return await setPostFlag(env, Number(m[1]), m[2]);
  m = path.match(/^\/api\/admin\/posts\/(\d+)$/);
  if (m && method === 'DELETE') return await deleteAdminPost(env, Number(m[1]));

  m = path.match(/^\/api\/admin\/comments\/(\d+)\/(hide|restore)$/);
  if (m && method === 'POST') return await setCommentHidden(env, Number(m[1]), m[2] === 'hide');
  m = path.match(/^\/api\/admin\/comments\/(\d+)$/);
  if (m && method === 'DELETE') return await deleteAdminComment(env, Number(m[1]));

  m = path.match(/^\/api\/admin\/reports\/(\d+)\/(resolve|dismiss)$/);
  if (m && method === 'POST') return await resolveReport(env, Number(m[1]), m[2]);

  return jsonError(404, 'not_found', '없는 관리자 API 주소예요.');
}

// ───────────────────────────── 공개 GET 라우터 ─────────────────────────────

async function siteStats(env) {
  const one = async (sql) => Number(((await dbFirst(env, sql)) || {}).n || 0);
  return {
    posts: await one('SELECT COUNT(*) AS n FROM sj_posts WHERE is_hidden = 0'),
    comments: await one('SELECT COUNT(*) AS n FROM sj_comments WHERE is_hidden = 0'),
    todayPosts: await one('SELECT COUNT(*) AS n FROM sj_posts WHERE is_hidden = 0 AND created_at >= ?') || 0,
  };
}

async function handleGet(request, env, url, path) {
  if (path === '/api/health') {
    const row = await dbFirst(env, 'SELECT COUNT(*) AS n FROM sj_posts');
    return json({ ok: true, db: row ? 'ok' : 'error', runtime: 'cloudflare-pages-functions' });
  }
  if (path === '/api/config') {
    const todayStart = `${kstDayKey()}T00:00:00+09:00`;
    const todayIso = new Date(todayStart).toISOString();
    const one = async (sql, params = []) => Number(((await dbFirst(env, sql, params)) || {}).n || 0);
    return json({
      ok: true,
      siteUrl: SITE_URL,
      siteName: SITE_NAME,
      adsense: { client: ADSENSE_CLIENT, enabled: ADSENSE_ENABLED, slots: ADSENSE_SLOTS },
      turnstileEnabled: Boolean(env.TURNSTILE_SECRET_KEY),
      turnstileSiteKey: env.TURNSTILE_SITE_KEY || '',
      turnstileTestMode: Boolean(env.TURNSTILE_TEST_MODE) && env.TURNSTILE_TEST_MODE !== '0' && env.TURNSTILE_TEST_MODE !== 'false',
      categories: CATEGORY_KEYS.map((key) => ({ key, emoji: CATEGORIES[key].emoji, label: CATEGORIES[key].label })),
      industries: INDUSTRY_KEYS.map((key) => ({ key, label: INDUSTRIES[key] })),
      reportReasons: REPORT_REASON_KEYS.map((key) => ({ key, label: REPORT_REASONS[key] })),
      limits: {
        titleMax: TITLE_MAX, titleMin: TITLE_MIN, bodyMax: BODY_MAX, bodyMin: BODY_MIN,
        commentMax: COMMENT_MAX, nickMax: NICK_MAX, pageSize: PAGE_SIZE,
        conceptMinUp: CONCEPT_MIN_UP, bestWindowHours: BEST_WINDOW_HOURS, reportBlindThreshold: REPORT_BLIND_THRESHOLD,
      },
      stats: {
        posts: await one('SELECT COUNT(*) AS n FROM sj_posts WHERE is_hidden = 0'),
        comments: await one('SELECT COUNT(*) AS n FROM sj_comments WHERE is_hidden = 0'),
        todayPosts: await one('SELECT COUNT(*) AS n FROM sj_posts WHERE is_hidden = 0 AND created_at >= ?', [todayIso]),
      },
    });
  }
  if (path === '/api/posts') return await listPosts(env, url);

  let m = path.match(/^\/api\/posts\/(\d+)\/comments$/);
  if (m) {
    const postId = Number(m[1]);
    const post = await dbFirst(env, 'SELECT id, is_hidden FROM sj_posts WHERE id = ?', [postId]);
    if (!post) return jsonError(404, 'not_found', '글을 찾을 수 없어요.');
    const rows = await dbAll(env, `${COMMENT_AGG} WHERE c.post_id = ? ORDER BY c.created_at ASC, c.id ASC LIMIT 500`, [postId]);
    return json({ ok: true, postId, comments: rows.map(commentJson) });
  }
  m = path.match(/^\/api\/posts\/(\d+)$/);
  if (m) return await getPostDetail(env, Number(m[1]));

  return jsonError(404, 'not_found', '없는 API 주소예요.');
}

// ───────────────────────────── 엔트리 ─────────────────────────────

export async function onRequest(context) {
  const { request, env } = context;
  const url = new URL(request.url);
  const rawPath = url.pathname.replace(/\/+$/, '') || '/';
  const path = rawPath;
  const method = request.method.toUpperCase();

  if (!env.DB) {
    return jsonError(500, 'db_not_configured', 'D1 데이터베이스 연결이 아직 설정되지 않았어요.');
  }
  try {
    if (method === 'OPTIONS') {
      return new Response(null, {
        status: 204,
        headers: { 'Access-Control-Allow-Methods': 'GET,POST,DELETE,OPTIONS', 'Access-Control-Allow-Headers': 'Content-Type,X-Voter-Id' },
      });
    }
    if (path === '/api/admin' || path.startsWith('/api/admin/')) {
      return await handleAdmin(request, env, url, path, method);
    }
    if (method === 'GET') return await handleGet(request, env, url, path);
    if (method === 'POST' && path === '/api/posts') return await createPost(request, env);

    let m = path.match(/^\/api\/posts\/(\d+)\/comments$/);
    if (m && method === 'POST') return await createComment(request, env, Number(m[1]));

    m = path.match(/^\/api\/posts\/(\d+)\/(verify|delete|vote|report)$/);
    if (m && method === 'POST') {
      const id = Number(m[1]);
      if (m[2] === 'verify') return await verifyPostPassword(request, env, id);
      if (m[2] === 'delete') return await deleteOwnPost(request, env, id);
      if (m[2] === 'vote') return await voteTarget(request, env, 'post', id);
      return await reportTarget(request, env, 'post', id);
    }

    m = path.match(/^\/api\/comments\/(\d+)\/(verify|delete|vote|report)$/);
    if (m && method === 'POST') {
      const id = Number(m[1]);
      if (m[2] === 'verify') return await verifyCommentPassword(request, env, id);
      if (m[2] === 'delete') return await deleteOwnComment(request, env, id);
      if (m[2] === 'vote') return await voteTarget(request, env, 'comment', id);
      return await reportTarget(request, env, 'comment', id);
    }

    return jsonError(404, 'not_found', '없는 API 주소예요.');
  } catch (err) {
    console.error('sajang-talk api error', err && err.stack ? err.stack : err);
    return jsonError(500, 'server_error', '서버에서 문제가 생겼어요. 잠시 후 다시 시도해 주세요.');
  }
}

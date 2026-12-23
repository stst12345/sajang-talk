#!/usr/bin/env python3
"""🏪 사장톡 (sajang.1yeol.com) — 로컬 D1(SQLite) 에뮬레이션 + API 서버.

Cloudflare Pages Functions(`functions/api/[[path]].js`)와 같은 엔드포인트·응답 계약을
로컬 SQLite에서 그대로 구현한다. 테스트는 이 서버를 띄워 HTTP로 검증한다.

실행:
    python3 local_server.py --port 8795 --fresh
"""
from __future__ import annotations

import argparse
import base64
import hashlib
import hmac
import json
import mimetypes
import os
import pathlib
import re
import sqlite3
import time
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

ROOT = pathlib.Path(__file__).resolve().parent
PUBLIC = ROOT / "public"
DEFAULT_DB = ROOT / "local.db"
SCHEMA_SQL = (ROOT / "schema.sql").read_text(encoding="utf-8")
SEED_SQL = (ROOT / "seed.sql").read_text(encoding="utf-8")

SITE_URL = "https://sajang.1yeol.com"
SITE_NAME = "사장톡"
ADSENSE_CLIENT = "ca-pub-3132562341790872"
ADSENSE_SLOTS = {"top": "__AD_TOP__", "mid": "__AD_MID__", "bottom": "__AD_BOTTOM__"}
ADSENSE_ENABLED = True

CATEGORIES = {
    "vent": {"emoji": "😤", "label": "오늘 장사 한탄"},
    "money": {"emoji": "💰", "label": "매출·정산·수수료"},
    "tax": {"emoji": "📋", "label": "세무·대출·지원금"},
    "staff": {"emoji": "🙋", "label": "알바·손님·진상"},
    "free": {"emoji": "☕", "label": "자유·노하우"},
}
CATEGORY_KEYS = list(CATEGORIES.keys())
INDUSTRIES = {
    "food": "음식점", "cafe": "카페", "delivery": "배달", "retail": "소매",
    "beauty": "미용·뷰티", "service": "서비스", "etc": "기타",
}
INDUSTRY_KEYS = list(INDUSTRIES.keys())
REPORT_REASONS = {"spam": "광고·스팸", "abuse": "욕설·비방", "sexual": "음란·성적", "illegal": "불법·사기", "other": "기타"}
REPORT_REASON_KEYS = list(REPORT_REASONS.keys())
REPORT_BLIND_THRESHOLD = 3
CONCEPT_MIN_UP = 5
BEST_WINDOW_HOURS = 48
PAGE_SIZE = 20
SEARCH_MAX_LEN = 40
TITLE_MAX, TITLE_MIN = 60, 2
BODY_MAX, BODY_MIN = 3000, 10
COMMENT_MAX = 500
NICK_MAX = 12
RESERVED_NICKS = ["사장톡지기", "관리자", "운영자", "admin", "사장톡"]
PASSWORD_RE = re.compile(r"^\d{4}$")
VOTER_RE = re.compile(r"^[A-Za-z0-9_-]{8,64}$")
ADMIN_COOKIE = "sj_admin"
ADMIN_SESSION_TTL = 60 * 60 * 12
KST = timezone(timedelta(hours=9))

BAD_WORDS = [
    "무직자대출", "신용불량자대출", "당일대출", "선불수수료", "무담보대출", "소액결제현금화",
    "휴대폰소액결제", "상품권현금화", "리볼빙현금화", "저신용대출", "일수대출",
    "토토사이트", "토토", "바카라", "카지노", "먹튀", "스포츠토토", "온라인카지노", "슬롯머신",
    "성인광고", "출장안마", "키스방", "룸싸롱", "조건만남", "비아그라", "오피사이트", "오피가이드",
    "텔레그램", "카톡문의", "카카오톡문의", "오픈채팅", "수익보장", "재택알바",
    "시발", "씨발", "병신", "개새끼",
]
BAD_PATTERNS = [
    re.compile(r"t\.me/", re.I),
    re.compile(r"telegram\.me/", re.I),
    re.compile(r"open\.kakao\.com", re.I),
    re.compile(r"kakaoopen", re.I),
    re.compile(r"bit\.ly/|tinyurl\.com|goo\.gl/|cutt\.ly/|linktr\.ee/", re.I),
    re.compile(r"(카톡|카카오톡|텔레그램|오픈채팅|위챗|라인)\s*(문의|주소|아이디|추가|입장)", re.I),
    re.compile(r"(010|011|016|017|018|019)[-\s.]?\d{3,4}[-\s.]?\d{4}"),
    re.compile(r"(\S)\1{14,}"),
]

POST_AGG = """
SELECT p.*,
  (SELECT COUNT(*) FROM sj_votes v WHERE v.target_type = 'post' AND v.target_id = p.id AND v.value = 1) AS upvotes,
  (SELECT COUNT(*) FROM sj_votes v WHERE v.target_type = 'post' AND v.target_id = p.id AND v.value = -1) AS downvotes,
  (SELECT COUNT(*) FROM sj_comments c WHERE c.post_id = p.id AND c.is_hidden = 0) AS comment_count
FROM sj_posts p
"""
COMMENT_AGG = """
SELECT c.*,
  (SELECT COUNT(*) FROM sj_votes v WHERE v.target_type = 'comment' AND v.target_id = c.id AND v.value = 1) AS upvotes,
  (SELECT COUNT(*) FROM sj_votes v WHERE v.target_type = 'comment' AND v.target_id = c.id AND v.value = -1) AS downvotes
FROM sj_comments c
"""


# ───────────────────────────── 순수 함수 (JS와 동일 계약) ─────────────────────────────

def utc_iso(ms: int) -> str:
    dt = datetime.fromtimestamp(ms / 1000, tz=timezone.utc)
    return dt.strftime("%Y-%m-%dT%H:%M:%S.") + f"{dt.microsecond // 1000:03d}Z"


def utc_now(now_ms: int) -> str:
    return utc_iso(now_ms)


def utc_iso_before(now_ms: int, seconds: int) -> str:
    return utc_iso(now_ms - seconds * 1000)


def kst_day_key(ms: int) -> str:
    return datetime.fromtimestamp(ms / 1000, tz=timezone.utc).astimezone(KST).strftime("%Y-%m-%d")


def kst_day_key_of(iso: str) -> str:
    try:
        dt = datetime.fromisoformat(iso.replace("Z", "+00:00"))
    except Exception:
        return ""
    return dt.astimezone(KST).strftime("%Y-%m-%d")


def round1(value: float) -> float:
    return int(value * 10 + 0.5) / 10 if value >= 0 else -int(-value * 10 + 0.5) / 10


def hot_score(up: int, down: int, comments: int, views: int) -> float:
    return up * 8 + comments * 4 + min(views, 2000) * 0.05 - down * 4


def category_label(key: str) -> str:
    c = CATEGORIES.get(key)
    return f"{c['emoji']} {c['label']}" if c else key


def category_emoji(key: str) -> str:
    c = CATEGORIES.get(key)
    return c["emoji"] if c else "💬"


def industry_label(key: str) -> str:
    return INDUSTRIES.get(key, key)


def author_display(nick: str, prefix: str) -> str:
    n = nick or "ㅇㅇ"
    return f"{n}({prefix})" if prefix else n


def make_excerpt(body: str, max_len: int = 70) -> str:
    flat = re.sub(r"\s+", " ", str(body or "")).strip()
    if len(flat) <= max_len:
        return flat
    return flat[:max_len].rstrip() + "…"


def clean_line(value, max_len: int, min_len: int = 0):
    if not isinstance(value, str):
        return None
    text = re.sub(r"\s+", " ", value).strip()
    if len(text) < min_len or len(text) > max_len:
        return None
    return text


def clean_memo(value, max_len: int, min_len: int = 0):
    if not isinstance(value, str):
        return None
    text = value.replace("\r\n", "\n").replace("\r", "\n")
    text = "\n".join(re.sub(r"[ \t]+", " ", line).strip() for line in text.split("\n"))
    text = re.sub(r"\n{3,}", "\n\n", text).strip()
    if len(text) < min_len or len(text) > max_len:
        return None
    return text


def classify_text(*values):
    joined = "\n".join(v for v in values if isinstance(v, str) and v).lower()
    if not joined:
        return None
    if any(w.lower() in joined for w in BAD_WORDS):
        return "banned_word"
    if any(p.search(joined) for p in BAD_PATTERNS):
        return "spam"
    if len(re.findall(r"https?://\S+", joined)) >= 4:
        return "spam"
    return None


def banned_message(code: str) -> str:
    if code == "banned_word":
        return "광고·불법 금융·도박·성인·욕설 표현은 등록할 수 없어요."
    return "도배·스팸(반복 문자·연락처·단축 링크)으로 보여 등록할 수 없어요."


def valid_voter(value):
    if isinstance(value, str) and VOTER_RE.match(value.strip()):
        return value.strip()
    return None


def ip_prefix(ip: str) -> str:
    if not ip:
        return ""
    if ":" in ip:
        parts = [p for p in ip.split(":") if p != ""]
        return ":".join(parts[:2]).lower()
    parts = ip.split(".")
    return f"{parts[0]}.{parts[1]}" if len(parts) >= 2 else ip


def sha256_hex(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def ip_hash(ip: str) -> str:
    return sha256_hex(f"sajang-talk:{ip}")[:32]


def actor_key(ip: str, voter) -> str:
    v = voter if isinstance(voter, str) and voter else "-"
    return sha256_hex(f"{ip}|{v}")[:32]


def hash_password(password: str, salt: str) -> str:
    return sha256_hex(f"{salt}:{password}")


def validate_post(body: dict) -> dict:
    category = body.get("category").strip() if isinstance(body.get("category"), str) else ""
    if category not in CATEGORY_KEYS:
        return {"code": "validation", "field": "category", "message": "말머리를 골라 주세요."}
    industry = body.get("industry").strip() if isinstance(body.get("industry"), str) else ""
    if industry not in INDUSTRY_KEYS:
        return {"code": "validation", "field": "industry", "message": "업종을 골라 주세요."}
    title = clean_line(body.get("title"), TITLE_MAX, TITLE_MIN)
    if title is None:
        return {"code": "validation", "field": "title", "message": f"제목은 {TITLE_MIN}~{TITLE_MAX}자로 적어 주세요."}
    text = clean_memo(body.get("body"), BODY_MAX, BODY_MIN)
    if text is None:
        return {"code": "validation", "field": "body", "message": f"본문은 {BODY_MIN}~{BODY_MAX:,}자로 적어 주세요."}
    raw_nick = body.get("nickname")
    if raw_nick is None or str(raw_nick).strip() == "":
        nick = "ㅇㅇ"
    else:
        nick = clean_line(raw_nick, NICK_MAX, 1)
    if nick is None:
        return {"code": "validation", "field": "nickname", "message": f"닉네임은 1~{NICK_MAX}자로 적어 주세요."}
    if nick.lower() in [n.lower() for n in RESERVED_NICKS]:
        return {"code": "validation", "field": "nickname", "message": "사용할 수 없는 닉네임이에요."}
    password = body.get("password").strip() if isinstance(body.get("password"), str) else ""
    if not PASSWORD_RE.match(password):
        return {"code": "validation", "field": "password", "message": "숫자 4자리 비밀번호를 입력해 주세요."}
    banned = classify_text(title, text, nick)
    if banned:
        return {"code": banned, "field": "body", "message": banned_message(banned)}
    return {"code": "ok", "data": {"category": category, "industry": industry, "title": title, "body": text, "nickname": nick, "password": password}}


def validate_comment(body: dict) -> dict:
    text = clean_memo(body.get("body"), COMMENT_MAX, 1)
    if text is None:
        return {"code": "validation", "field": "body", "message": f"댓글은 1~{COMMENT_MAX}자로 적어 주세요."}
    raw_nick = body.get("nickname")
    if raw_nick is None or str(raw_nick).strip() == "":
        nick = "ㅇㅇ"
    else:
        nick = clean_line(raw_nick, NICK_MAX, 1)
    if nick is None:
        return {"code": "validation", "field": "nickname", "message": f"닉네임은 1~{NICK_MAX}자로 적어 주세요."}
    if nick.lower() in [n.lower() for n in RESERVED_NICKS]:
        return {"code": "validation", "field": "nickname", "message": "사용할 수 없는 닉네임이에요."}
    password = body.get("password").strip() if isinstance(body.get("password"), str) else ""
    if not PASSWORD_RE.match(password):
        return {"code": "validation", "field": "password", "message": "숫자 4자리 비밀번호를 입력해 주세요."}
    banned = classify_text(text, nick)
    if banned:
        return {"code": banned, "field": "body", "message": banned_message(banned)}
    return {"code": "ok", "data": {"body": text, "nickname": nick, "password": password}}


def like_escape(text: str) -> str:
    return text.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")


def normalize_query(value) -> str:
    if not isinstance(value, str):
        return ""
    return re.sub(r"\s+", " ", value).strip()[:SEARCH_MAX_LEN]


def password_matches(row, password) -> bool:
    if not isinstance(password, str) or not PASSWORD_RE.match(password):
        return False
    if row is None or row["password_hash"] == "seed-account-disabled":
        return False
    return hash_password(password, row["password_salt"]) == row["password_hash"]


# ───────────────────────────── 직렬화 ─────────────────────────────

def post_card(row) -> dict:
    up = int(row["upvotes"] or 0)
    down = int(row["downvotes"] or 0)
    comments = int(row["comment_count"] or 0)
    views = int(row["views"] or 0)
    return {
        "id": int(row["id"]),
        "category": row["category"],
        "categoryLabel": category_label(row["category"]),
        "categoryEmoji": category_emoji(row["category"]),
        "industry": row["industry"],
        "industryLabel": industry_label(row["industry"]),
        "title": row["title"],
        "excerpt": make_excerpt(row["body"], 70),
        "authorNick": row["author_nick"] or "ㅇㅇ",
        "ipPrefix": row["ip_prefix"] or "",
        "authorDisplay": author_display(row["author_nick"], row["ip_prefix"]),
        "views": views,
        "upvotes": up,
        "downvotes": down,
        "commentCount": comments,
        "isNotice": int(row["is_notice"]) == 1,
        "isConcept": up >= CONCEPT_MIN_UP,
        "hotScore": round1(hot_score(up, down, comments, views)),
        "createdAt": row["created_at"],
    }


def post_detail(row) -> dict:
    out = post_card(row)
    out["body"] = row["body"]
    return out


def comment_json(row) -> dict:
    up = int(row["upvotes"] or 0)
    down = int(row["downvotes"] or 0)
    hidden = int(row["is_hidden"]) == 1
    return {
        "id": int(row["id"]),
        "postId": int(row["post_id"]),
        "parentId": None if row["parent_id"] is None else int(row["parent_id"]),
        "body": "" if hidden else row["body"],
        "authorNick": "" if hidden else (row["author_nick"] or "ㅇㅇ"),
        "ipPrefix": "" if hidden else (row["ip_prefix"] or ""),
        "authorDisplay": "숨김" if hidden else author_display(row["author_nick"], row["ip_prefix"]),
        "upvotes": up,
        "downvotes": down,
        "isHidden": hidden,
        "createdAt": row["created_at"],
    }


# ───────────────────────────── DB ─────────────────────────────

def init_db(db_path: pathlib.Path, fresh: bool = True, with_seed: bool = True) -> None:
    if fresh and db_path.exists():
        db_path.unlink()
    conn = sqlite3.connect(db_path, timeout=30)
    conn.execute("PRAGMA journal_mode=WAL")
    conn.executescript(SCHEMA_SQL)
    if with_seed:
        try:
            has_posts = conn.execute("SELECT COUNT(*) FROM sj_posts").fetchone()[0]
        except sqlite3.OperationalError:
            has_posts = 0
        if has_posts == 0:
            conn.executescript(SEED_SQL)
    conn.commit()
    conn.close()


def db_connect(db_path: pathlib.Path) -> sqlite3.Connection:
    conn = sqlite3.connect(db_path, timeout=30)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA busy_timeout = 30000")
    return conn


# ───────────────────────────── 관리자 토큰 ─────────────────────────────

def b64url_encode(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).decode("ascii").rstrip("=")


def b64url_decode(text: str) -> bytes:
    pad = "=" * ((4 - len(text) % 4) % 4)
    return base64.urlsafe_b64decode(text + pad)


def admin_configured(admin_password) -> bool:
    return isinstance(admin_password, str) and len(admin_password) >= 8


def admin_session_key(admin_password: str) -> bytes:
    return hashlib.sha256(f"{admin_password}|sajang-admin-session-v1".encode("utf-8")).digest()


def create_admin_token(admin_password: str, now_ms: int) -> str:
    iat = now_ms // 1000
    payload = b64url_encode(json.dumps({"v": 1, "sub": "admin", "iat": iat, "exp": iat + ADMIN_SESSION_TTL}, separators=(",", ":")).encode("utf-8"))
    sig = hmac.new(admin_session_key(admin_password), payload.encode("utf-8"), hashlib.sha256).digest()
    return f"{payload}.{b64url_encode(sig)}"


def verify_admin_token(admin_password: str, token: str, now_ms: int):
    if not isinstance(token, str) or not token:
        return None
    parts = token.split(".")
    if len(parts) != 2:
        return None
    payload, sig = parts
    try:
        given = b64url_decode(sig)
    except Exception:
        return None
    expected = hmac.new(admin_session_key(admin_password), payload.encode("utf-8"), hashlib.sha256).digest()
    if not hmac.compare_digest(expected, given):
        return None
    try:
        data = json.loads(b64url_decode(payload).decode("utf-8"))
    except Exception:
        return None
    if not isinstance(data, dict) or data.get("sub") != "admin":
        return None
    if not isinstance(data.get("exp"), (int, float)) or data["exp"] * 1000 <= now_ms:
        return None
    return data


# ───────────────────────────── 서버 ─────────────────────────────

class SajangTalkServer(ThreadingHTTPServer):
    daemon_threads = True
    allow_reuse_address = True

    def __init__(self, addr, db_path: pathlib.Path, *, runtime: str = "local-sqlite",
                 now_ms: int | None = None, turnstile_secret: str | None = None,
                 turnstile_site_key: str = "", turnstile_test_mode: bool = True,
                 admin_password: str | None = None, adsense_enabled: bool = True, quiet: bool = True):
        super().__init__(addr, Handler)
        self.db_path = db_path
        self.runtime = runtime
        self.now_ms = now_ms
        self.turnstile_secret = turnstile_secret
        self.turnstile_site_key = turnstile_site_key
        self.turnstile_test_mode = turnstile_test_mode
        self.admin_password = admin_password
        self.adsense_enabled = adsense_enabled
        self.quiet = quiet

    def current_ms(self) -> int:
        return self.now_ms if self.now_ms is not None else int(time.time() * 1000)


class Handler(SimpleHTTPRequestHandler):
    server: SajangTalkServer

    def log_message(self, fmt, *args):  # noqa: A003
        if not self.server.quiet:
            super().log_message(fmt, *args)

    # ── 공통 유틸 ──
    def _now(self) -> int:
        return self.server.current_ms()

    def _client_ip(self) -> str:
        h = self.headers
        cf = h.get("CF-Connecting-IP")
        if cf and cf.strip():
            return cf.strip()
        xff = h.get("X-Forwarded-For")
        if xff and xff.strip():
            return xff.split(",")[0].strip()
        return self.client_address[0] if self.client_address else "127.0.0.1"

    def _send_json(self, data: dict, status: int = 200, extra_headers: dict | None = None):
        body = json.dumps(data, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "strict-origin-when-cross-origin")
        self.send_header("Content-Length", str(len(body)))
        for k, v in (extra_headers or {}).items():
            self.send_header(k, v)
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(body)

    def _err(self, status: int, code: str, message: str, extra: dict | None = None):
        payload = {"ok": False, "error": code, "message": message}
        if extra:
            payload.update(extra)
        self._send_json(payload, status)

    def _read_json(self):
        try:
            length = int(self.headers.get("Content-Length") or "0")
        except ValueError:
            length = 0
        if length > 30000:
            self._err(413, "too_large", "요청이 너무 커요.")
            return None, False
        raw = self.rfile.read(length) if length > 0 else b""
        if not raw:
            return {}, True
        try:
            data = json.loads(raw.decode("utf-8"))
        except Exception:
            self._err(400, "invalid_json", "요청 형식이 올바르지 않아요.")
            return None, False
        if not isinstance(data, dict):
            self._err(400, "invalid_json", "요청 형식이 올바르지 않아요.")
            return None, False
        return data, True

    def _check_rate(self, conn, ckey: str, action: str, limit: int, window_sec: int) -> bool:
        since = utc_iso_before(self._now(), window_sec)
        n = conn.execute(
            "SELECT COUNT(*) FROM sj_rate_events WHERE client_key = ? AND action = ? AND created_at >= ?",
            (ckey, action, since),
        ).fetchone()[0]
        return int(n) < limit

    def _record_rate(self, conn, ckey: str, action: str):
        now = self._now()
        conn.execute(
            "INSERT INTO sj_rate_events (client_key, action, created_at) VALUES (?, ?, ?)",
            (ckey, action, utc_iso(now)),
        )
        conn.execute("DELETE FROM sj_rate_events WHERE created_at < ?", (utc_iso_before(now, 24 * 3600),))

    def _check_turnstile(self, body: dict) -> bool:
        """통과 시 True. 실패 시 이미 응답을 보내고 False."""
        if not self.server.turnstile_secret:
            return True
        token = body.get("turnstileToken") if isinstance(body.get("turnstileToken"), str) else ""
        token = token.strip()
        if self.server.turnstile_test_mode:
            if token == "local-test-pass":
                return True
            if not token:
                self._err(400, "turnstile_failed", "자동 등록 방지 인증을 완료해 주세요.")
                return False
            self._err(400, "turnstile_failed", "자동 등록 방지 인증에 실패했어요. 다시 시도해 주세요.")
            return False
        if not token:
            self._err(400, "turnstile_failed", "자동 등록 방지 인증을 완료해 주세요.")
            return False
        try:
            form = urllib.parse.urlencode({
                "secret": self.server.turnstile_secret, "response": token,
                "remoteip": self._client_ip(),
            }).encode()
            req = urllib.request.Request("https://challenges.cloudflare.com/turnstile/v0/siteverify", data=form, method="POST")
            with urllib.request.urlopen(req, timeout=10) as r:
                data = json.loads(r.read().decode())
            if not data.get("success"):
                self._err(400, "turnstile_failed", "자동 등록 방지 인증에 실패했어요. 다시 시도해 주세요.")
                return False
        except Exception:
            self._err(503, "turnstile_unavailable", "자동 등록 방지 확인에 실패했어요. 잠시 후 다시 시도해 주세요.")
            return False
        return True

    # ── HTTP 메서드 ──
    def do_OPTIONS(self):  # noqa: N802
        self.send_response(204)
        self.send_header("Access-Control-Allow-Methods", "GET,POST,DELETE,OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type,X-Voter-Id")
        self.end_headers()

    def do_GET(self):  # noqa: N802
        url = urllib.parse.urlsplit(self.path)
        path = url.path.rstrip("/") or "/"
        if path.startswith("/api/"):
            try:
                self._route_get(path, urllib.parse.parse_qs(url.query, keep_blank_values=True))
            except Exception:
                self._err(500, "server_error", "서버에서 문제가 생겼어요. 잠시 후 다시 시도해 주세요.")
            return
        self._serve_static(url.path)

    def do_POST(self):  # noqa: N802
        url = urllib.parse.urlsplit(self.path)
        path = url.path.rstrip("/") or "/"
        if not path.startswith("/api/"):
            self._err(404, "not_found", "없는 API 주소예요.")
            return
        try:
            self._route_post(path)
        except Exception:
            self._err(500, "server_error", "서버에서 문제가 생겼어요. 잠시 후 다시 시도해 주세요.")

    def do_DELETE(self):  # noqa: N802
        url = urllib.parse.urlsplit(self.path)
        path = url.path.rstrip("/") or "/"
        if not path.startswith("/api/"):
            self._err(404, "not_found", "없는 API 주소예요.")
            return
        try:
            self._route_delete(path)
        except Exception:
            self._err(500, "server_error", "서버에서 문제가 생겼어요. 잠시 후 다시 시도해 주세요.")

    # ── GET 라우터 ──
    def _route_get(self, path: str, qs: dict):
        if path == "/api/health":
            conn = self._connect()
            try:
                row = conn.execute("SELECT COUNT(*) AS n FROM sj_posts").fetchone()
                self._send_json({"ok": True, "db": "ok" if row is not None else "error", "runtime": self.server.runtime})
            finally:
                conn.close()
            return
        if path == "/api/config":
            self._api_config()
            return
        if path == "/api/posts":
            self._api_list_posts(qs)
            return
        if path.startswith("/api/admin"):
            self._api_admin_get(path, qs)
            return
        m = re.match(r"^/api/posts/(\d+)/comments$", path)
        if m:
            self._api_list_comments(int(m.group(1)))
            return
        m = re.match(r"^/api/posts/(\d+)$", path)
        if m:
            self._api_post_detail(int(m.group(1)))
            return
        self._err(404, "not_found", "없는 API 주소예요.")

    def _connect(self) -> sqlite3.Connection:
        return db_connect(self.server.db_path)

    def _api_config(self):
        conn = self._connect()
        try:
            now = self._now()
            today_start_iso = utc_iso(int(datetime.strptime(kst_day_key(now), "%Y-%m-%d").replace(tzinfo=KST).timestamp() * 1000))
            posts = conn.execute("SELECT COUNT(*) FROM sj_posts WHERE is_hidden = 0").fetchone()[0]
            comments = conn.execute("SELECT COUNT(*) FROM sj_comments WHERE is_hidden = 0").fetchone()[0]
            today_posts = conn.execute(
                "SELECT COUNT(*) FROM sj_posts WHERE is_hidden = 0 AND created_at >= ?", (today_start_iso,)
            ).fetchone()[0]
            self._send_json({
                "ok": True,
                "siteUrl": SITE_URL,
                "siteName": SITE_NAME,
                "adsense": {"client": ADSENSE_CLIENT, "enabled": self.server.adsense_enabled, "slots": ADSENSE_SLOTS},
                "turnstileEnabled": bool(self.server.turnstile_secret),
                "turnstileSiteKey": self.server.turnstile_site_key or "",
                "turnstileTestMode": bool(self.server.turnstile_test_mode),
                "categories": [{"key": k, "emoji": CATEGORIES[k]["emoji"], "label": CATEGORIES[k]["label"]} for k in CATEGORY_KEYS],
                "industries": [{"key": k, "label": INDUSTRIES[k]} for k in INDUSTRY_KEYS],
                "reportReasons": [{"key": k, "label": REPORT_REASONS[k]} for k in REPORT_REASON_KEYS],
                "limits": {
                    "titleMax": TITLE_MAX, "titleMin": TITLE_MIN, "bodyMax": BODY_MAX, "bodyMin": BODY_MIN,
                    "commentMax": COMMENT_MAX, "nickMax": NICK_MAX, "pageSize": PAGE_SIZE,
                    "conceptMinUp": CONCEPT_MIN_UP, "bestWindowHours": BEST_WINDOW_HOURS,
                    "reportBlindThreshold": REPORT_BLIND_THRESHOLD,
                },
                "stats": {"posts": int(posts), "comments": int(comments), "todayPosts": int(today_posts)},
            })
        finally:
            conn.close()

    def _list_params(self, qs: dict):
        category = (qs.get("category") or [""])[0]
        industry = (qs.get("industry") or [""])[0]
        q = normalize_query((qs.get("q") or [""])[0])
        where = ["p.is_hidden = 0"]
        params: list = []
        if category and category in CATEGORY_KEYS:
            where.append("p.category = ?")
            params.append(category)
        if industry and industry in INDUSTRY_KEYS:
            where.append("p.industry = ?")
            params.append(industry)
        if q:
            like = f"%{like_escape(q)}%"
            where.append("(p.title LIKE ? ESCAPE '\\' OR p.body LIKE ? ESCAPE '\\')")
            params.extend([like, like])
        return " WHERE " + " AND ".join(where), params

    def _api_list_posts(self, qs: dict):
        tab_raw = (qs.get("tab") or ["all"])[0].strip()
        tab = tab_raw if tab_raw in ("all", "concept", "best") else "all"
        try:
            page = int((qs.get("page") or ["1"])[0])
        except ValueError:
            page = 1
        if page < 1:
            page = 1
        offset = (page - 1) * PAGE_SIZE
        where_sql, params = self._list_params(qs)
        conn = self._connect()
        try:
            if tab == "best":
                cutoff = utc_iso(self._now() - BEST_WINDOW_HOURS * 3600 * 1000)
                rows = conn.execute(
                    f"{POST_AGG}{where_sql} AND p.created_at >= ? ORDER BY p.created_at DESC, p.id DESC LIMIT 200",
                    [*params, cutoff],
                ).fetchall()
                scored = [post_card(r) for r in rows]
                scored = [p for p in scored if hot_score(p["upvotes"], p["downvotes"], p["commentCount"], p["views"]) > 0]
                scored.sort(key=lambda p: (-p["hotScore"], p["createdAt"] and -datetime.fromisoformat(p["createdAt"].replace("Z", "+00:00")).timestamp(), -p["id"]))
                total = len(scored)
                self._send_json({
                    "ok": True, "tab": tab, "page": page, "pageSize": PAGE_SIZE, "total": total,
                    "totalPages": max(1, (total + PAGE_SIZE - 1) // PAGE_SIZE),
                    "posts": scored[offset:offset + PAGE_SIZE],
                })
                return
            if tab == "concept":
                concept_where = (
                    f"{where_sql} AND (SELECT COUNT(*) FROM sj_votes v WHERE v.target_type = 'post' "
                    "AND v.target_id = p.id AND v.value = 1) >= ?"
                )
                concept_params = [*params, CONCEPT_MIN_UP]
                total = conn.execute(f"SELECT COUNT(*) FROM sj_posts p{concept_where}", concept_params).fetchone()[0]
                rows = conn.execute(
                    f"{POST_AGG}{concept_where} ORDER BY upvotes DESC, p.created_at DESC, p.id DESC LIMIT ? OFFSET ?",
                    [*concept_params, PAGE_SIZE, offset],
                ).fetchall()
                self._send_json({
                    "ok": True, "tab": tab, "page": page, "pageSize": PAGE_SIZE, "total": int(total),
                    "totalPages": max(1, (int(total) + PAGE_SIZE - 1) // PAGE_SIZE),
                    "posts": [post_card(r) for r in rows],
                })
                return
            total = conn.execute(f"SELECT COUNT(*) FROM sj_posts p{where_sql}", params).fetchone()[0]
            rows = conn.execute(
                f"{POST_AGG}{where_sql} ORDER BY p.is_notice DESC, p.created_at DESC, p.id DESC LIMIT ? OFFSET ?",
                [*params, PAGE_SIZE, offset],
            ).fetchall()
            self._send_json({
                "ok": True, "tab": tab, "page": page, "pageSize": PAGE_SIZE, "total": int(total),
                "totalPages": max(1, (int(total) + PAGE_SIZE - 1) // PAGE_SIZE),
                "posts": [post_card(r) for r in rows],
            })
        finally:
            conn.close()

    def _api_post_detail(self, post_id: int):
        conn = self._connect()
        try:
            row = conn.execute(f"{POST_AGG} WHERE p.id = ?", (post_id,)).fetchone()
            if row is None:
                self._err(404, "not_found", "글을 찾을 수 없어요.")
                return
            if int(row["is_hidden"]) == 1:
                self._err(404, "hidden", "신고가 누적되어 가려진 글이에요.")
                return
            now = self._now()
            conn.execute("UPDATE sj_posts SET views = views + 1 WHERE id = ?", (post_id,))
            day = kst_day_key(now)
            conn.execute(
                "INSERT INTO sj_views_daily (day, views) VALUES (?, 1) ON CONFLICT(day) DO UPDATE SET views = views + 1",
                (day,),
            )
            conn.commit()
            row = conn.execute(f"{POST_AGG} WHERE p.id = ?", (post_id,)).fetchone()
            comments = conn.execute(
                f"{COMMENT_AGG} WHERE c.post_id = ? ORDER BY c.created_at ASC, c.id ASC LIMIT 500", (post_id,)
            ).fetchall()
            self._send_json({"ok": True, "post": post_detail(row), "comments": [comment_json(c) for c in comments]})
        finally:
            conn.close()

    def _api_list_comments(self, post_id: int):
        conn = self._connect()
        try:
            post = conn.execute("SELECT id FROM sj_posts WHERE id = ?", (post_id,)).fetchone()
            if post is None:
                self._err(404, "not_found", "글을 찾을 수 없어요.")
                return
            rows = conn.execute(
                f"{COMMENT_AGG} WHERE c.post_id = ? ORDER BY c.created_at ASC, c.id ASC LIMIT 500", (post_id,)
            ).fetchall()
            self._send_json({"ok": True, "postId": post_id, "comments": [comment_json(r) for r in rows]})
        finally:
            conn.close()

    # ── POST 라우터 ──
    def _route_post(self, path: str):
        if path == "/api/posts":
            self._api_create_post()
            return
        if path == "/api/admin/login":
            self._admin_login()
            return
        if path == "/api/admin/logout":
            self._send_json({"ok": True, "message": "로그아웃했어요."}, 200, {"Set-Cookie": self._cookie("", 0)})
            return
        if path.startswith("/api/admin/"):
            self._api_admin_post(path)
            return
        m = re.match(r"^/api/posts/(\d+)/comments$", path)
        if m:
            self._api_create_comment(int(m.group(1)))
            return
        m = re.match(r"^/api/posts/(\d+)/(verify|delete|vote|report)$", path)
        if m:
            pid, action = int(m.group(1)), m.group(2)
            if action == "verify":
                self._api_verify_password("post", pid)
            elif action == "delete":
                self._api_delete_own_post(pid)
            elif action == "vote":
                self._api_vote("post", pid)
            else:
                self._api_report("post", pid)
            return
        m = re.match(r"^/api/comments/(\d+)/(verify|delete|vote|report)$", path)
        if m:
            cid, action = int(m.group(1)), m.group(2)
            if action == "verify":
                self._api_verify_password("comment", cid)
            elif action == "delete":
                self._api_delete_own_comment(cid)
            elif action == "vote":
                self._api_vote("comment", cid)
            else:
                self._api_report("comment", cid)
            return
        self._err(404, "not_found", "없는 API 주소예요.")

    def _api_create_post(self):
        body, ok = self._read_json()
        if not ok:
            return
        if isinstance(body.get("website"), str) and body["website"].strip():
            self._err(400, "spam", banned_message("spam"))
            return
        if not self._check_turnstile(body):
            return
        v = validate_post(body)
        if v["code"] != "ok":
            self._err(400, v["code"], v["message"], {"fields": {v.get("field", "body"): v["message"]}})
            return
        d = v["data"]
        ip = self._client_ip()
        h = ip_hash(ip)
        ckey = actor_key(ip, None)
        now = self._now()
        conn = self._connect()
        try:
            if conn.execute("SELECT 1 FROM sj_blocks WHERE ip_hash = ?", (h,)).fetchone():
                self._err(403, "blocked", "이 네트워크에서는 글을 작성할 수 없어요.")
                return
            if not self._check_rate(conn, ckey, "post", 5, 600):
                self._err(429, "rate_limited", "글은 10분에 5개까지 쓸 수 있어요. 잠시 후 다시 시도해 주세요.")
                return
            dup = conn.execute(
                "SELECT id FROM sj_posts WHERE ip_hash = ? AND title = ? AND body = ? AND created_at >= ?",
                (h, d["title"], d["body"], utc_iso_before(now, 300)),
            ).fetchone()
            if dup:
                self._err(429, "duplicate", "같은 글을 짧게 반복 등록할 수 없어요.")
                return
            salt = os.urandom(8).hex()
            pw_hash = hash_password(d["password"], salt)
            cur = conn.execute(
                "INSERT INTO sj_posts (category, industry, title, body, author_nick, ip_prefix, ip_hash, password_hash, "
                "password_salt, views, is_notice, is_hidden, is_seed, created_at, updated_at) "
                "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, 0, 0, 0, 0, ?, ?)",
                (d["category"], d["industry"], d["title"], d["body"], d["nickname"], ip_prefix(ip), h, pw_hash, salt,
                 utc_iso(now), utc_iso(now)),
            )
            pid = cur.lastrowid
            self._record_rate(conn, ckey, "post")
            conn.commit()
            row = conn.execute(f"{POST_AGG} WHERE p.id = ?", (pid,)).fetchone()
            self._send_json({"ok": True, "post": post_detail(row), "message": "글을 등록했어요."}, 201)
        finally:
            conn.close()

    def _api_verify_password(self, kind: str, target_id: int):
        body, ok = self._read_json()
        if not ok:
            return
        table = "sj_posts" if kind == "post" else "sj_comments"
        conn = self._connect()
        try:
            row = conn.execute(f"SELECT * FROM {table} WHERE id = ?", (target_id,)).fetchone()
            if row is None:
                self._err(404, "not_found", "글을 찾을 수 없어요." if kind == "post" else "댓글을 찾을 수 없어요.")
                return
            if not password_matches(row, body.get("password")):
                self._err(403, "invalid_password", "비밀번호가 일치하지 않아요.")
                return
            self._send_json({"ok": True, "verified": True})
        finally:
            conn.close()

    def _delete_rows_for_post(self, conn, post_id: int):
        conn.execute("DELETE FROM sj_votes WHERE target_type = 'comment' AND target_id IN (SELECT id FROM sj_comments WHERE post_id = ?)", (post_id,))
        conn.execute("DELETE FROM sj_reports WHERE target_type = 'comment' AND target_id IN (SELECT id FROM sj_comments WHERE post_id = ?)", (post_id,))
        conn.execute("DELETE FROM sj_votes WHERE target_type = 'post' AND target_id = ?", (post_id,))
        conn.execute("DELETE FROM sj_reports WHERE target_type = 'post' AND target_id = ?", (post_id,))
        conn.execute("DELETE FROM sj_comments WHERE post_id = ?", (post_id,))
        conn.execute("DELETE FROM sj_posts WHERE id = ?", (post_id,))

    def _api_delete_own_post(self, post_id: int):
        body, ok = self._read_json()
        if not ok:
            return
        conn = self._connect()
        try:
            row = conn.execute("SELECT * FROM sj_posts WHERE id = ?", (post_id,)).fetchone()
            if row is None:
                self._err(404, "not_found", "글을 찾을 수 없어요.")
                return
            if not password_matches(row, body.get("password")):
                self._err(403, "invalid_password", "비밀번호가 일치하지 않아요.")
                return
            self._delete_rows_for_post(conn, post_id)
            conn.commit()
            self._send_json({"ok": True, "id": post_id, "deleted": True, "message": "글을 삭제했어요."})
        finally:
            conn.close()

    def _api_vote(self, target_type: str, target_id: int):
        body, ok = self._read_json()
        if not ok:
            return
        table = "sj_posts" if target_type == "post" else "sj_comments"
        conn = self._connect()
        try:
            row = conn.execute(f"SELECT * FROM {table} WHERE id = ?", (target_id,)).fetchone()
            if row is None:
                self._err(404, "not_found", "글을 찾을 수 없어요." if target_type == "post" else "댓글을 찾을 수 없어요.")
                return
            if int(row["is_hidden"]) == 1:
                self._err(404, "hidden", "가려진 글에는 공감·비추천할 수 없어요.")
                return
            vtype = body.get("type") if body.get("type") in ("up", "down") else ""
            if not vtype:
                self._err(400, "validation", "공감 또는 비추천을 골라 주세요.")
                return
            value = 1 if vtype == "up" else -1
            voter = valid_voter(body.get("voter"))
            ckey = actor_key(self._client_ip(), voter)
            if not self._check_rate(conn, ckey, "vote", 60, 600):
                self._err(429, "rate_limited", "잠시 후 다시 시도해 주세요.")
                return
            now = self._now()
            existing = conn.execute(
                "SELECT id, value FROM sj_votes WHERE target_type = ? AND target_id = ? AND voter_key = ?",
                (target_type, target_id, ckey),
            ).fetchone()
            if existing is None:
                conn.execute(
                    "INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES (?, ?, ?, ?, ?, ?)",
                    (target_type, target_id, ckey, value, utc_iso(now), utc_iso(now)),
                )
                my_vote = value
            elif int(existing["value"]) == value:
                conn.execute("DELETE FROM sj_votes WHERE id = ?", (existing["id"],))
                my_vote = 0
            else:
                conn.execute("UPDATE sj_votes SET value = ?, updated_at = ? WHERE id = ?", (value, utc_iso(now), existing["id"]))
                my_vote = value
            self._record_rate(conn, ckey, "vote")
            conn.commit()
            counts = conn.execute(
                "SELECT COALESCE(SUM(CASE WHEN value = 1 THEN 1 ELSE 0 END), 0) AS up, "
                "COALESCE(SUM(CASE WHEN value = -1 THEN 1 ELSE 0 END), 0) AS down "
                "FROM sj_votes WHERE target_type = ? AND target_id = ?",
                (target_type, target_id),
            ).fetchone()
            up, down = int(counts["up"]), int(counts["down"])
            out = {"ok": True, "targetType": target_type, "targetId": target_id, "upvotes": up, "downvotes": down, "myVote": my_vote}
            if target_type == "post":
                out["isConcept"] = up >= CONCEPT_MIN_UP
            self._send_json(out)
        finally:
            conn.close()

    def _api_report(self, target_type: str, target_id: int):
        body, ok = self._read_json()
        if not ok:
            return
        table = "sj_posts" if target_type == "post" else "sj_comments"
        conn = self._connect()
        try:
            row = conn.execute(f"SELECT * FROM {table} WHERE id = ?", (target_id,)).fetchone()
            if row is None:
                self._err(404, "not_found", "글을 찾을 수 없어요." if target_type == "post" else "댓글을 찾을 수 없어요.")
                return
            if int(row["is_hidden"]) == 1:
                self._err(409, "already_hidden", "이미 가려진 글·댓글이에요.")
                return
            reason = body.get("reason").strip() if isinstance(body.get("reason"), str) else ""
            if reason not in REPORT_REASON_KEYS:
                self._err(400, "validation", "신고 사유를 골라 주세요.")
                return
            detail_in = body.get("detail")
            if detail_in is None or detail_in == "":
                detail = ""
            else:
                detail = clean_line(detail_in, 200, 0)
            if detail is None:
                self._err(400, "validation", "신고 설명은 200자 이하로 적어 주세요.")
                return
            if detail:
                banned = classify_text(detail)
                if banned:
                    self._err(400, banned, banned_message(banned))
                    return
            voter = valid_voter(body.get("voter"))
            ckey = actor_key(self._client_ip(), voter)
            if not self._check_rate(conn, ckey, "report", 5, 600):
                self._err(429, "rate_limited", "신고는 10분에 5건까지 할 수 있어요.")
                return
            dup = conn.execute(
                "SELECT id FROM sj_reports WHERE target_type = ? AND target_id = ? AND reporter_key = ?",
                (target_type, target_id, ckey),
            ).fetchone()
            if dup:
                self._err(409, "already_reported", "이미 신고한 글이에요.")
                return
            now = self._now()
            conn.execute(
                "INSERT INTO sj_reports (target_type, target_id, reporter_key, reason, detail, status, created_at) "
                "VALUES (?, ?, ?, ?, ?, 'open', ?)",
                (target_type, target_id, ckey, reason, detail, utc_iso(now)),
            )
            self._record_rate(conn, ckey, "report")
            report_count = conn.execute(
                "SELECT COUNT(*) FROM sj_reports WHERE target_type = ? AND target_id = ? AND status = 'open'",
                (target_type, target_id),
            ).fetchone()[0]
            auto_blinded = False
            if int(report_count) >= REPORT_BLIND_THRESHOLD:
                conn.execute(f"UPDATE {table} SET is_hidden = 1, updated_at = ? WHERE id = ?", (utc_iso(now), target_id))
                auto_blinded = True
            conn.commit()
            self._send_json({
                "ok": True, "targetType": target_type, "targetId": target_id,
                "reportCount": int(report_count), "autoBlinded": auto_blinded,
                "message": "신고가 3회 누적되어 자동으로 가려졌어요." if auto_blinded else "신고가 접수됐어요. 검토 후 조치할게요.",
            }, 201)
        finally:
            conn.close()

    def _api_create_comment(self, post_id: int):
        body, ok = self._read_json()
        if not ok:
            return
        conn = self._connect()
        try:
            post = conn.execute("SELECT * FROM sj_posts WHERE id = ?", (post_id,)).fetchone()
            if post is None:
                self._err(404, "not_found", "글을 찾을 수 없어요.")
                return
            if int(post["is_hidden"]) == 1:
                self._err(404, "hidden", "가려진 글에는 댓글을 달 수 없어요.")
                return
            if isinstance(body.get("website"), str) and body["website"].strip():
                self._err(400, "spam", banned_message("spam"))
                return
            if not self._check_turnstile(body):
                return
            v = validate_comment(body)
            if v["code"] != "ok":
                self._err(400, v["code"], v["message"], {"fields": {v.get("field", "body"): v["message"]}})
                return
            d = v["data"]
            parent_id = None
            if body.get("parentId") not in (None, ""):
                try:
                    pid = int(body.get("parentId"))
                except (TypeError, ValueError):
                    self._err(400, "validation", "대댓글 대상이 올바르지 않아요.")
                    return
                if pid <= 0:
                    self._err(400, "validation", "대댓글 대상이 올바르지 않아요.")
                    return
                parent = conn.execute("SELECT * FROM sj_comments WHERE id = ? AND post_id = ?", (pid, post_id)).fetchone()
                if parent is None:
                    self._err(404, "not_found", "대댓글을 달 댓글을 찾을 수 없어요.")
                    return
                if int(parent["is_hidden"]) == 1:
                    self._err(400, "validation", "가려진 댓글에는 답글을 달 수 없어요.")
                    return
                parent_id = int(parent["parent_id"]) if parent["parent_id"] else pid

            ip = self._client_ip()
            h = ip_hash(ip)
            voter = valid_voter(body.get("voter"))
            ckey = actor_key(ip, voter)
            now = self._now()
            if conn.execute("SELECT 1 FROM sj_blocks WHERE ip_hash = ?", (h,)).fetchone():
                self._err(403, "blocked", "이 네트워크에서는 댓글을 쓸 수 없어요.")
                return
            if not self._check_rate(conn, ckey, "comment", 10, 600):
                self._err(429, "rate_limited", "댓글은 10분에 10개까지 쓸 수 있어요. 잠시 후 다시 시도해 주세요.")
                return
            dup = conn.execute(
                "SELECT id FROM sj_comments WHERE ip_hash = ? AND body = ? AND created_at >= ?",
                (h, d["body"], utc_iso_before(now, 300)),
            ).fetchone()
            if dup:
                self._err(429, "duplicate", "같은 댓글을 짧게 반복 등록할 수 없어요.")
                return
            salt = os.urandom(8).hex()
            pw_hash = hash_password(d["password"], salt)
            cur = conn.execute(
                "INSERT INTO sj_comments (post_id, parent_id, body, author_nick, ip_prefix, ip_hash, password_hash, "
                "password_salt, is_hidden, is_seed, created_at, updated_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?, 0, 0, ?, ?)",
                (post_id, parent_id, d["body"], d["nickname"], ip_prefix(ip), h, pw_hash, salt, utc_iso(now), utc_iso(now)),
            )
            cid = cur.lastrowid
            self._record_rate(conn, ckey, "comment")
            conn.commit()
            row = conn.execute(f"{COMMENT_AGG} WHERE c.id = ?", (cid,)).fetchone()
            self._send_json({"ok": True, "comment": comment_json(row), "message": "댓글을 등록했어요."}, 201)
        finally:
            conn.close()

    def _api_delete_own_comment(self, cid: int):
        body, ok = self._read_json()
        if not ok:
            return
        conn = self._connect()
        try:
            row = conn.execute("SELECT * FROM sj_comments WHERE id = ?", (cid,)).fetchone()
            if row is None:
                self._err(404, "not_found", "댓글을 찾을 수 없어요.")
                return
            if not password_matches(row, body.get("password")):
                self._err(403, "invalid_password", "비밀번호가 일치하지 않아요.")
                return
            replies = [int(r["id"]) for r in conn.execute("SELECT id FROM sj_comments WHERE parent_id = ?", (cid,)).fetchall()]
            ids = [cid, *replies]
            for x in ids:
                conn.execute("DELETE FROM sj_votes WHERE target_type = 'comment' AND target_id = ?", (x,))
                conn.execute("DELETE FROM sj_reports WHERE target_type = 'comment' AND target_id = ?", (x,))
            for x in ids:
                conn.execute("DELETE FROM sj_comments WHERE id = ?", (x,))
            conn.commit()
            self._send_json({
                "ok": True, "id": cid, "deletedIds": ids, "deleted": True,
                "message": "댓글과 답글을 삭제했어요." if replies else "댓글을 삭제했어요.",
            })
        finally:
            conn.close()

    # ── 관리자 ──
    def _cookie(self, token: str, max_age: int) -> str:
        parts = [f"{ADMIN_COOKIE}={token}", "Path=/", "HttpOnly", "SameSite=Strict", f"Max-Age={max_age}"]
        if self.headers.get("X-Forwarded-Proto") == "https":
            parts.append("Secure")
        return "; ".join(parts)

    def _admin_session(self):
        pwd = self.server.admin_password
        if not admin_configured(pwd):
            self._err(503, "admin_not_configured", "관리자 비밀번호가 아직 설정되지 않았어요.")
            return None
        cookie = self.headers.get("Cookie") or ""
        token = None
        for part in cookie.split(";"):
            if "=" in part:
                k, v = part.split("=", 1)
                if k.strip() == ADMIN_COOKIE:
                    token = v.strip()
                    break
        session = verify_admin_token(pwd, token, self._now())
        if not session:
            self._err(401, "unauthorized", "관리자 로그인이 필요해요.")
            return None
        return session

    def _admin_login(self):
        pwd = self.server.admin_password
        if not admin_configured(pwd):
            self._err(503, "admin_not_configured", "관리자 비밀번호가 아직 설정되지 않았어요.")
            return
        body, ok = self._read_json()
        if not ok:
            return
        given = body.get("password")
        if not isinstance(given, str) or not given or not hmac.compare_digest(
            hashlib.sha256(f"admin-pass:{given}".encode()).digest(),
            hashlib.sha256(f"admin-pass:{pwd}".encode()).digest(),
        ):
            self._err(401, "invalid_credentials", "비밀번호가 올바르지 않아요.")
            return
        token = create_admin_token(pwd, self._now())
        self._send_json({"ok": True, "authenticated": True, "expiresIn": ADMIN_SESSION_TTL}, 200,
                        {"Set-Cookie": self._cookie(token, ADMIN_SESSION_TTL)})

    def _api_admin_get(self, path: str, qs: dict):
        if self._admin_session() is None:
            return
        conn = self._connect()
        try:
            if path == "/api/admin/me":
                self._send_json({"ok": True, "authenticated": True})
                return
            if path == "/api/admin/overview":
                self._send_json({"ok": True, "stats": self._admin_overview(conn)})
                return
            if path == "/api/admin/posts":
                self._admin_posts(conn, qs)
                return
            if path == "/api/admin/comments":
                self._admin_comments(conn, qs)
                return
            if path == "/api/admin/reports":
                self._admin_reports(conn, qs)
                return
            if path == "/api/admin/blocks":
                rows = conn.execute("SELECT * FROM sj_blocks ORDER BY created_at DESC LIMIT 200").fetchall()
                self._send_json({"ok": True, "blocks": [
                    {"ipHash": r["ip_hash"], "ipPrefix": r["ip_prefix"] or "", "reason": r["reason"] or "", "createdAt": r["created_at"]}
                    for r in rows
                ]})
                return
            self._err(404, "not_found", "없는 관리자 API 주소예요.")
        finally:
            conn.close()

    def _admin_overview(self, conn) -> dict:
        def one(sql, params=()):
            return int(conn.execute(sql, params).fetchone()[0] or 0)

        totals = {
            "posts": one("SELECT COUNT(*) FROM sj_posts WHERE is_hidden = 0"),
            "comments": one("SELECT COUNT(*) FROM sj_comments WHERE is_hidden = 0"),
            "views": one("SELECT COALESCE(SUM(views), 0) FROM sj_posts"),
            "hiddenPosts": one("SELECT COUNT(*) FROM sj_posts WHERE is_hidden = 1"),
            "hiddenComments": one("SELECT COUNT(*) FROM sj_comments WHERE is_hidden = 1"),
            "openReports": one("SELECT COUNT(*) FROM sj_reports WHERE status = 'open'"),
            "notices": one("SELECT COUNT(*) FROM sj_posts WHERE is_notice = 1 AND is_hidden = 0"),
            "blockedIps": one("SELECT COUNT(*) FROM sj_blocks"),
        }
        now = self._now()
        days = [kst_day_key(now - i * 86400 * 1000) for i in range(13, -1, -1)]
        daily = {d: {"day": d, "posts": 0, "comments": 0, "views": 0} for d in days}
        since_iso = utc_iso(now - 14 * 86400 * 1000)
        for r in conn.execute("SELECT created_at FROM sj_posts WHERE created_at >= ? AND is_seed = 0", (since_iso,)).fetchall():
            d = kst_day_key_of(r["created_at"])
            if d in daily:
                daily[d]["posts"] += 1
        for r in conn.execute("SELECT created_at FROM sj_comments WHERE created_at >= ? AND is_seed = 0", (since_iso,)).fetchall():
            d = kst_day_key_of(r["created_at"])
            if d in daily:
                daily[d]["comments"] += 1
        for r in conn.execute("SELECT day, views FROM sj_views_daily WHERE day >= ?", (days[0],)).fetchall():
            if r["day"] in daily:
                daily[r["day"]]["views"] = int(r["views"] or 0)
        top_rows = conn.execute(f"{POST_AGG} WHERE p.is_hidden = 0 ORDER BY p.views DESC, p.id DESC LIMIT 5").fetchall()
        return {
            "totals": totals,
            "daily": [daily[d] for d in days],
            "topPosts": [
                {"id": int(r["id"]), "title": r["title"], "views": int(r["views"] or 0),
                 "upvotes": int(r["upvotes"] or 0), "commentCount": int(r["comment_count"] or 0)}
                for r in top_rows
            ],
        }

    @staticmethod
    def _admin_post_json(row) -> dict:
        return {
            "id": int(row["id"]), "category": row["category"], "categoryLabel": category_label(row["category"]),
            "industry": row["industry"], "industryLabel": industry_label(row["industry"]), "title": row["title"],
            "excerpt": make_excerpt(row["body"], 80), "authorNick": row["author_nick"] or "ㅇㅇ",
            "ipPrefix": row["ip_prefix"] or "", "ipHash": row["ip_hash"] or "", "views": int(row["views"] or 0),
            "upvotes": int(row["upvotes"] or 0), "downvotes": int(row["downvotes"] or 0),
            "commentCount": int(row["comment_count"] or 0), "reportCount": int(row["open_report_count"] or 0),
            "isNotice": int(row["is_notice"]) == 1, "isHidden": int(row["is_hidden"]) == 1,
            "isSeed": int(row["is_seed"]) == 1, "createdAt": row["created_at"],
        }

    def _admin_posts(self, conn, qs: dict):
        status = (qs.get("status") or ["all"])[0].strip()
        q = normalize_query((qs.get("q") or [""])[0])
        where, params = [], []
        if status == "hidden":
            where.append("p.is_hidden = 1")
        elif status == "notice":
            where.append("p.is_notice = 1 AND p.is_hidden = 0")
        elif status == "seed":
            where.append("p.is_seed = 1")
        if q:
            like = f"%{like_escape(q)}%"
            where.append("(p.title LIKE ? ESCAPE '\\' OR p.body LIKE ? ESCAPE '\\')")
            params.extend([like, like])
        where_sql = (" WHERE " + " AND ".join(where)) if where else ""
        rows = conn.execute(
            "SELECT p.*, "
            "(SELECT COUNT(*) FROM sj_votes v WHERE v.target_type = 'post' AND v.target_id = p.id AND v.value = 1) AS upvotes, "
            "(SELECT COUNT(*) FROM sj_votes v WHERE v.target_type = 'post' AND v.target_id = p.id AND v.value = -1) AS downvotes, "
            "(SELECT COUNT(*) FROM sj_comments c WHERE c.post_id = p.id AND c.is_hidden = 0) AS comment_count, "
            "(SELECT COUNT(*) FROM sj_reports r WHERE r.target_type = 'post' AND r.target_id = p.id AND r.status = 'open') AS open_report_count "
            f"FROM sj_posts p{where_sql} ORDER BY p.created_at DESC, p.id DESC LIMIT 120",
            params,
        ).fetchall()
        self._send_json({"ok": True, "posts": [self._admin_post_json(r) for r in rows]})

    def _admin_comments(self, conn, qs: dict):
        status = (qs.get("status") or ["all"])[0].strip()
        where = " WHERE c.is_hidden = 1" if status == "hidden" else ""
        rows = conn.execute(
            "SELECT c.*, p.title AS post_title, "
            "(SELECT COUNT(*) FROM sj_votes v WHERE v.target_type = 'comment' AND v.target_id = c.id AND v.value = 1) AS upvotes, "
            "(SELECT COUNT(*) FROM sj_votes v WHERE v.target_type = 'comment' AND v.target_id = c.id AND v.value = -1) AS downvotes, "
            "(SELECT COUNT(*) FROM sj_reports r WHERE r.target_type = 'comment' AND r.target_id = c.id AND r.status = 'open') AS open_report_count "
            f"FROM sj_comments c LEFT JOIN sj_posts p ON p.id = c.post_id{where} ORDER BY c.created_at DESC, c.id DESC LIMIT 120"
        ).fetchall()
        self._send_json({"ok": True, "comments": [
            {
                "id": int(r["id"]), "postId": int(r["post_id"]),
                "parentId": None if r["parent_id"] is None else int(r["parent_id"]),
                "postTitle": r["post_title"] or "", "body": r["body"], "authorNick": r["author_nick"] or "ㅇㅇ",
                "ipPrefix": r["ip_prefix"] or "", "ipHash": r["ip_hash"] or "",
                "upvotes": int(r["upvotes"] or 0), "downvotes": int(r["downvotes"] or 0),
                "reportCount": int(r["open_report_count"] or 0), "isHidden": int(r["is_hidden"]) == 1,
                "isSeed": int(r["is_seed"]) == 1, "createdAt": r["created_at"],
            }
            for r in rows
        ]})

    def _admin_reports(self, conn, qs: dict):
        status = (qs.get("status") or ["open"])[0].strip()
        where = "" if status == "all" else " WHERE r.status = 'open'"
        rows = conn.execute(f"SELECT r.* FROM sj_reports r{where} ORDER BY r.created_at DESC, r.id DESC LIMIT 120").fetchall()
        out = []
        for r in rows:
            preview, target_hidden, author_nick, prefix, h = "", False, "", "", ""
            if r["target_type"] == "post":
                t = conn.execute("SELECT title, is_hidden, author_nick, ip_prefix, ip_hash FROM sj_posts WHERE id = ?", (r["target_id"],)).fetchone()
                if t:
                    preview, target_hidden, author_nick, prefix, h = t["title"], int(t["is_hidden"]) == 1, t["author_nick"] or "", t["ip_prefix"] or "", t["ip_hash"] or ""
            else:
                t = conn.execute("SELECT body, is_hidden, author_nick, ip_prefix, ip_hash FROM sj_comments WHERE id = ?", (r["target_id"],)).fetchone()
                if t:
                    preview, target_hidden, author_nick, prefix, h = make_excerpt(t["body"], 60), int(t["is_hidden"]) == 1, t["author_nick"] or "", t["ip_prefix"] or "", t["ip_hash"] or ""
            cnt = conn.execute(
                "SELECT COUNT(*) FROM sj_reports WHERE target_type = ? AND target_id = ? AND status = 'open'",
                (r["target_type"], r["target_id"]),
            ).fetchone()[0]
            out.append({
                "id": int(r["id"]), "targetType": r["target_type"], "targetId": int(r["target_id"]), "reason": r["reason"],
                "reasonLabel": REPORT_REASONS.get(r["reason"], r["reason"]), "detail": r["detail"] or "", "status": r["status"],
                "createdAt": r["created_at"], "preview": preview, "targetHidden": target_hidden, "authorNick": author_nick,
                "ipPrefix": prefix, "ipHash": h, "targetReportCount": int(cnt),
            })
        self._send_json({"ok": True, "reports": out})

    def _api_admin_post(self, path: str):
        body, ok = self._read_json()
        if not ok:
            return
        if self._admin_session() is None:
            return
        conn = self._connect()
        try:
            if path == "/api/admin/blocks":
                target_hash = body.get("ipHash").strip().lower() if isinstance(body.get("ipHash"), str) else ""
                prefix = body.get("ipPrefix").strip()[:32] if isinstance(body.get("ipPrefix"), str) else ""
                if not target_hash and (body.get("postId") or body.get("commentId")):
                    if body.get("postId"):
                        row = conn.execute("SELECT ip_hash, ip_prefix FROM sj_posts WHERE id = ?", (int(body["postId"]),)).fetchone()
                    else:
                        row = conn.execute("SELECT ip_hash, ip_prefix FROM sj_comments WHERE id = ?", (int(body["commentId"]),)).fetchone()
                    if row:
                        target_hash = (row["ip_hash"] or "").lower()
                        prefix = row["ip_prefix"] or prefix
                if not re.match(r"^[a-f0-9]{6,64}$", target_hash):
                    self._err(400, "validation", "차단할 IP 해시가 필요해요.")
                    return
                reason = body.get("reason").strip()[:120] if isinstance(body.get("reason"), str) else ""
                conn.execute(
                    "INSERT INTO sj_blocks (ip_hash, ip_prefix, reason, created_at) VALUES (?, ?, ?, ?) "
                    "ON CONFLICT(ip_hash) DO UPDATE SET reason = excluded.reason",
                    (target_hash, prefix, reason, utc_iso(self._now())),
                )
                conn.commit()
                self._send_json({"ok": True, "ipHash": target_hash, "message": "IP 해시를 차단했어요."}, 201)
                return

            m = re.match(r"^/api/admin/posts/(\d+)/(hide|restore|pin|unpin)$", path)
            if m:
                self._admin_set_post_flag(conn, int(m.group(1)), m.group(2))
                return
            m = re.match(r"^/api/admin/comments/(\d+)/(hide|restore)$", path)
            if m:
                cid, action = int(m.group(1)), m.group(2)
                row = conn.execute("SELECT id FROM sj_comments WHERE id = ?", (cid,)).fetchone()
                if row is None:
                    self._err(404, "not_found", "댓글을 찾을 수 없어요.")
                    return
                hidden = 1 if action == "hide" else 0
                conn.execute("UPDATE sj_comments SET is_hidden = ?, updated_at = ? WHERE id = ?", (hidden, utc_iso(self._now()), cid))
                if not hidden:
                    conn.execute("UPDATE sj_reports SET status = 'resolved' WHERE target_type = 'comment' AND target_id = ? AND status = 'open'", (cid,))
                conn.commit()
                self._send_json({"ok": True, "id": cid, "isHidden": bool(hidden), "message": "댓글을 가렸어요." if hidden else "댓글을 다시 공개했어요."})
                return
            m = re.match(r"^/api/admin/reports/(\d+)/(resolve|dismiss)$", path)
            if m:
                rid, mode = int(m.group(1)), m.group(2)
                row = conn.execute("SELECT * FROM sj_reports WHERE id = ?", (rid,)).fetchone()
                if row is None:
                    self._err(404, "not_found", "신고를 찾을 수 없어요.")
                    return
                now = self._now()
                conn.execute("UPDATE sj_reports SET status = 'resolved' WHERE id = ?", (rid,))
                if mode == "dismiss":
                    remain = conn.execute(
                        "SELECT COUNT(*) FROM sj_reports WHERE target_type = ? AND target_id = ? AND status = 'open'",
                        (row["target_type"], row["target_id"]),
                    ).fetchone()[0]
                    if int(remain) == 0:
                        table = "sj_posts" if row["target_type"] == "post" else "sj_comments"
                        conn.execute(f"UPDATE {table} SET is_hidden = 0, updated_at = ? WHERE id = ?", (utc_iso(now), row["target_id"]))
                conn.commit()
                self._send_json({"ok": True, "id": rid, "status": "resolved", "dismissed": mode == "dismiss",
                                 "message": "신고를 기각했어요." if mode == "dismiss" else "신고를 처리 완료했어요."})
                return
            self._err(404, "not_found", "없는 관리자 API 주소예요.")
        finally:
            conn.close()

    def _admin_set_post_flag(self, conn, pid: int, action: str):
        row = conn.execute("SELECT id FROM sj_posts WHERE id = ?", (pid,)).fetchone()
        if row is None:
            self._err(404, "not_found", "글을 찾을 수 없어요.")
            return
        now = utc_iso(self._now())
        if action == "hide":
            conn.execute("UPDATE sj_posts SET is_hidden = 1, updated_at = ? WHERE id = ?", (now, pid))
            conn.commit()
            self._send_json({"ok": True, "id": pid, "isHidden": True, "message": "글을 가렸어요."})
        elif action == "restore":
            conn.execute("UPDATE sj_posts SET is_hidden = 0, updated_at = ? WHERE id = ?", (now, pid))
            conn.execute("UPDATE sj_reports SET status = 'resolved' WHERE target_type = 'post' AND target_id = ? AND status = 'open'", (pid,))
            conn.commit()
            self._send_json({"ok": True, "id": pid, "isHidden": False, "message": "글을 다시 공개했어요."})
        elif action == "pin":
            conn.execute("UPDATE sj_posts SET is_notice = 1, updated_at = ? WHERE id = ?", (now, pid))
            conn.commit()
            self._send_json({"ok": True, "id": pid, "isNotice": True, "message": "공지로 고정했어요."})
        elif action == "unpin":
            conn.execute("UPDATE sj_posts SET is_notice = 0, updated_at = ? WHERE id = ?", (now, pid))
            conn.commit()
            self._send_json({"ok": True, "id": pid, "isNotice": False, "message": "공지 고정을 풀었어요."})

    def _route_delete(self, path: str):
        if not path.startswith("/api/admin/"):
            self._err(404, "not_found", "없는 API 주소예요.")
            return
        if self._admin_session() is None:
            return
        conn = self._connect()
        try:
            m = re.match(r"^/api/admin/blocks/([a-f0-9]{6,64})$", path, re.I)
            if m:
                h = m.group(1).lower()
                conn.execute("DELETE FROM sj_blocks WHERE ip_hash = ?", (h,))
                conn.commit()
                self._send_json({"ok": True, "ipHash": h, "message": "차단을 해제했어요."})
                return
            m = re.match(r"^/api/admin/posts/(\d+)$", path)
            if m:
                pid = int(m.group(1))
                if conn.execute("SELECT id FROM sj_posts WHERE id = ?", (pid,)).fetchone() is None:
                    self._err(404, "not_found", "글을 찾을 수 없어요.")
                    return
                self._delete_rows_for_post(conn, pid)
                conn.commit()
                self._send_json({"ok": True, "id": pid, "deleted": True, "message": "글을 삭제했어요."})
                return
            m = re.match(r"^/api/admin/comments/(\d+)$", path)
            if m:
                cid = int(m.group(1))
                if conn.execute("SELECT id FROM sj_comments WHERE id = ?", (cid,)).fetchone() is None:
                    self._err(404, "not_found", "댓글을 찾을 수 없어요.")
                    return
                conn.execute("DELETE FROM sj_votes WHERE target_type = 'comment' AND target_id = ?", (cid,))
                conn.execute("DELETE FROM sj_reports WHERE target_type = 'comment' AND target_id = ?", (cid,))
                conn.execute("DELETE FROM sj_comments WHERE id = ?", (cid,))
                conn.commit()
                self._send_json({"ok": True, "id": cid, "deleted": True, "message": "댓글을 삭제했어요."})
                return
            self._err(404, "not_found", "없는 관리자 API 주소예요.")
        finally:
            conn.close()

    # ── 정적 파일 ──
    def _serve_static(self, raw_path: str):
        path = urllib.parse.unquote(raw_path)
        rel = path.lstrip("/")
        if rel == "":
            rel = "index.html"
        candidates = [rel]
        if rel.endswith("/"):
            candidates = [rel + "index.html"]
        elif "." not in pathlib.Path(rel).name:
            candidates.append(rel + ".html")
            candidates.append(rel + "/index.html")
        target = None
        for cand in candidates:
            p = (PUBLIC / cand).resolve()
            if PUBLIC.resolve() in p.parents and p.is_file():
                target = p
                break
        if target is None:
            not_found = PUBLIC / "404.html"
            if not_found.is_file():
                data = not_found.read_bytes()
                self.send_response(404)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Cache-Control", "no-store")
                self.send_header("Content-Length", str(len(data)))
                self.end_headers()
                self.wfile.write(data)
                return
            self.send_response(404)
            self.end_headers()
            return
        data = target.read_bytes()
        ctype = mimetypes.guess_type(str(target))[0] or "application/octet-stream"
        if ctype.startswith("text/") or ctype in ("application/javascript", "application/json", "application/xml"):
            ctype += "; charset=utf-8"
        self.send_response(200)
        self.send_header("Content-Type", ctype)
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "strict-origin-when-cross-origin")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)


def create_server(port: int = 0, db_path: pathlib.Path | str | None = None, fresh: bool = True,
                  with_seed: bool = True, runtime: str = "local-sqlite", now_ms: int | None = None,
                  turnstile_secret: str | None = None, turnstile_site_key: str = "",
                  turnstile_test_mode: bool = True, admin_password: str | None = None,
                  adsense_enabled: bool = True) -> SajangTalkServer:
    db = pathlib.Path(db_path) if db_path else DEFAULT_DB
    init_db(db, fresh=fresh, with_seed=with_seed)
    return SajangTalkServer(("127.0.0.1", port), db, runtime=runtime, now_ms=now_ms,
                            turnstile_secret=turnstile_secret, turnstile_site_key=turnstile_site_key,
                            turnstile_test_mode=turnstile_test_mode, admin_password=admin_password,
                            adsense_enabled=adsense_enabled)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--port", type=int, default=8795)
    ap.add_argument("--db", type=str, default=str(DEFAULT_DB))
    ap.add_argument("--fresh", action="store_true")
    ap.add_argument("--no-ads", action="store_true")
    ap.add_argument("--verbose", action="store_true")
    ap.add_argument("--admin-password", type=str, default=None)
    args = ap.parse_args()
    admin_pw = args.admin_password or os.environ.get("SAJANG_ADMIN_PASSWORD")
    srv = create_server(port=args.port, db_path=args.db, fresh=args.fresh, adsense_enabled=not args.no_ads,
                        admin_password=admin_pw)
    srv.quiet = not args.verbose
    print(f"sajang-talk local server: http://127.0.0.1:{srv.server_address[1]}  db={args.db}", flush=True)
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        srv.server_close()


if __name__ == "__main__":
    main()

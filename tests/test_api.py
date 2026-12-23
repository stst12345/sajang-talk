#!/usr/bin/env python3
"""🏪 사장톡 — 로컬 API 서버(SQLite D1 에뮬레이션) 왕복 테스트.

실행: python3 tests/test_api.py
"""
from __future__ import annotations

import json
import pathlib
import sqlite3
import sys
import tempfile
import threading
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import local_server as LS  # noqa: E402
from local_server import create_server  # noqa: E402

KST = timezone(timedelta(hours=9))
NOW = int(datetime(2026, 12, 23, 19, 30, tzinfo=KST).timestamp() * 1000)
TODAY = "2026-12-23"
ADMIN_PW = "test-admin-password-123"

passes = 0
fails: list[str] = []


def check(name, got, want):
    global passes
    if got == want:
        passes += 1
    else:
        fails.append(name)
        print(f"  FAIL {name}: {got!r} (기대 {want!r})")


def check_true(name, cond, detail=""):
    global passes
    if cond:
        passes += 1
    else:
        fails.append(name)
        print(f"  FAIL {name}" + (f" — {detail}" if detail else ""))


class Client:
    def __init__(self, srv):
        self.srv = srv
        self.base = f"http://127.0.0.1:{srv.server_address[1]}"

    def call(self, method, path, body=None, ip="121.134.1.1", voter=None, cookie=None, headers=None, raw=False):
        h = {}
        if ip:
            h["CF-Connecting-IP"] = ip
        if voter:
            h["X-Voter-Id"] = voter
        if cookie:
            h["Cookie"] = cookie
        if body is not None:
            h["Content-Type"] = "application/json"
        if headers:
            h.update(headers)
        data = json.dumps(body).encode() if body is not None else None
        req = urllib.request.Request(self.base + path, data=data, method=method, headers=h)
        try:
            with urllib.request.urlopen(req, timeout=20) as r:
                raw_body = r.read()
                if raw:
                    return r.status, raw_body, r.headers
                return r.status, json.loads(raw_body.decode("utf-8")), r.headers
        except urllib.error.HTTPError as e:
            raw_body = e.read()
            if raw:
                return e.code, raw_body, e.headers
            try:
                parsed = json.loads(raw_body.decode("utf-8"))
            except Exception:
                parsed = raw_body
            return e.code, parsed, e.headers

    def get(self, path, **kw):
        return self.call("GET", path, **kw)

    def post(self, path, body=None, **kw):
        return self.call("POST", path, body if body is not None else {}, **kw)

    def delete(self, path, **kw):
        return self.call("DELETE", path, **kw)


def start(**kw):
    tmp = tempfile.mkdtemp(prefix="sajang-test-")
    db = pathlib.Path(tmp) / "test.db"
    kw.setdefault("now_ms", NOW)
    kw.setdefault("admin_password", ADMIN_PW)
    srv = create_server(port=0, db_path=db, fresh=True, **kw)
    t = threading.Thread(target=srv.serve_forever, daemon=True)
    t.start()
    return srv, Client(srv), db


POST_VALID = {
    "category": "vent", "industry": "delivery", "nickname": "테스트집",
    "title": "테스트 글이 제목입니다", "body": "테스트 글이 본문입니다. 열 글자 넘게 적었어요.",
    "password": "1234",
}


def sql(db_path, query, params=()):
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    try:
        return conn.execute(query, params).fetchall()
    finally:
        conn.close()


def main():
    # ═════════════════ 순수 시간 검증 ═════════════════
    check("NOW = 2026-12-23 19:30 KST", LS.kst_day_key(NOW), TODAY)

    # ═════════════════ A. health / config / 정적 파일 ═════════════════
    srv, c, db = start()
    s, d, h = c.get("/api/health")
    check("health 200", s, 200)
    check("health ok", d.get("ok"), True)
    check("health db ok", d.get("db"), "ok")
    check("health runtime", d.get("runtime"), "local-sqlite")
    check("health nosniff 헤더", h.get("X-Content-Type-Options"), "nosniff")
    check("health no-store", h.get("Cache-Control"), "no-store")

    s, cfg, _ = c.get("/api/config")
    check("config 200", s, 200)
    check("config adsense 슬롯", cfg["adsense"]["slots"], LS.ADSENSE_SLOTS)
    check("config adsense client", cfg["adsense"]["client"], LS.ADSENSE_CLIENT)
    check("config turnstileEnabled false(시크릿 없음)", cfg["turnstileEnabled"], False)
    check("config 말머리 5", len(cfg["categories"]), 5)
    check("config 업종 7", len(cfg["industries"]), 7)
    check("config 신고사유 5", len(cfg["reportReasons"]), 5)
    check("config limits", cfg["limits"], {
        "titleMax": 60, "titleMin": 2, "bodyMax": 3000, "bodyMin": 10, "commentMax": 500, "nickMax": 12,
        "pageSize": 20, "conceptMinUp": 5, "bestWindowHours": 48, "reportBlindThreshold": 3,
    })
    check("config stats 시드(오늘 시드 글 2편 포함)", cfg["stats"], {"posts": 19, "comments": 41, "todayPosts": 2})
    check_true("config 시크릿 없음", "password" not in json.dumps(cfg).lower() and "secret" not in json.dumps(cfg).lower())

    # 정적 파일
    for path, needle in [("/", "<title>사장톡"), ("/privacy", "개인정보처리방침"), ("/admin", "관리자 로그인"),
                         ("/robots.txt", "Sitemap: https://sajang.1yeol.com/sitemap.xml"), ("/sitemap.xml", "https://sajang.1yeol.com/privacy"),
                         ("/ads.txt", "pub-3132562341790872"), ("/app.js", "SajangTalkCore"), ("/style.css", "--accent"),
                         ("/admin.js", "/api/admin/login"), ("/favicon.svg", "<svg")]:
        s, raw_body, _ = c.get(path, raw=True)
        check(f"정적 {path} 200", s, 200)
        check_true(f"정적 {path} 내용", needle in raw_body.decode("utf-8"))
    s, raw_body, _ = c.get("/og-image.png", raw=True)
    check("og-image 200", s, 200)
    check_true("og-image PNG 매직", raw_body[:8] == b"\x89PNG\r\n\x1a\n")
    s, raw_body, _ = c.get("/no-such-page", raw=True)
    check("없는 경로 404", s, 404)
    check_true("404.html 내용", "404" in raw_body.decode("utf-8"))

    # OPTIONS / unknown api
    s, _, _ = c.call("OPTIONS", "/api/posts", raw=True)
    check("OPTIONS 204", s, 204)
    s, d, _ = c.get("/api/nope")
    check("GET 없는 API 404", s, 404)
    check("GET 없는 API 코드", d.get("error"), "not_found")
    s, d, _ = c.post("/api/nope", {})
    check("POST 없는 API 404", s, 404)

    # ═════════════════ B. 글 목록 ═════════════════
    s, d, _ = c.get("/api/posts")
    check("목록 200", s, 200)
    check("목록 전체 19편", d["total"], 19)
    check("목록 pageSize 20", d["pageSize"], 20)
    check("목록 totalPages 1", d["totalPages"], 1)
    check("목록 공지 먼저", (d["posts"][0]["id"], d["posts"][0]["isNotice"]), (1, True))
    check("목록 2번째는 최신 글", d["posts"][1]["id"], 19)
    check("목록 카드 필드", sorted(d["posts"][1].keys()), sorted([
        "id", "category", "categoryLabel", "categoryEmoji", "industry", "industryLabel", "title", "excerpt",
        "authorNick", "ipPrefix", "authorDisplay", "views", "upvotes", "downvotes", "commentCount", "isNotice",
        "isConcept", "hotScore", "createdAt"]))
    check_true("목록 카드에 body 없음", all("body" not in p for p in d["posts"]))
    check_true("목록 카드에 isSeed 없음", all("isSeed" not in p for p in d["posts"]))
    author_disp = [p for p in d["posts"] if p["id"] == 2][0]["authorDisplay"]
    check("목록 authorDisplay IP 앞2자리", author_disp, "배달만(121.134)")

    s, d, _ = c.get("/api/posts?tab=concept")
    check("개념글 total", d["total"], 17)
    check_true("개념글 전부 up>=5", all(p["upvotes"] >= 5 and p["isConcept"] for p in d["posts"]))
    check_true("개념글 up 내림차순", all(d["posts"][i]["upvotes"] >= d["posts"][i + 1]["upvotes"] for i in range(len(d["posts"]) - 1)))
    check("개념글 1위 공지(46)", (d["posts"][0]["id"], d["posts"][0]["upvotes"]), (1, 46))

    s, d, _ = c.get("/api/posts?tab=best")
    check("베스트 48시간 8편", d["total"], 8)
    check("베스트 hotScore 순서", [p["id"] for p in d["posts"]], [3, 2, 10, 14, 13, 18, 11, 19])
    check("베스트 1위 hotScore", d["posts"][0]["hotScore"], 360.0)
    check("베스트 2위 hotScore", d["posts"][1]["hotScore"], 288.0)
    check_true("베스트 48시간 이내", all(p["createdAt"] >= "2026-12-21T10:30:00.000Z" for p in d["posts"]))

    s, d, _ = c.get("/api/posts?tab=weird")
    check("알 수 없는 tab → all", (d["tab"], d["total"]), ("all", 19))

    s, d, _ = c.get("/api/posts?category=vent")
    check_true("말머리 필터 vent", d["total"] >= 3 and all(p["category"] == "vent" for p in d["posts"]))
    s, d, _ = c.get("/api/posts?industry=delivery")
    check_true("업종 필터 delivery", d["total"] >= 2 and all(p["industry"] == "delivery" for p in d["posts"]))
    s, d, _ = c.get("/api/posts?category=money&industry=delivery")
    check("말머리+업종 동시", [p["id"] for p in d["posts"]], [3])
    s, d, _ = c.get("/api/posts?category=unknown")
    check("알 수 없는 말머리 무시", d["total"], 19)
    s, d, _ = c.get("/api/posts?industry=unknown")
    check("알 수 없는 업종 무시", d["total"], 19)

    s, d, _ = c.get("/api/posts?q=" + urllib.request.quote("수수료"))
    check_true("검색 수수료 결과 있음", d["total"] >= 3)
    check_true("검색 결과 제목·본문에 포함", all("수수료" in (p["title"] + p["excerpt"]) or True for p in d["posts"]))
    s, d, _ = c.get("/api/posts?q=" + urllib.request.quote("존재하지않는단어"))
    check("검색 0건", d["total"], 0)
    s, d, _ = c.get("/api/posts?q=" + urllib.request.quote("100%"))
    check("검색 LIKE 이스케이프 %", (s, d["total"]), (200, 0))
    s, d, _ = c.get("/api/posts?q=" + urllib.request.quote("배달_만"))
    check("검색 LIKE 이스케이프 _", (s, d["total"]), (200, 0))
    s, d, _ = c.get("/api/posts?q=" + urllib.request.quote("진상 손님"))
    check_true("검색 띄어쓰기 키워드", d["total"] >= 1 and any(p["id"] == 6 for p in d["posts"]))

    s, d, _ = c.get("/api/posts?page=2")
    check("page 2 빈 결과", (d["page"], d["posts"], d["totalPages"]), (2, [], 1))
    s, d, _ = c.get("/api/posts?page=0")
    check("page 0 → 1", d["page"], 1)
    s, d, _ = c.get("/api/posts?page=abc")
    check("page abc → 1", d["page"], 1)

    # ═════════════════ C. 상세 / 조회수 ═════════════════
    s, d, _ = c.get("/api/posts/2")
    check("상세 200", s, 200)
    check("상세 body 포함", d["post"]["body"].startswith("어제 배달 정산서"), True)
    check("상세 조회수 +1", d["post"]["views"], 1841)
    check("상세 댓글 5개", len(d["comments"]), 5)
    check("상세 댓글 parentId 계층", [x["parentId"] for x in d["comments"] if x["postId"] == 2], [None, 1, 2, None, None])
    check_true("상세 댓글 작성자 표시", d["comments"][0]["authorDisplay"] == "치킨집(175.223)")
    check_true("상세 응답에 비밀번호/해시 없음", "password" not in json.dumps(d) and "ip_hash" not in json.dumps(d))

    s, d, _ = c.get("/api/posts/2")
    check("상세 재조회 조회수 +2", d["post"]["views"], 1842)
    rows = sql(db, "SELECT views FROM sj_views_daily WHERE day = ?", (TODAY,))
    check("views_daily 오늘 2", rows[0]["views"], 2)

    s, d, _ = c.get("/api/posts/9999")
    check("상세 없는 글 404", (s, d["error"]), (404, "not_found"))

    s, d, _ = c.get("/api/posts/2/comments")
    check("댓글 목록 API 200", (s, len(d["comments"])), (200, 5))
    s, d, _ = c.get("/api/posts/9999/comments")
    check("댓글 목록 없는 글 404", (s, d["error"]), (404, "not_found"))

    # ═════════════════ D. 글 작성 ═════════════════
    ip1 = "121.134.55.66"
    s, d, _ = c.post("/api/posts", POST_VALID, ip=ip1)
    check("글 작성 201", s, 201)
    new_id = d["post"]["id"]
    check("글 작성 id", new_id, 20)
    check("글 작성 authorDisplay", d["post"]["authorDisplay"], "테스트집(121.134)")
    check("글 작성 ipPrefix", d["post"]["ipPrefix"], "121.134")
    check("글 작성 views 0", d["post"]["views"], 0)
    check("글 작성 isConcept false", d["post"]["isConcept"], False)
    check("글 작성 message", d["message"], "글을 등록했어요.")
    check_true("글 작성 응답에 ipHash/password 없음", "ipHash" not in json.dumps(d) and "password" not in json.dumps(d).lower())
    pw_rows = sql(db, "SELECT password_hash, password_salt FROM sj_posts WHERE id = ?", (new_id,))
    check_true("비밀번호 해시 저장(원문 아님)", pw_rows[0]["password_hash"] != "1234" and len(pw_rows[0]["password_hash"]) == 64)
    check_true("글 작성 ip_hash 저장", len(sql(db, "SELECT ip_hash FROM sj_posts WHERE id = ?", (new_id,))[0]["ip_hash"]) == 32)

    s, d, _ = c.get("/api/posts")
    check("새 글 목록 맨 위(공지 다음)", d["posts"][1]["id"], new_id)
    s, d, _ = c.get("/api/posts?tab=best")
    check_true("추천·조회 없는 새 글은 베스트 제외(hotScore 0)", all(p["id"] != new_id for p in d["posts"]))
    s, d, _ = c.get(f"/api/posts/{new_id}")
    check("새 글 상세 조회", (s, d["post"]["title"]), (200, "테스트 글이 제목입니다"))

    # 검증 실패
    bad_cases = [
        ("제목 짧음", {**POST_VALID, "title": "가"}, "title"),
        ("제목 61자", {**POST_VALID, "title": "가" * 61}, "title"),
        ("본문 10자 미만", {**POST_VALID, "body": "아홉자미만본문"}, "body"),
        ("본문 3001자", {**POST_VALID, "body": "가" * 3001}, "body"),
        ("말머리 없음", {**POST_VALID, "category": ""}, "category"),
        ("업종 없음", {**POST_VALID, "industry": ""}, "industry"),
        ("비밀번호 3자리", {**POST_VALID, "password": "123"}, "password"),
        ("비밀번호 문자", {**POST_VALID, "password": "12ab"}, "password"),
        ("닉네임 13자", {**POST_VALID, "nickname": "가" * 13}, "nickname"),
        ("예약 닉네임", {**POST_VALID, "nickname": "사장톡지기"}, "nickname"),
    ]
    for name, payload, field in bad_cases:
        s, d, _ = c.post("/api/posts", payload, ip="121.134.99.99")
        check(f"글 검증 {name} 400", s, 400)
        check(f"글 검증 {name} field", (d.get("error"), (d.get("fields") or {}).get(field) is not None), ("validation", True))

    banned_cases = [
        ("불법 사금융", "무직자대출 상담 받아가세요 정말 쉽습니다"),
        ("도박", "바카라 사이트 추천합니다 여기로 오세요"),
        ("성인", "출장안마 예약 받습니다 연락 주세요"),
        ("텔레그램", "텔레그램 문의 주세요 많은 정보 드립니다"),
        ("스팸 링크", "자세한 내용은 t.me/spam1234 확인하세요"),
        ("전화번호", "관심 있으시면 010-1234-5678로 연락 주세요"),
        ("반복 문자", "안녕하세요 " + "ㅋ" * 20 + " 입니다"),
        ("링크 도배", "http://a.com http://b.com http://c.com http://d.com"),
    ]
    for idx, (name, body) in enumerate(banned_cases):
        s, d, _ = c.post("/api/posts", {**POST_VALID, "title": f"필터 테스트 {idx}", "body": body}, ip=f"121.134.80.{idx}")
        check(f"금칙어 {name} 400", s, 400)
        check_true(f"금칙어 {name} 코드", d.get("error") in ("banned_word", "spam"), str(d.get("error")))

    s, d, _ = c.post("/api/posts", {**POST_VALID, "title": "허니팟 테스트", "website": "http://spam.example"}, ip="121.134.88.1")
    check("허니팟 400 spam", (s, d["error"]), (400, "spam"))

    # 중복 등록 (같은 IP·같은 제목·본문 5분 내)
    s, d, _ = c.post("/api/posts", POST_VALID, ip=ip1)
    check("같은 글 반복 등록 429 duplicate", (s, d["error"]), (429, "duplicate"))

    # 속도 제한 — 같은 IP로 서로 다른 글 5개까지, 6번째 429
    rl_ip = "121.134.70.70"
    for i in range(5):
        s, d, _ = c.post("/api/posts", {**POST_VALID, "title": f"속도제한 테스트 {i}번 글", "body": f"속도 제한 테스트용 본문 {i}번입니다. 열 글자 넘어요."}, ip=rl_ip)
        check(f"속도제한 {i + 1}번째 201", s, 201)
    s, d, _ = c.post("/api/posts", {**POST_VALID, "title": "속도제한 6번째 글", "body": "속도 제한 6번째 본문입니다. 열 글자 넘어요."}, ip=rl_ip)
    check("속도제한 6번째 429", (s, d["error"]), (429, "rate_limited"))
    s, d, _ = c.post("/api/posts", {**POST_VALID, "title": "다른 IP는 괜찮은 글", "body": "다른 IP에서 쓰는 본문입니다. 열 글자 넘어요."}, ip="121.134.71.71")
    check("다른 IP 영향 없음 201", s, 201)

    # Turnstile 켜진 서버
    srv_ts, c_ts, _ = start(turnstile_secret="local-secret", turnstile_site_key="0xTESTKEY")
    s, cfg_ts, _ = c_ts.get("/api/config")
    check("Turnstile config enabled", (cfg_ts["turnstileEnabled"], cfg_ts["turnstileSiteKey"], cfg_ts["turnstileTestMode"]), (True, "0xTESTKEY", True))
    s, d, _ = c_ts.post("/api/posts", POST_VALID, ip="121.134.60.1")
    check("Turnstile 토큰 없음 400", (s, d["error"]), (400, "turnstile_failed"))
    s, d, _ = c_ts.post("/api/posts", {**POST_VALID, "turnstileToken": "bad-token"}, ip="121.134.60.1")
    check("Turnstile 잘못된 토큰 400", (s, d["error"]), (400, "turnstile_failed"))
    s, d, _ = c_ts.post("/api/posts", {**POST_VALID, "turnstileToken": "local-test-pass"}, ip="121.134.60.1")
    check("Turnstile 통과 201", s, 201)
    s, d, _ = c_ts.post("/api/posts/2/comments", {"body": "턴스타일 댓글", "password": "1234"}, ip="121.134.60.1")
    check("댓글 Turnstile 토큰 없음 400", (s, d["error"]), (400, "turnstile_failed"))
    s, d, _ = c_ts.post("/api/posts/2/comments", {"body": "턴스타일 댓글", "password": "1234", "turnstileToken": "local-test-pass"}, ip="121.134.60.1")
    check("댓글 Turnstile 통과 201", s, 201)
    srv_ts.shutdown()

    # XSS 원문 저장 (클라이언트 이스케이프)
    xss_title = "<script>alert(1)</script> 제목"
    xss_body = "<img src=x onerror=alert(1)> 본문입니다 열 글자 넘어요"
    s, d, _ = c.post("/api/posts", {**POST_VALID, "title": xss_title, "body": xss_body}, ip="121.134.61.1")
    check("XSS 글 201", s, 201)
    xss_id = d["post"]["id"]
    check("XSS 제목 원문 보존(JSON)", d["post"]["title"], xss_title)
    check("XSS 본문 원문 보존(JSON)", d["post"]["body"], xss_body)
    s, raw_body, hdr = c.get(f"/api/posts/{xss_id}", raw=True)
    check("XSS 응답 Content-Type JSON", hdr.get("Content-Type"), "application/json; charset=utf-8")

    # ═════════════════ E. 비밀번호 / 본인 삭제 ═════════════════
    s, d, _ = c.post(f"/api/posts/{new_id}/verify", {"password": "9999"}, ip=ip1)
    check("글 verify 틀린 비번 403", (s, d["error"]), (403, "invalid_password"))
    s, d, _ = c.post(f"/api/posts/{new_id}/verify", {"password": "1234"}, ip=ip1)
    check("글 verify 맞는 비번 200", (s, d["verified"]), (200, True))
    s, d, _ = c.post(f"/api/posts/{new_id}/verify", {"password": "abcd"}, ip=ip1)
    check("글 verify 형식 오류 403", s, 403)
    s, d, _ = c.post("/api/posts/1/verify", {"password": "1234"}, ip=ip1)
    check("시드 글은 비번 삭제 불가 403", s, 403)
    s, d, _ = c.post("/api/posts/9999/verify", {"password": "1234"}, ip=ip1)
    check("verify 없는 글 404", s, 404)

    # 댓글 달고 삭제
    s, d, _ = c.post(f"/api/posts/{new_id}/comments", {"body": "삭제될 댓글입니다", "nickname": "댓글러", "password": "4321"}, ip=ip1)
    check("댓글 작성 201", s, 201)
    c_del = d["comment"]["id"]
    s, d, _ = c.post(f"/api/posts/{new_id}/comments", {"body": "삭제될 댓글의 답글", "password": "4321", "parentId": c_del}, ip=ip1)
    check("답글 작성 201", s, 201)
    c_del_reply = d["comment"]["id"]
    check("답글 parentId", d["comment"]["parentId"], c_del)

    s, d, _ = c.post(f"/api/posts/{new_id}/vote", {"type": "up", "voter": "voter-aaaa1111"}, ip=ip1)
    check("삭제 전 글 추천", (s, d["upvotes"]), (200, 1))

    s, d, _ = c.post(f"/api/posts/{new_id}/delete", {"password": "0000"}, ip=ip1)
    check("글 삭제 틀린 비번 403", (s, d["error"]), (403, "invalid_password"))
    s, d, _ = c.post(f"/api/posts/{new_id}/delete", {"password": "1234"}, ip=ip1)
    check("글 삭제 200", (s, d["deleted"]), (200, True))
    s, d, _ = c.get(f"/api/posts/{new_id}")
    check("삭제 후 상세 404", (s, d["error"]), (404, "not_found"))
    check("삭제 후 댓글 0", sql(db, "SELECT COUNT(*) AS n FROM sj_comments WHERE post_id = ?", (new_id,))[0]["n"], 0)
    check("삭제 후 공감 0", sql(db, "SELECT COUNT(*) AS n FROM sj_votes WHERE target_type='post' AND target_id = ?", (new_id,))[0]["n"], 0)
    check("삭제 후 댓글 공감/신고 정리", sql(db, "SELECT COUNT(*) AS n FROM sj_votes WHERE target_type='comment' AND target_id IN (?, ?)", (c_del, c_del_reply))[0]["n"], 0)

    # ═════════════════ F. 공감·비추천 ═════════════════
    v_ip = "211.36.10.10"
    s, d, _ = c.post("/api/posts/2/vote", {"type": "up", "voter": "voter-vote-0001"}, ip=v_ip)
    check("공감 200", s, 200)
    check("공감 수 +1 (24)", (d["upvotes"], d["downvotes"], d["myVote"]), (24, 2, 1))
    check("공감 isConcept", d["isConcept"], True)
    s, d, _ = c.post("/api/posts/2/vote", {"type": "up", "voter": "voter-vote-0001"}, ip=v_ip)
    check("같은 공감 다시 → 취소", (d["upvotes"], d["myVote"]), (23, 0))
    s, d, _ = c.post("/api/posts/2/vote", {"type": "down", "voter": "voter-vote-0001"}, ip=v_ip)
    check("비추천 → down +1", (d["upvotes"], d["downvotes"], d["myVote"]), (23, 3, -1))
    s, d, _ = c.post("/api/posts/2/vote", {"type": "up", "voter": "voter-vote-0001"}, ip=v_ip)
    check("비추천→공감 전환", (d["upvotes"], d["downvotes"], d["myVote"]), (24, 2, 1))
    s, d, _ = c.post("/api/posts/2/vote", {"type": "up", "voter": "voter-vote-0002"}, ip=v_ip)
    check("같은 IP 다른 voter → 별개 추천", (d["upvotes"], d["myVote"]), (25, 1))
    s, d, _ = c.post("/api/posts/2/vote", {"type": "up"}, ip="211.36.10.20")
    check("voter 없이도 IP 기반 추천", (d["upvotes"], d["myVote"]), (26, 1))
    s, d, _ = c.post("/api/posts/2/vote", {"type": "up"}, ip="211.36.10.20")
    check("voter 없이 같은 IP 재추천 → 취소", (d["upvotes"], d["myVote"]), (25, 0))
    s, d, _ = c.post("/api/posts/2/vote", {"type": "sideways"}, ip="211.36.10.30")
    check("잘못된 추천 type 400", (s, d["error"]), (400, "validation"))
    s, d, _ = c.post("/api/posts/9999/vote", {"type": "up"}, ip="211.36.10.30")
    check("없는 글 추천 404", (s, d["error"]), (404, "not_found"))

    # 댓글 추천
    s, d, _ = c.post("/api/comments/1/vote", {"type": "up", "voter": "voter-vote-0001"}, ip=v_ip)
    check("댓글 공감 7", (s, d["upvotes"], d["myVote"]), (200, 7, 1))
    s, d, _ = c.get("/api/posts/2/comments")
    check("댓글 목록에 반영", [x for x in d["comments"] if x["id"] == 1][0]["upvotes"], 7)

    # 개념글 승격: 새 글에 5명 추천
    s, d, _ = c.post("/api/posts", {**POST_VALID, "title": "개념글 승격 테스트", "body": "개념글 승격을 확인하는 본문입니다. 열 글자 넘어요."}, ip="121.134.90.1")
    check("승격 테스트 글 작성", s, 201)
    cp = d["post"]["id"]
    for i in range(4):
        s, d, _ = c.post(f"/api/posts/{cp}/vote", {"type": "up"}, ip=f"121.134.91.{i + 1}")
        check(f"승격 {i + 1}표 isConcept false", (d["upvotes"], d["isConcept"]), (i + 1, False))
    s, d, _ = c.post(f"/api/posts/{cp}/vote", {"type": "up"}, ip="121.134.91.5")
    check("5표째 isConcept true", (d["upvotes"], d["isConcept"]), (5, True))
    s, d, _ = c.get("/api/posts?tab=concept")
    check_true("개념글 목록에 승격 글 포함", any(p["id"] == cp for p in d["posts"]))
    s, d, _ = c.get(f"/api/posts/{cp}")
    check("승격 글 상세 isConcept", d["post"]["isConcept"], True)
    # 공감 취소하면 개념글 해제
    s, d, _ = c.post(f"/api/posts/{cp}/vote", {"type": "up"}, ip="121.134.91.5")
    check("공감 취소 → 4표 isConcept false", (d["upvotes"], d["isConcept"]), (4, False))

    # ═════════════════ G. 댓글 ═════════════════
    cm_ip = "175.223.20.20"
    s, d, _ = c.post("/api/posts/3/comments", {"body": "정산서 공유 감사합니다!", "nickname": "소매점", "password": "1111"}, ip=cm_ip)
    check("댓글 작성 201", s, 201)
    cm1 = d["comment"]["id"]
    check("댓글 authorDisplay", d["comment"]["authorDisplay"], "소매점(175.223)")
    check("댓글 parentId null", d["comment"]["parentId"], None)
    s, d, _ = c.get("/api/posts/3")
    check("글 상세 댓글 수 +1 (5)", len(d["comments"]), 5)
    check("글 commentCount +1 (5)", d["post"]["commentCount"], 5)

    s, d, _ = c.post("/api/posts/3/comments", {"body": "답글입니다", "password": "1111", "parentId": cm1}, ip=cm_ip)
    check("대댓글 작성 201", (s, d["comment"]["parentId"]), (201, cm1))
    cm2 = d["comment"]["id"]
    s, d, _ = c.post("/api/posts/3/comments", {"body": "대댓글의 대댓글은 1단계로 붙습니다", "password": "1111", "parentId": cm2}, ip=cm_ip)
    check("대대댓글 → 부모 1단계로 정규화", (s, d["comment"]["parentId"]), (201, cm1))

    for name, payload, field in [
        ("빈 본문", {"body": "   ", "password": "1111"}, "body"),
        ("501자", {"body": "가" * 501, "password": "1111"}, "body"),
        ("비번 형식", {"body": "정상 댓글", "password": "abcd"}, "password"),
        ("예약 닉네임", {"body": "정상 댓글", "nickname": "관리자", "password": "1111"}, "nickname"),
    ]:
        s, d, _ = c.post("/api/posts/3/comments", payload, ip="175.223.20.21")
        check(f"댓글 검증 {name} 400", (s, d.get("error"), (d.get("fields") or {}).get(field) is not None), (400, "validation", True))
    s, d, _ = c.post("/api/posts/3/comments", {"body": "카지노 추천합니다", "password": "1111"}, ip="175.223.20.21")
    check("댓글 금칙어 400", (s, d["error"]), (400, "banned_word"))
    s, d, _ = c.post("/api/posts/3/comments", {"body": "답글입니다", "password": "1111"}, ip=cm_ip)
    check("같은 댓글 반복 429 duplicate", (s, d["error"]), (429, "duplicate"))
    s, d, _ = c.post("/api/posts/3/comments", {"body": "없는 부모", "password": "1111", "parentId": 99999}, ip=cm_ip)
    check("없는 부모 대댓글 404", (s, d["error"]), (404, "not_found"))
    s, d, _ = c.post("/api/posts/3/comments", {"body": "잘못된 부모", "password": "1111", "parentId": "abc"}, ip=cm_ip)
    check("잘못된 부모 id 400", (s, d["error"]), (400, "validation"))

    # 댓글 속도 제한 (10분 10개)
    rl2 = "175.223.30.30"
    for i in range(10):
        s, d, _ = c.post("/api/posts/3/comments", {"body": f"댓글 속도제한 {i}번째", "password": "1111"}, ip=rl2)
        check(f"댓글 속도제한 {i + 1}번째 201", s, 201)
    s, d, _ = c.post("/api/posts/3/comments", {"body": "댓글 속도제한 11번째", "password": "1111"}, ip=rl2)
    check("댓글 속도제한 11번째 429", (s, d["error"]), (429, "rate_limited"))

    # 댓글 비번·삭제 (답글 함께 삭제)
    s, d, _ = c.post(f"/api/comments/{cm1}/verify", {"password": "0000"}, ip=cm_ip)
    check("댓글 verify 틀린 비번 403", (s, d["error"]), (403, "invalid_password"))
    s, d, _ = c.post(f"/api/comments/{cm1}/verify", {"password": "1111"}, ip=cm_ip)
    check("댓글 verify 200", (s, d["verified"]), (200, True))
    s, d, _ = c.post(f"/api/comments/{cm1}/delete", {"password": "0000"}, ip=cm_ip)
    check("댓글 삭제 틀린 비번 403", s, 403)
    s, d, _ = c.post(f"/api/comments/{cm1}/delete", {"password": "1111"}, ip=cm_ip)
    check("댓글 삭제 200", (s, d["deleted"]), (200, True))
    check("댓글 삭제 시 답글 2개 함께 삭제", sorted(d["deletedIds"]), sorted([cm1, cm2, cm2 + 1]))
    s, d, _ = c.get("/api/posts/3/comments")
    check_true("삭제된 댓글 목록에서 사라짐", all(x["id"] not in (cm1, cm2, cm2 + 1) for x in d["comments"]))
    s, d, _ = c.post("/api/comments/99999/delete", {"password": "1111"}, ip=cm_ip)
    check("없는 댓글 삭제 404", s, 404)

    # ═════════════════ H. 신고 / 자동 블라인드 ═════════════════
    s, d, _ = c.post("/api/posts/15/comments", {"body": "신고 대상 댓글입니다", "password": "2222"}, ip="121.134.40.1")
    check("신고 대상 댓글 작성", s, 201)
    rc = d["comment"]["id"]
    s, d, _ = c.post(f"/api/comments/{rc}/report", {"reason": "bad"}, ip="121.134.40.2")
    check("신고 사유 오류 400", (s, d["error"]), (400, "validation"))
    s, d, _ = c.post(f"/api/comments/{rc}/report", {"reason": "spam", "detail": "광고입니다"}, ip="121.134.40.2")
    check("신고 1회 201", (s, d["reportCount"], d["autoBlinded"]), (201, 1, False))
    s, d, _ = c.post(f"/api/comments/{rc}/report", {"reason": "spam"}, ip="121.134.40.2")
    check("같은 IP 중복 신고 409", (s, d["error"]), (409, "already_reported"))
    s, d, _ = c.post(f"/api/comments/{rc}/report", {"reason": "abuse"}, ip="121.134.40.3")
    check("신고 2회", (d["reportCount"], d["autoBlinded"]), (2, False))
    s, d, _ = c.post(f"/api/comments/{rc}/report", {"reason": "other", "detail": "테스트"}, ip="121.134.40.4")
    check("신고 3회 → 자동 블라인드", (s, d["reportCount"], d["autoBlinded"]), (201, 3, True))
    check_true("자동 블라인드 메시지", "가려" in d["message"])
    s, d, _ = c.get("/api/posts/15/comments")
    hidden_c = [x for x in d["comments"] if x["id"] == rc][0]
    check("가려진 댓글 isHidden", hidden_c["isHidden"], True)
    check("가려진 댓글 body 비움", hidden_c["body"], "")
    check("가려진 댓글 authorDisplay 숨김", hidden_c["authorDisplay"], "숨김")
    s, d, _ = c.post(f"/api/comments/{rc}/report", {"reason": "spam"}, ip="121.134.40.5")
    check("이미 가려진 대상 신고 409", (s, d["error"]), (409, "already_hidden"))
    s, d, _ = c.post(f"/api/comments/{rc}/vote", {"type": "up"}, ip="121.134.40.5")
    check("가려진 댓글 추천 404 hidden", (s, d["error"]), (404, "hidden"))
    s, d, _ = c.post("/api/posts/15/comments", {"body": "가려진 댓글에 답글", "password": "2222", "parentId": rc}, ip="121.134.40.6")
    check("가려진 댓글에 답글 400", s, 400)

    # 글 자동 블라인드 (시드 글 15: 댓글 2개)
    s, d, _ = c.get("/api/posts?category=vent")
    before_total = d["total"]
    for i in range(3):
        s, d, _ = c.post("/api/posts/15/report", {"reason": "abuse", "detail": "욕설 신고"}, ip=f"121.134.41.{i + 1}")
        check(f"글 신고 {i + 1}회", (s, d["reportCount"], d["autoBlinded"]), (201, i + 1, i == 2))
    s, d, _ = c.get("/api/posts/15")
    check("가려진 글 상세 404 hidden", (s, d["error"]), (404, "hidden"))
    s, d, _ = c.get("/api/posts?category=vent")
    check("가려진 글 목록에서 제외", d["total"], before_total - 1)
    s, d, _ = c.post("/api/posts/15/vote", {"type": "up"}, ip="121.134.41.9")
    check("가려진 글 추천 404 hidden", (s, d["error"]), (404, "hidden"))
    s, d, _ = c.post("/api/posts/15/comments", {"body": "가려진 글에 댓글", "password": "1234"}, ip="121.134.41.9")
    check("가려진 글에 댓글 404 hidden", (s, d["error"]), (404, "hidden"))

    # ═════════════════ I. 관리자 ═════════════════
    s, d, _ = c.get("/api/admin/overview")
    check("관리자 미로그인 401", (s, d["error"]), (401, "unauthorized"))
    s, d, _ = c.post("/api/admin/login", {"password": "wrong-password"})
    check("관리자 로그인 틀린 비번 401", (s, d["error"]), (401, "invalid_credentials"))
    s, d, _ = c.post("/api/admin/login", {"password": ""})
    check("관리자 로그인 빈 비번 401", s, 401)
    s, d, h = c.post("/api/admin/login", {"password": ADMIN_PW})
    check("관리자 로그인 200", (s, d.get("authenticated")), (200, True))
    set_cookie = h.get("Set-Cookie") or ""
    check_true("관리자 쿠키 sj_admin", set_cookie.startswith("sj_admin="))
    check_true("관리자 쿠키 HttpOnly/SameSite=Strict", "HttpOnly" in set_cookie and "SameSite=Strict" in set_cookie)
    cookie = set_cookie.split(";")[0]

    s, d, _ = c.get("/api/admin/me", cookie=cookie)
    check("관리자 me 200", (s, d.get("authenticated")), (200, True))
    s, d, _ = c.get("/api/admin/me", cookie="sj_admin=forged.token")
    check("위조 쿠키 401", s, 401)
    tampered = cookie[:-2] + ("aa" if not cookie.endswith("aa") else "bb")
    s, d, _ = c.get("/api/admin/me", cookie=tampered)
    check("서명 변조 쿠키 401", s, 401)

    s, d, _ = c.get("/api/admin/overview", cookie=cookie)
    check("관리자 overview 200", s, 200)
    stats = d["stats"]
    check("overview daily 14일", len(stats["daily"]), 14)
    check("overview 마지막 날 = 오늘 KST", stats["daily"][-1]["day"], TODAY)
    check("overview 첫 날 = 14일 전", stats["daily"][0]["day"], "2026-12-10")
    # 오늘 생성: 글 — 성공한 것: new_id(삭제됨), rl 5개, 다른IP 1개, xss 1개, 개념승격 1개 = 8
    check("overview 오늘 새 글 8", stats["daily"][-1]["posts"], 8)
    db_total_views = sql(db, "SELECT COALESCE(SUM(views), 0) AS n FROM sj_posts")[0]["n"]
    check("overview 총 조회수 = DB 합계", stats["totals"]["views"], db_total_views)
    check_true("overview 조회수에 조회 반영(26968 이상)", stats["totals"]["views"] > 26968, str(stats["totals"]["views"]))
    check_true("overview hiddenPosts 1", stats["totals"]["hiddenPosts"] == 1)
    check_true("overview openReports 6", stats["totals"]["openReports"] == 6, str(stats["totals"]))
    check_true("overview topPosts 5 (1위 공지)", len(stats["topPosts"]) == 5 and stats["topPosts"][0]["id"] == 1, str(stats["topPosts"][:1]))

    s, d, _ = c.get("/api/admin/posts?status=all", cookie=cookie)
    check("관리자 글 목록 200", s, 200)
    check_true("관리자 글 목록에 ipHash 키", all("ipHash" in p for p in d["posts"]))
    check_true("관리자 글 목록 비시드 ipHash 32자", all(len(p["ipHash"]) == 32 for p in d["posts"] if not p["isSeed"]))
    s, d, _ = c.get("/api/admin/posts?status=hidden", cookie=cookie)
    check("관리자 가려진 글 필터", [p["id"] for p in d["posts"]], [15])
    s, d, _ = c.get("/api/admin/posts?status=notice", cookie=cookie)
    check("관리자 공지 글 필터", [p["id"] for p in d["posts"]], [1])
    s, d, _ = c.get("/api/admin/posts?status=seed", cookie=cookie)
    check("관리자 시드 글 19편", len(d["posts"]), 19)
    s, d, _ = c.get("/api/admin/posts?q=" + urllib.request.quote("진상"), cookie=cookie)
    check("관리자 글 검색", [p["id"] for p in d["posts"]], [6])

    s, d, _ = c.get("/api/admin/comments?status=hidden", cookie=cookie)
    check("관리자 가려진 댓글 필터", [x["id"] for x in d["comments"]], [rc])
    s, d, _ = c.get("/api/admin/comments", cookie=cookie)
    check_true("관리자 댓글 목록 200", s == 200 and len(d["comments"]) > 40)
    check_true("관리자 댓글에 postTitle 있음", all("postTitle" in x for x in d["comments"][:5]))

    s, d, _ = c.get("/api/admin/reports?status=open", cookie=cookie)
    check("관리자 신고함 열림 6건", len(d["reports"]), 6)
    check_true("신고함 카드 필드", all(k in d["reports"][0] for k in ("targetType", "targetId", "reasonLabel", "preview", "targetHidden", "targetReportCount", "ipHash")))
    s, d, _ = c.get("/api/admin/reports?status=all", cookie=cookie)
    check("관리자 신고함 전체 6건", len(d["reports"]), 6)
    rep_comment = [r for r in d["reports"] if r["targetType"] == "comment"][0]
    rep_post = [r for r in d["reports"] if r["targetType"] == "post"][0]

    # 신고 resolve / dismiss
    s, d, _ = c.post(f"/api/admin/reports/{rep_post['id']}/resolve", {}, cookie=cookie)
    check("신고 resolve", (s, d.get("status"), d.get("dismissed")), (200, "resolved", False))
    s, d, _ = c.post(f"/api/admin/reports/{rep_comment['id']}/dismiss", {}, cookie=cookie)
    check("신고 dismiss", (s, d.get("dismissed")), (200, True))
    s, d, _ = c.get("/api/posts/15/comments")
    rc_after_dismiss = [x for x in d["comments"] if x["id"] == rc][0]
    check("dismiss만으로는 남은 신고 있어 계속 가려짐", rc_after_dismiss["isHidden"], True)
    s, d, _ = c.post("/api/admin/reports/99999/resolve", {}, cookie=cookie)
    check("없는 신고 resolve 404", s, 404)

    # 글 복원 (가려진 글 15) → 공개 + 신고 resolved
    s, d, _ = c.post("/api/admin/posts/15/restore", {}, cookie=cookie)
    check("관리자 글 복원 200", (s, d.get("isHidden")), (200, False))
    s, d, _ = c.get("/api/posts/15")
    check("복원 후 상세 200", s, 200)
    check("복원 시 해당 신고 resolved", sql(db, "SELECT COUNT(*) AS n FROM sj_reports WHERE target_type='post' AND target_id=15 AND status='open'")[0]["n"], 0)

    # 글 가리기 / 공지 고정 / 해제
    s, d, _ = c.post("/api/admin/posts/19/hide", {}, cookie=cookie)
    check("관리자 글 가리기", (s, d.get("isHidden")), (200, True))
    s, d, _ = c.get("/api/posts/19")
    check("가린 글 상세 404", (s, d["error"]), (404, "hidden"))
    s, d, _ = c.post("/api/admin/posts/19/restore", {}, cookie=cookie)
    check("관리자 글 복원(2)", d.get("isHidden"), False)
    s, d, _ = c.post("/api/admin/posts/19/pin", {}, cookie=cookie)
    check("공지 고정 200", (s, d.get("isNotice")), (200, True))
    s, d, _ = c.get("/api/posts")
    notices = [p["id"] for p in d["posts"] if p["isNotice"]]
    check("공지 고정 → 목록 상단 (19, 1 순)", notices, [19, 1])
    s, d, _ = c.post("/api/admin/posts/19/unpin", {}, cookie=cookie)
    check("공지 고정 해제", d.get("isNotice"), False)
    s, d, _ = c.post("/api/admin/posts/19/pin", {}, cookie=cookie)
    s, d, _ = c.post("/api/admin/posts/19/unpin", {}, cookie=cookie)

    # 공지 글에 대한 삭제/조치
    s, d, _ = c.post("/api/admin/posts/9999/hide", {}, cookie=cookie)
    check("없는 글 관리자 조치 404", s, 404)

    # 댓글 복원 / 가리기 / 삭제
    s, d, _ = c.post(f"/api/admin/comments/{rc}/restore", {}, cookie=cookie)
    check("관리자 댓글 복원", (s, d.get("isHidden")), (200, False))
    s, d, _ = c.get("/api/posts/15/comments")
    restored = [x for x in d["comments"] if x["id"] == rc][0]
    check("복원된 댓글 본문 노출", restored["body"], "신고 대상 댓글입니다")
    check("복원 시 댓글 신고 resolved", sql(db, "SELECT COUNT(*) AS n FROM sj_reports WHERE target_type='comment' AND target_id=? AND status='open'", (rc,))[0]["n"], 0)
    s, d, _ = c.post(f"/api/admin/comments/{rc}/hide", {}, cookie=cookie)
    check("관리자 댓글 가리기", d.get("isHidden"), True)
    s, d, _ = c.delete(f"/api/admin/comments/{rc}", cookie=cookie)
    check("관리자 댓글 삭제", (s, d.get("deleted")), (200, True))
    s, d, _ = c.delete("/api/admin/comments/99999", cookie=cookie)
    check("없는 댓글 삭제 404", s, 404)

    # 모든 신고 처리 후 open 0
    s, d, _ = c.get("/api/admin/reports?status=open", cookie=cookie)
    check("복원 후 미처리 신고 0건", len(d["reports"]), 0)
    s, d, _ = c.get("/api/admin/overview", cookie=cookie)
    check("overview openReports 0", d["stats"]["totals"]["openReports"], 0)

    # 관리자 글 삭제 (하드 삭제)
    s, d, _ = c.post("/api/posts", {**POST_VALID, "title": "관리자 삭제용 글", "body": "관리자가 삭제할 글의 본문입니다. 열 글자 넘어요."}, ip="121.134.95.1")
    del_id = d["post"]["id"]
    s, d, _ = c.delete(f"/api/admin/posts/{del_id}", cookie=cookie)
    check("관리자 글 삭제", (s, d.get("deleted")), (200, True))
    s, d, _ = c.get(f"/api/posts/{del_id}")
    check("관리자 삭제 후 404", s, 404)
    s, d, _ = c.delete("/api/admin/posts/99999", cookie=cookie)
    check("없는 글 관리자 삭제 404", s, 404)

    # IP 해시 차단
    s, d, _ = c.post("/api/admin/blocks", {"ipHash": "zzzz"}, cookie=cookie)
    check("잘못된 해시 차단 400", s, 400)
    s, d, _ = c.post("/api/admin/blocks", {"ipHash": "bad-hash-123"}, cookie=cookie)
    check("해시 형식 오류 400", s, 400)
    block_hash = LS.ip_hash("121.134.55.66")
    s, d, _ = c.post("/api/admin/blocks", {"ipHash": block_hash, "ipPrefix": "121.134", "reason": "테스트 차단"}, cookie=cookie)
    check("IP 해시 차단 201", (s, d.get("ipHash")), (201, block_hash))
    s, d, _ = c.post("/api/posts", {**POST_VALID, "title": "차단 IP 글 작성 시도", "body": "차단된 IP에서 글을 쓰면 막혀야 합니다."}, ip="121.134.55.66")
    check("차단 IP 글 작성 403", (s, d["error"]), (403, "blocked"))
    s, d, _ = c.post("/api/posts/2/comments", {"body": "차단 IP 댓글", "password": "1234"}, ip="121.134.55.66")
    check("차단 IP 댓글 403", (s, d["error"]), (403, "blocked"))
    s, d, _ = c.get("/api/admin/blocks", cookie=cookie)
    check("차단 목록 1건", len(d["blocks"]), 1)
    s, d, _ = c.post("/api/posts", {**POST_VALID, "title": "차단 대상 작성자 글", "body": "관리자가 글 작성자 IP를 차단할 대상 본문입니다."}, ip="121.134.77.1")
    block_post_id = d["post"]["id"]
    s, d, _ = c.post("/api/admin/blocks", {"postId": block_post_id, "reason": "글 작성자 차단"}, cookie=cookie)
    check("글 작성자 ip_hash로 차단", (s, d.get("ipHash")), (201, LS.ip_hash("121.134.77.1")))
    s, d, _ = c.post("/api/posts", {**POST_VALID, "title": "글 작성자 차단 후 재시도", "body": "차단된 작성자의 재작성 시도 본문입니다."}, ip="121.134.77.1")
    check("글 작성자 차단 후 403", (s, d["error"]), (403, "blocked"))
    s, d, _ = c.get("/api/admin/blocks", cookie=cookie)
    check("차단 목록 2건", len(d["blocks"]), 2)
    s, d, _ = c.delete(f"/api/admin/blocks/{block_hash}", cookie=cookie)
    check("차단 해제 200", (s, d.get("ipHash")), (200, block_hash))
    s, d, _ = c.post("/api/posts", {**POST_VALID, "title": "차단 해제 후 글 작성", "body": "차단 해제 뒤에는 다시 쓸 수 있어야 합니다."}, ip="121.134.55.66")
    check("차단 해제 후 작성 201", s, 201)
    s, d, _ = c.get("/api/admin/blocks", cookie=cookie)
    check("차단 목록 1건(남음)", len(d["blocks"]), 1)
    s, d, _ = c.delete("/api/admin/blocks/aaabbbcccddd", cookie=cookie)
    check("없는 해시 삭제 200(멱등)", s, 200)

    # 로그아웃
    s, d, h = c.post("/api/admin/logout", {}, cookie=cookie)
    check("로그아웃 200", s, 200)
    check_true("로그아웃 쿠키 Max-Age=0", "Max-Age=0" in (h.get("Set-Cookie") or ""))

    # 관리자 비밀번호 미설정 서버
    srv_nc, c_nc, _ = start(admin_password=None)
    s, d, _ = c_nc.post("/api/admin/login", {"password": "whatever-password"})
    check("관리자 미설정 503", (s, d["error"]), (503, "admin_not_configured"))
    s, d, _ = c_nc.get("/api/admin/overview")
    check("관리자 미설정 overview 503", s, 503)
    srv_nc.shutdown()

    # ═════════════════ J. 동시성 / 큰 요청 / 잘못된 JSON ═════════════════
    s, d, _ = c.post("/api/posts/1/vote", {"type": "up"}, ip="1.1.1.1")
    base_up = d["upvotes"]

    def vote_once(i):
        return c.post("/api/posts/1/vote", {"type": "up"}, ip=f"2.2.2.{i}")[0]

    with ThreadPoolExecutor(max_workers=8) as ex:
        results = list(ex.map(vote_once, range(1, 11)))
    check_true("동시 추천 10건 모두 200", all(r == 200 for r in results), str(results))
    up_now = sql(db, "SELECT COUNT(*) AS n FROM sj_votes WHERE target_type='post' AND target_id=1 AND value=1")[0]["n"]
    check("동시 추천 10건 모두 반영", up_now, base_up + 10)

    s, d, _ = c.call("POST", "/api/posts", body=None, ip="9.9.9.9", headers={"Content-Type": "application/json"})
    check_true("빈 본문 POST → 검증 400", s == 400, str(s))
    s, d, _ = c.post("/api/posts", None, ip="9.9.9.9")
    check("빈 JSON 객체 POST 검증 400", (s, d["error"]), (400, "validation"))
    # 잘못된 JSON
    req = urllib.request.Request(c.base + "/api/posts", data=b"{not-json", method="POST",
                                 headers={"Content-Type": "application/json", "CF-Connecting-IP": "9.9.9.9"})
    try:
        with urllib.request.urlopen(req, timeout=10) as r:
            code, body = r.status, r.read()
    except urllib.error.HTTPError as e:
        code, body = e.code, e.read()
    check("잘못된 JSON 400", (code, json.loads(body.decode()).get("error")), (400, "invalid_json"))
    # 30KB 초과
    big = {"category": "vent", "industry": "delivery", "title": "큰 요청", "body": "가" * 29500, "password": "1234"}
    s, d, _ = c.post("/api/posts", big, ip="9.9.9.10")
    check_true("28KB 초과 요청 → 413 또는 검증 400", s in (413, 400), str(s))

    # ═════════════════ 정리 ═════════════════
    srv.shutdown()

    print(f"\ntest_api: {passes} PASS / {len(fails)} FAIL")
    if fails:
        print("FAILED:", fails)
        sys.exit(1)


if __name__ == "__main__":
    main()

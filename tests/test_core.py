#!/usr/bin/env python3
"""🏪 사장톡 — 정적 산출물·시드 데이터·순수 로직 검사.

실행: python3 tests/test_core.py
"""
from __future__ import annotations

import pathlib
import re
import sqlite3
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import local_server as LS  # noqa: E402

PUBLIC = ROOT / "public"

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


def load_db():
    conn = sqlite3.connect(":memory:")
    conn.row_factory = sqlite3.Row
    conn.executescript((ROOT / "schema.sql").read_text(encoding="utf-8"))
    conn.executescript((ROOT / "seed.sql").read_text(encoding="utf-8"))
    return conn


def main():
    index = (PUBLIC / "index.html").read_text(encoding="utf-8")
    app_js = (PUBLIC / "app.js").read_text(encoding="utf-8")
    admin_html = (PUBLIC / "admin.html").read_text(encoding="utf-8")
    admin_js = (PUBLIC / "admin.js").read_text(encoding="utf-8")
    privacy = (PUBLIC / "privacy.html").read_text(encoding="utf-8")
    robots = (PUBLIC / "robots.txt").read_text(encoding="utf-8")
    sitemap = (PUBLIC / "sitemap.xml").read_text(encoding="utf-8")
    fn_js = (ROOT / "functions" / "api" / "[[path]].js").read_text(encoding="utf-8")

    # ── 정적 파일 존재 ──
    for fname in ["index.html", "app.js", "style.css", "admin.html", "admin.js", "admin.css", "privacy.html",
                  "robots.txt", "sitemap.xml", "ads.txt", "_headers", "404.html", "favicon.svg", "og-image.png"]:
        check_true(f"정적 파일 존재 {fname}", (PUBLIC / fname).is_file())

    # og-image 1200×630
    from PIL import Image
    with Image.open(PUBLIC / "og-image.png") as im:
        check("og-image 크기", im.size, (1200, 630))

    # ── index.html head / SEO ──
    check_true("title 사장톡", "<title>사장톡" in index)
    check_true("meta description 있음", bool(re.search(r'<meta name="description" content="[^"]{50,}"', index)))
    check_true("canonical", '<link rel="canonical" href="https://sajang.1yeol.com/">' in index)
    check_true("og:title", 'property="og:title"' in index)
    check_true("og:description", 'property="og:description"' in index)
    check_true("og:url", 'content="https://sajang.1yeol.com/"' in index)
    check_true("og:image", 'content="https://sajang.1yeol.com/og-image.png"' in index)
    check_true("og:image:width 1200", 'property="og:image:width" content="1200"' in index)
    check_true("twitter:card", 'name="twitter:card" content="summary_large_image"' in index)
    check_true("google-adsense-account 메타", 'name="google-adsense-account" content="ca-pub-3132562341790872"' in index)
    check_true("adsbygoogle 로더 1회", index.count("pagead2.googlesyndication.com/pagead/js/adsbygoogle.js") == 1)
    check_true("JSON-LD WebSite", '"@type":"WebSite"' in index and '"name":"사장톡"' in index)
    check_true("lang=ko", '<html lang="ko"' in index)

    # ── 광고 3슬롯 (상단·중간·하단) ──
    slots = LS.ADSENSE_SLOTS
    for key in ("top", "mid", "bottom"):
        sid = slots[key]
        check_true(f"index.html 슬롯 {key} ({sid})", f'data-ad-slot="{sid}"' in index)
        check_true(f"functions JS 슬롯 {key}", sid in fn_js)
        check_true(f"app.js 폴백 슬롯 {key}", sid in app_js)
        if not sid.startswith("__"):
            check_true(f"슬롯 {key} 10자리 숫자", bool(re.match(r"^\d{10}$", sid)), sid)
    check_true("상·중·하 슬롯 서로 다름", len({slots["top"], slots["mid"], slots["bottom"]}) == 3)
    check_true("상단 auto/full-width", 'data-ad-format="auto" data-full-width-responsive="true"' in index)
    check_true("중간 in-article/fluid", 'data-ad-layout="in-article" data-ad-format="fluid"' in index)
    check_true("하단 autorelaxed", 'data-ad-format="autorelaxed"' in index)
    check_true("adsense.js 로더 in index", " crossorigin=\"anonymous\"></script>" in index)
    check_true("unfilled 접기 CSS", 'ins.adsbygoogle[data-ad-status="unfilled"]' in (PUBLIC / "style.css").read_text(encoding="utf-8"))
    check_true("중간 광고는 상세 화면 컨테이너 안", 'id="ad-mid"' in index and "activateMidAd" in app_js)

    # ── 안내 문구 / 위젯 링크 ──
    check_true("개인정보 입력 금지 안내", "개인정보는 글·댓글에 적지 마세요" in index)
    check_true("상호·연락처 안내", "상호·성명·전화번호·계좌번호" in index)
    check_true("krfinanceman 위젯", 'href="https://krfinanceman.com"' in index)
    check_true("welfare 위젯", 'href="https://welfare.1yeol.com"' in index)
    check_true("biz 위젯", 'href="https://biz.1yeol.com"' in index)
    check_true("tax 위젯", 'href="https://tax.1yeol.com"' in index)
    check_true("krfinanceman 1순위", index.index("krfinanceman.com") < index.index("welfare.1yeol.com"))
    check_true("사이드 위젯 제목", "사장님에게 도움되는 곳" in index)

    # ── 탭 / 말머리 / 업종 / 폼 ──
    for label in ["전체글", "개념글", "실시간 베스트"]:
        check_true(f"탭 {label}", label in index)
    for key in LS.CATEGORY_KEYS:
        check_true(f"말머리 {key} {LS.CATEGORIES[key]['label']}", LS.CATEGORIES[key]["label"] in app_js)
        check_true(f"말머리 이모지 {key}", LS.CATEGORIES[key]["emoji"] in app_js)
    for key in LS.INDUSTRY_KEYS:
        check_true(f"업종 {key} {LS.INDUSTRIES[key]}", LS.INDUSTRIES[key] in app_js)
    check_true("글쓰기 폼 id", all(x in index for x in ['id="write-form"', 'id="w-category"', 'id="w-industry"', 'id="w-title"', 'id="w-body"', 'id="w-password"', 'id="w-nickname"']))
    check_true("댓글 폼 id", all(x in index for x in ['id="comment-form"', 'id="c-body"', 'id="c-password"', 'id="c-nickname"']))
    check_true("검색 폼", 'id="search-form"' in index and 'id="search-input"' in index)
    check_true("Turnstile 컨테이너", 'id="write-turnstile"' in index and 'id="comment-turnstile"' in index)
    check_true("허니팟", 'id="w-website"' in index and 'id="c-website"' in index)
    check_true("업종 프리셋 닉네임", all(n in index for n in ["치킨집", "카페사장", "배달만", "미용실"]))
    check_true("신고 모달", 'id="modal"' in index and "openReportModal" in app_js)
    check_true("삭제 비밀번호 모달", "openDeleteModal" in app_js)
    check_true("대댓글 폼", "openReplyForm" in app_js)

    # ── privacy / robots / sitemap / ads.txt / _headers / 404 ──
    check_true("privacy 개인정보처리방침", "<h1>개인정보처리방침</h1>" in privacy)
    check_true("privacy AdSense 고지", "AdSense" in privacy)
    check_true("privacy IP 해시 설명", "IP 해시" in privacy)
    check_true("privacy 개인정보 입력 금지", "개인정보 입력 금지" in privacy)
    check_true("robots sitemap", "Sitemap: https://sajang.1yeol.com/sitemap.xml" in robots)
    check_true("robots /api 차단", "Disallow: /api/" in robots)
    check_true("robots /admin 차단", "Disallow: /admin" in robots)
    check_true("sitemap 2 URL", sitemap.count("<url>") == 2 and "https://sajang.1yeol.com/" in sitemap and "https://sajang.1yeol.com/privacy" in sitemap)
    check("ads.txt", (PUBLIC / "ads.txt").read_text(encoding="utf-8").strip(), "google.com, pub-3132562341790872, DIRECT, f08c47fec0942fa0")
    headers = (PUBLIC / "_headers").read_text(encoding="utf-8")
    check_true("_headers nosniff", "X-Content-Type-Options: nosniff" in headers)
    check_true("_headers api no-store", "/api/*" in headers and "Cache-Control: no-store" in headers)
    check_true("404.html", "404" in (PUBLIC / "404.html").read_text(encoding="utf-8"))
    check_true("admin noindex", 'name="robots" content="noindex, nofollow"' in admin_html)

    # ── admin 화면 ──
    for x in ['id="login-form"', 'id="stat-grid"', 'id="reports-list"', 'id="posts-list"', 'id="comments-list"', 'id="blocks-list"', 'id="stats-tbody"', 'id="block-form"']:
        check_true(f"admin 요소 {x}", x in admin_html)
    check_true("admin.js 관리자 API 호출", all(p in admin_js for p in ["/api/admin/login", "/api/admin/overview", "/api/admin/reports", "/api/admin/posts", "/api/admin/comments", "/api/admin/blocks"]))

    # ── functions/api JS ↔ local_server 상수 일치 ──
    for key in LS.CATEGORY_KEYS:
        check_true(f"JS 말머리 {key}", f"{key}: {{ emoji: '{LS.CATEGORIES[key]['emoji']}', label: '{LS.CATEGORIES[key]['label']}' }}" in fn_js)
    for key in LS.INDUSTRY_KEYS:
        check_true(f"JS 업종 {key}", f"{key}: '{LS.INDUSTRIES[key]}'" in fn_js)
    check_true("JS SITE_URL", f"const SITE_URL = '{LS.SITE_URL}';" in fn_js)
    check_true("JS ADSENSE_CLIENT", f"const ADSENSE_CLIENT = '{LS.ADSENSE_CLIENT}';" in fn_js)
    check_true("JS CONCEPT_MIN_UP 5", "const CONCEPT_MIN_UP = 5;" in fn_js)
    check_true("JS BEST_WINDOW_HOURS 48", "const BEST_WINDOW_HOURS = 48;" in fn_js)
    check_true("JS REPORT_BLIND_THRESHOLD 3", "const REPORT_BLIND_THRESHOLD = 3;" in fn_js)
    check_true("JS env.SAJANG_ADMIN_PASSWORD 사용", "env.SAJANG_ADMIN_PASSWORD" in fn_js)
    check_true("JS env.TURNSTILE_SECRET_KEY 사용", "env.TURNSTILE_SECRET_KEY" in fn_js)
    check_true("JS sj_ 프리픽스 테이블", "sj_posts" in fn_js and "sj_comments" in fn_js and "sj_votes" in fn_js and "sj_reports" in fn_js and "sj_blocks" in fn_js)
    check_true("JS 금칙어 목록 일부 일치", all(w in fn_js for w in ["무직자대출", "바카라", "성인광고", "텔레그램", "t\\.me\\/"]))
    check_true("JS 관리자 쿠키 sj_admin", "const ADMIN_COOKIE = 'sj_admin';" in fn_js)

    # ── 시드 데이터 ──
    conn = load_db()
    posts = conn.execute("SELECT * FROM sj_posts ORDER BY id").fetchall()
    comments = conn.execute("SELECT * FROM sj_comments ORDER BY id").fetchall()
    check("시드 글 수 (공지1+자유18)", len(posts), 19)
    check("시드 공지 1편", sum(1 for p in posts if p["is_notice"] == 1), 1)
    check("시드 글 is_seed=1", sum(1 for p in posts if p["is_seed"] == 1), 19)
    check("시드 댓글 수", len(comments), 41)
    check("시드 댓글 is_seed=1", sum(1 for c in comments if c["is_seed"] == 1), 41)
    reply_count = sum(1 for c in comments if c["parent_id"] is not None)
    check("시드 대댓글 6개", reply_count, 6)
    check("대댓글 부모 post_id 일치", all(
        conn.execute("SELECT post_id FROM sj_comments WHERE id = ?", (c["parent_id"],)).fetchone()[0] == c["post_id"]
        for c in comments if c["parent_id"] is not None
    ), True)
    cats = {p["category"] for p in posts if p["is_notice"] == 0}
    check("시드 말머리 5개 전부", cats, set(LS.CATEGORY_KEYS))
    inds = {p["industry"] for p in posts if p["is_notice"] == 0}
    check_true("시드 업종 5개 이상", len(inds) >= 5, str(inds))
    check("시드 비밀번호 비활성", all(p["password_hash"] == "seed-account-disabled" for p in posts), True)
    check_true("시드 글 제목 2~60자", all(2 <= len(p["title"]) <= 60 for p in posts))
    check_true("시드 글 본문 10~3000자", all(10 <= len(p["body"]) <= 3000 for p in posts))
    check_true("시드 댓글 1~500자", all(1 <= len(c["body"]) <= 500 for c in comments))
    check_true("시드에 전화번호 없음", not any(re.search(r"01[016789][-\s.]?\d{3,4}[-\s.]?\d{4}", p["body"] + "".join(c["body"] for c in comments)) for p in posts))
    check_true("시드에 URL 없음", not any("http" in p["body"] for p in posts))
    check_true("시드에 금칙어 없음", not any(LS.classify_text(p["title"], p["body"], p["author_nick"]) for p in posts))
    check_true("시드 댓글에 금칙어 없음", not any(LS.classify_text(c["body"], c["author_nick"]) for c in comments))
    check_true("시드 IP prefix 형식", all(re.match(r"^\d+\.\d+", p["ip_prefix"]) for p in posts))
    seed_votes = conn.execute("SELECT COUNT(*) FROM sj_votes WHERE voter_key LIKE 'seed-vote-%'").fetchone()[0]
    check_true("시드 공감·비추천 행 있음 (300+)", seed_votes >= 300, str(seed_votes))
    # 개념글 (up>=5) — 공지 포함 concept, 자유 글 중 개념글 확인
    concept_posts = conn.execute(
        "SELECT COUNT(*) FROM sj_posts p WHERE (SELECT COUNT(*) FROM sj_votes v WHERE v.target_type='post' AND v.target_id=p.id AND v.value=1) >= 5"
    ).fetchone()[0]
    check_true("시드 개념글 10편 이상", concept_posts >= 10, str(concept_posts))
    # 48시간 베스트 후보 (2026-12-23 19:30 KST 기준으로 12-21 19:30 이후 글)
    best_candidates = conn.execute("SELECT COUNT(*) FROM sj_posts WHERE created_at >= '2026-12-21T10:30:00.000Z'").fetchone()[0]
    check_true("시드 48시간 베스트 후보 5편 이상", best_candidates >= 5, str(best_candidates))
    # 시드 날짜 범위 (12-18 ~ 12-23)
    check_true("시드 created_at ISO", all(re.match(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}\.\d{3}Z$", p["created_at"]) for p in posts))

    # ── 순수 로직 (Python) ──
    check("ip_prefix IPv4", LS.ip_prefix("121.134.55.66"), "121.134")
    check("ip_prefix IPv4 1옥텟", LS.ip_prefix("10.20.30.40"), "10.20")
    check("ip_prefix IPv6", LS.ip_prefix("2001:db8:85a3::8a2e:370:7334"), "2001:db8")
    check("ip_prefix 빈 값", LS.ip_prefix(""), "")
    check("hot_score 기본", LS.hot_score(5, 0, 2, 100), 53.0)
    check("hot_score 조회 상한 2000", LS.hot_score(0, 0, 0, 99999), 100.0)
    check("hot_score 비추천 감점", LS.hot_score(0, 5, 0, 0), -20.0)
    check("round1 반올림", LS.round1(45.25), 45.3)
    check("make_excerpt 자름", LS.make_excerpt("가나다라마바사아자차카타파하" * 6, 70)[-1], "…")
    check("make_excerpt 짧음", LS.make_excerpt("짧은 본문", 70), "짧은 본문")
    check("author_display", LS.author_display("치킨집", "121.134"), "치킨집(121.134)")
    check("author_display 기본", LS.author_display("", ""), "ㅇㅇ")
    check("category_label", LS.category_label("vent"), "😤 오늘 장사 한탄")
    check("industry_label", LS.industry_label("beauty"), "미용·뷰티")
    check("kst_day_key 경계", LS.kst_day_key(1797834600000), "2026-12-21")  # 2026-12-21 15:30 KST
    check("kst_day_key 자정 직전", LS.kst_day_key(1797864600000), "2026-12-21")  # 2026-12-21 23:50 KST
    check("kst_day_key 자정 직후", LS.kst_day_key(1797865200000), "2026-12-22")  # 2026-12-22 00:00 KST
    check("kst_day_key_of", LS.kst_day_key_of("2026-12-21T15:00:00.000Z"), "2026-12-22")

    # 금칙어·스팸 필터
    banned_cases = [
        ("불법 사금융", "무직자대출 당일대출 가능합니다", "banned_word"),
        ("도박", "바카라 사이트 소개합니다", "banned_word"),
        ("성인", "출장안마 예약 받아요", "banned_word"),
        ("텔레그램", "텔레그램 문의 주세요", "banned_word"),
        ("오픈채팅", "오픈채팅으로 연락 주세요", "banned_word"),
        ("텔레그램 링크", "자세한 건 t.me/abcd1234 로 오세요", "spam"),
        ("카카오 오픈채팅 링크", "open.kakao.com/o/xyz 들어오세요", "spam"),
        ("단축 링크", "bit.ly/abc123 클릭", "spam"),
        ("전화번호", "010-1234-5678 로 연락 주세요", "spam"),
        ("반복 문자 도배", "가나다" + "ㅋ" * 20 + " 확인", "spam"),
        ("링크 4개 도배", "http://a.com http://b.com http://c.com http://d.com", "spam"),
        ("카톡 문의", "카톡 문의 주세요", "spam"),
        ("욕설", "진짜 시발 별일이 다 있네", "banned_word"),
    ]
    for name, text, want in banned_cases:
        check(f"classify_text {name}", LS.classify_text(text), want)
    ok_cases = [
        "배달앱 수수료 30% 찍히는 거 보고 현타 왔습니다",
        "연말 카드매출 부가세 준비 어떻게들 하세요?",
        "https://www.youtube.com/watch?v=dQw4w9WgXcQ 영상 공유합니다",
        "자세한 내용은 홈페이지에서 확인하세요 https://example.com/guide",
        "ㅋㅋㅋㅋㅋㅋㅋㅋㅋㅋ 공감됩니다 ㅎㅎ",
    ]
    for text in ok_cases:
        check(f"classify_text 통과 {text[:14]}", LS.classify_text(text), None)

    # validate_post
    base = {"category": "vent", "industry": "delivery", "nickname": "치킨집", "title": "제목입니다", "body": "열 글자 이상 되는 본문입니다요.", "password": "1234"}
    check("validate_post 통과", LS.validate_post(base)["code"], "ok")
    check("validate_post 말머리", LS.validate_post({**base, "category": "xx"})["field"], "category")
    check("validate_post 업종", LS.validate_post({**base, "industry": "xx"})["field"], "industry")
    check("validate_post 제목 짧음", LS.validate_post({**base, "title": "가"})["field"], "title")
    check("validate_post 제목 김", LS.validate_post({**base, "title": "가" * 61})["field"], "title")
    check("validate_post 본문 짧음", LS.validate_post({**base, "body": "짧아요"})["field"], "body")
    check("validate_post 본문 김", LS.validate_post({**base, "body": "가" * 3001})["field"], "body")
    check("validate_post 비밀번호 형식", LS.validate_post({**base, "password": "12a4"})["field"], "password")
    check("validate_post 비밀번호 5자리", LS.validate_post({**base, "password": "12345"})["field"], "password")
    check("validate_post 예약 닉네임", LS.validate_post({**base, "nickname": "사장톡지기"})["field"], "nickname")
    check("validate_post 예약 닉네임 admin", LS.validate_post({**base, "nickname": "Admin"})["field"], "nickname")
    check("validate_post 닉네임 기본값", LS.validate_post({**base, "nickname": "  "})["data"]["nickname"], "ㅇㅇ")
    check("validate_post 금칙어", LS.validate_post({**base, "body": "무직자대출 상담 받으세요 열글자 이상"})["code"], "banned_word")
    check("validate_post 본문 공백 정리", LS.validate_post({**base, "body": "첫 줄입니다.\r\n\r\n\r\n\r\n둘째 줄입니다.  "})["data"]["body"], "첫 줄입니다.\n\n둘째 줄입니다.")
    check("validate_post 제목 공백 정리", LS.validate_post({**base, "title": "  제목   입니다  "})["data"]["title"], "제목 입니다")

    # validate_comment
    check("validate_comment 통과", LS.validate_comment({"body": "좋은 정보 감사합니다", "password": "0000"})["code"], "ok")
    check("validate_comment 빈 본문", LS.validate_comment({"body": "", "password": "0000"})["field"], "body")
    check("validate_comment 501자", LS.validate_comment({"body": "가" * 501, "password": "0000"})["field"], "body")
    check("validate_comment 금칙어", LS.validate_comment({"body": "카지노 추천", "password": "0000"})["code"], "banned_word")

    # 해시 계약 (JS와 동일)
    check("ip_hash 형식", LS.ip_hash("121.134.55.66"), LS.sha256_hex("sajang-talk:121.134.55.66")[:32])
    check("ip_hash 길이", len(LS.ip_hash("121.134.55.66")), 32)
    check("actor_key voter 있음", len(LS.actor_key("121.134.55.66", "abcdefgh")), 32)
    check("actor_key voter 없음 = '-'", LS.actor_key("121.134.55.66", None), LS.sha256_hex("121.134.55.66|-")[:32])
    check("actor_key ip 다르면 다름", LS.actor_key("121.134.55.66", None) != LS.actor_key("121.134.55.67", None), True)

    print(f"\ntest_core: {passes} PASS / {len(fails)} FAIL")
    if fails:
        print("FAILED:", fails)
        sys.exit(1)


if __name__ == "__main__":
    main()

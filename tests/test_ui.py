#!/usr/bin/env python3
"""🏪 사장톡 — 실제 Chromium UI 종단 테스트 + 대표 스크린샷.

실행:
    LD_LIBRARY_PATH=/workspace/.libs/usr/lib/x86_64-linux-gnu python3 tests/test_ui.py
"""
from __future__ import annotations

import json
import pathlib
import sys
import tempfile
import threading
import time
import urllib.request
from datetime import datetime, timedelta, timezone

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import local_server as LS  # noqa: E402
from local_server import create_server, ip_hash  # noqa: E402
from playwright.sync_api import sync_playwright  # noqa: E402

SHOTS = ROOT / "screenshots"
SHOTS.mkdir(exist_ok=True)
KST = timezone(timedelta(hours=9))
NOW = int(datetime(2026, 12, 23, 19, 30, tzinfo=KST).timestamp() * 1000)
ADMIN_PW = "ui-test-admin-password-1"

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


def wait_until(page, expr, timeout=6.0):
    end = time.time() + timeout
    while time.time() < end:
        try:
            if page.evaluate(expr):
                return True
        except Exception:
            pass
        time.sleep(0.08)
    return False


def overflow_x(page):
    return page.evaluate("() => document.documentElement.scrollWidth - window.innerWidth")


def block_ads(route):
    if any(m in route.request.url for m in ("googlesyndication.com", "doubleclick.net", "googleadservices.com", "googletagservices.com")):
        route.abort()
    else:
        route.continue_()


def api_post(base, path, body, ip="121.134.200.1"):
    req = urllib.request.Request(base + path, data=json.dumps(body).encode(), method="POST",
                                 headers={"Content-Type": "application/json", "CF-Connecting-IP": ip})
    with urllib.request.urlopen(req, timeout=10) as r:
        return json.loads(r.read().decode())


def main():
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="sajang-ui-"))
    db = tmp / "ui.db"
    srv = create_server(port=0, db_path=db, fresh=True, with_seed=True, now_ms=NOW, admin_password=ADMIN_PW)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{srv.server_address[1]}"

    try:
        with sync_playwright() as p:
            browser = p.chromium.launch()

            # ══════════════════════ A. 데스크톱 1440 ══════════════════════
            print("== A. 데스크톱 1440 ==")
            ctx = browser.new_context(viewport={"width": 1440, "height": 1000}, locale="ko-KR")
            ctx.route("**/*", block_ads)
            page = ctx.new_page()
            errs = []
            page.on("pageerror", lambda e: errs.append(str(e)))

            page.goto(base + "/", wait_until="domcontentloaded")
            page.wait_for_selector("#post-list li.post-item")
            check_true("초기 목록 19편", page.locator("#post-list li.post-item").count() == 19)
            check("타이틀", page.title(), "사장톡 — 자영업자 익명 커뮤니티 | 배달 수수료·세금·손님 썰·장사 고민")
            check("h1", page.inner_text(".board-title"), "사장님들의 솔직한 이야기")
            check("공지 첫 글", page.locator("#post-list li.post-item").first.get_attribute("class"), "post-item is-notice")
            check("보드 통계", "글 19" in page.inner_text("#board-stats"), True)
            check("탭 3개", page.locator("#tabs .tab").count(), 3)
            check("말머리 칩 6개(전체+5)", page.locator("#category-chips .chip").count(), 6)
            check("업종 칩 8개(전체+7)", page.locator("#industry-chips .chip").count(), 8)
            check("첫 글 공지 배지", page.locator("#post-list li.post-item").first.locator(".badge-notice").count(), 1)
            check_true("사이드 위젯 4개 링크", page.locator(".widget-links a").count() == 4)
            check("첫 위젯 krfinanceman", page.locator(".widget-links a").first.get_attribute("href"), "https://krfinanceman.com")
            check("개인정보 안내 노출", page.locator(".safety-note").is_visible(), True)
            check("가로 넘침 0 (홈)", overflow_x(page), 0)
            check("목록 화면 광고 ins 2개(상단·하단)", page.locator("ins.adsbygoogle[data-ad-slot]").count(), 2)
            check("상단 광고 slot", page.locator("ins.adsbygoogle[data-ad-slot]").nth(0).get_attribute("data-ad-slot"), LS.ADSENSE_SLOTS["top"])
            check("하단 광고 slot", page.locator("ins.adsbygoogle[data-ad-slot]").nth(1).get_attribute("data-ad-slot"), LS.ADSENSE_SLOTS["bottom"])
            page.screenshot(path=str(SHOTS / "ui-01-home.png"))

            # 탭: 개념글
            page.click('#tabs .tab[data-tab="concept"]')
            check_true("개념글 탭 URL", wait_until(page, "location.hash.includes('tab=concept')"))
            check_true("개념글 17편", wait_until(page, "document.querySelectorAll('#post-list li.post-item').length === 17"))
            check("개념글 탭 active", page.locator('#tabs .tab[data-tab="concept"]').get_attribute("class"), "tab is-active")
            check_true("개념 배지 존재", page.locator("#post-list .badge-concept").count() >= 15)

            # 탭: 실시간 베스트
            page.click('#tabs .tab[data-tab="best"]')
            check_true("베스트 8편", wait_until(page, "document.querySelectorAll('#post-list li.post-item').length === 8"))
            check("베스트 1위 글 id", page.locator("#post-list li.post-item").first.get_attribute("data-id"), "3")

            # 탭: 전체글 + 말머리 필터
            page.click('#tabs .tab[data-tab="all"]')
            check_true("전체글 복귀 19편", wait_until(page, "document.querySelectorAll('#post-list li.post-item').length === 19"))
            page.click('#category-chips .chip[data-value="vent"]')
            check_true("말머리 vent 4편", wait_until(page, "document.querySelectorAll('#post-list li.post-item').length === 4"))
            check_true("vent 칩 active", "is-active" in page.locator('#category-chips .chip[data-value="vent"]').get_attribute("class"))
            check_true("vent 글 제목에 한탄 표시", page.locator("#post-list .post-cat").first.inner_text().find("오늘 장사 한탄") >= 0)
            # 업종 필터 결합
            page.click('#industry-chips .chip[data-value="delivery"]')
            check_true("vent+delivery 1편", wait_until(page, "document.querySelectorAll('#post-list li.post-item').length === 1"))
            check("vent+delivery 글 id", page.locator("#post-list li.post-item").first.get_attribute("data-id"), "2")
            # 말머리 해제 → delivery 3편
            page.click('#category-chips .chip[data-value=""]')
            check_true("delivery만 3편", wait_until(page, "document.querySelectorAll('#post-list li.post-item').length === 3"))
            page.click('#industry-chips .chip[data-value=""]')
            check_true("필터 해제 19편", wait_until(page, "document.querySelectorAll('#post-list li.post-item').length === 19"))

            # 검색
            page.fill("#search-input", "수수료")
            page.click('#search-form button[type="submit"]')
            check_true("검색 결과 + URL q", wait_until(page, "location.hash.includes('q=') && document.querySelectorAll('#post-list li.post-item').length > 0 && document.querySelectorAll('#post-list li.post-item').length < 19"))
            check("검색 input 값 유지", page.input_value("#search-input"), "수수료")
            page.fill("#search-input", "절대없는검색어zzz")
            page.click('#search-form button[type="submit"]')
            check_true("검색 0건 → 빈 안내", wait_until(page, "!document.querySelector('#list-empty').hidden"))
            check_true("빈 안내 문구", "검색 결과가 없어요" in page.inner_text("#list-empty"))
            page.goto(base + "/", wait_until="domcontentloaded")
            page.wait_for_selector("#post-list li.post-item")

            # ── 상세 화면 ──
            page.click('#post-list a.post-title[href="#/p/6"]')
            check_true("상세 진입", wait_until(page, "!document.querySelector('#view-detail').hidden && document.querySelector('#post-article .article-title') !== null"))
            check("상세 제목", page.inner_text("#post-article .article-title"), "진상 손님 썰 — 문 닫고 싶었습니다")
            check_true("상세 url 해시", page.evaluate("location.hash") == "#/p/6")
            check_true("본문 렌더", "카드 결제 취소를 세 번이나" in page.inner_text("#post-article .article-body"))
            check_true("작성자 표시", "동네가게(39.7)" in page.inner_text("#post-article .article-meta"))
            check("댓글 5개", page.locator("#comment-list .comment-item").count(), 5)
            check("댓글 수 표시", page.inner_text("#comment-count"), "5")
            check("대댓글 1개", page.locator("#comment-list .comment-item.is-reply").count(), 1)
            check_true("목록 화면 숨김", page.is_hidden("#view-list"))
            check("중간 광고 활성", page.is_visible("#ad-mid"), True)
            check("중간 광고 ins 주입", page.locator("#ad-mid ins.adsbygoogle[data-ad-slot]").count(), 1)
            check("중간 광고 slot", page.locator("#ad-mid ins.adsbygoogle").get_attribute("data-ad-slot"), LS.ADSENSE_SLOTS["mid"])
            check("가로 넘침 0 (상세)", overflow_x(page), 0)
            page.screenshot(path=str(SHOTS / "ui-02-detail.png"))

            # 공감/비추천
            up_btn = page.locator('#post-article .vote-btn[data-target="post"][data-type="up"]')
            down_btn = page.locator('#post-article .vote-btn[data-target="post"][data-type="down"]')
            check("공감 초기 44", up_btn.locator(".count").inner_text(), "44")
            up_btn.click()
            check_true("공감 +1", wait_until(page, "document.querySelector('#post-article .vote-btn[data-type=\"up\"] .count').textContent === '45'"))
            check_true("공감 버튼 is-on", "is-on" in up_btn.get_attribute("class"))
            check("비추천 초기 3", down_btn.locator(".count").inner_text(), "3")
            down_btn.click()
            check_true("비추천 전환 +1", wait_until(page, "document.querySelector('#post-article .vote-btn[data-type=\"down\"] .count').textContent === '4'"))
            check_true("공감 해제(44)", wait_until(page, "document.querySelector('#post-article .vote-btn[data-type=\"up\"] .count').textContent === '44'"))
            check_true("비추천 is-on", "is-on" in down_btn.get_attribute("class"))
            down_btn.click()  # 취소
            check_true("비추천 취소(3)", wait_until(page, "document.querySelector('#post-article .vote-btn[data-type=\"down\"] .count').textContent === '3'"))

            # 댓글 작성
            page.fill("#c-nickname", "UI테스터")
            page.fill("#c-password", "1234")
            page.fill("#c-body", "UI 테스트 댓글입니다. 좋은 정보 감사해요!")
            page.click("#btn-submit-comment")
            check_true("댓글 등록 반영", wait_until(page, "document.body.innerText.includes('UI 테스트 댓글입니다')"))
            check("댓글 6개", page.locator("#comment-list .comment-item").count(), 6)
            check("댓글 수 6", page.inner_text("#comment-count"), "6")
            check_true("댓글 작성자 표시", "UI테스터(127.0)" in page.inner_text("#comment-list"))
            # 댓글 공감
            our = page.locator("#comment-list .comment-item", has_text="UI 테스트 댓글입니다")
            our.locator('.vote-btn[data-type="up"]').click()
            check_true("댓글 공감 1", wait_until(page, "Array.from(document.querySelectorAll('#comment-list .comment-item')).some(el => el.innerText.includes('UI 테스트 댓글') && el.querySelector('.vote-btn[data-type=\"up\"] .count').textContent === '1')"))

            # 답글 달기
            our.locator('[data-action="reply"]').click()
            page.wait_for_selector(".reply-form")
            page.fill(".reply-form textarea", "답글입니다 UI 테스트")
            page.fill('.reply-form input[name="password"]', "1234")
            page.click('.reply-form button[type="submit"]')
            check_true("답글 등록 반영", wait_until(page, "document.body.innerText.includes('답글입니다 UI 테스트')"))
            check("댓글 7개(답글 포함)", page.locator("#comment-list .comment-item").count(), 7)
            check("대댓글 2개", page.locator("#comment-list .comment-item.is-reply").count(), 2)

            # 댓글 신고 모달
            our = page.locator("#comment-list .comment-item", has_text="UI 테스트 댓글입니다")
            our.locator('[data-action="report-comment"]').click()
            page.wait_for_selector("#modal:not([hidden])")
            check("신고 모달 제목", page.inner_text("#modal-title"), "🚨 신고하기")
            page.select_option("#report-reason", "spam")
            page.fill("#report-detail", "테스트 신고입니다")
            page.click("#modal-confirm")
            check_true("신고 토스트", wait_until(page, "!document.querySelector('#toast').hidden && document.querySelector('#toast').textContent.includes('신고')"))
            check_true("모달 닫힘", wait_until(page, "document.querySelector('#modal').hidden"))

            # 댓글 삭제 모달 (틀린 비번 → 오류, 맞는 비번 → 삭제)
            our = page.locator("#comment-list .comment-item", has_text="UI 테스트 댓글입니다")
            our.locator('[data-action="delete-comment"]').click()
            page.wait_for_selector("#modal:not([hidden])")
            page.fill("#delete-password", "0000")
            page.click("#modal-confirm")
            check_true("삭제 틀린 비번 오류", wait_until(page, "document.querySelector('#modal-error').textContent.includes('일치하지 않아요')"))
            page.fill("#delete-password", "1234")
            page.click("#modal-confirm")
            check_true("댓글 삭제 반영(답글 포함)", wait_until(page, "!document.body.innerText.includes('UI 테스트 댓글입니다') && document.querySelectorAll('#comment-list .comment-item').length === 5"))
            check_true("모달 닫힘(2)", wait_until(page, "document.querySelector('#modal').hidden"))

            # 글 신고 (이후 자동 블라인드 X — 1건)
            page.click('#post-article [data-action="report-post"]')
            page.wait_for_selector("#modal:not([hidden])")
            page.select_option("#report-reason", "abuse")
            page.click("#modal-confirm")
            check_true("글 신고 토스트", wait_until(page, "!document.querySelector('#toast').hidden && document.querySelector('#toast').textContent.includes('신고')"))

            # ── 글쓰기 ──
            page.click("#btn-write")
            check_true("글쓰기 화면", wait_until(page, "!document.querySelector('#view-write').hidden && location.hash === '#/write'"))
            check("카테고리 옵션 5", page.locator("#w-category option").count(), 5)
            check("업종 옵션 7", page.locator("#w-industry option").count(), 7)
            check("가로 넘침 0 (글쓰기)", overflow_x(page), 0)
            page.select_option("#w-category", "money")
            page.select_option("#w-industry", "cafe")
            page.fill("#w-nickname", "UI사장")
            page.fill("#w-password", "5678")
            page.fill("#w-title", "UI 테스트로 쓰는 새 글 제목")
            page.fill("#w-body", "UI에서 작성한 글의 본문입니다.\n\n수수료 정산 이야기를 적어 봅니다. https://example.com/guide")
            page.screenshot(path=str(SHOTS / "ui-03-write.png"))
            page.click("#btn-submit-post")
            check_true("글 등록 → 상세 이동", wait_until(page, "location.hash.startsWith('#/p/') && !document.querySelector('#view-detail').hidden"))
            check_true("새 글 상세 제목", wait_until(page, "document.querySelector('#post-article .article-title') && document.querySelector('#post-article .article-title').textContent === 'UI 테스트로 쓰는 새 글 제목'"))
            check_true("본문 링크 렌더", page.locator("#post-article .article-body a").count() >= 1)
            check_true("새 글 작성자 표시", "UI사장(127.0)" in page.inner_text("#post-article .article-meta"))
            new_post_id = page.evaluate("location.hash").split("/")[-1]
            check_true("새 글 말머리 배지", "매출·정산·수수료" in page.inner_text("#post-article .article-cat"))

            # 목록으로 → 새 글이 공지 다음 맨 위
            page.click("#btn-back")
            check_true("목록 복귀", wait_until(page, "!document.querySelector('#view-list').hidden && document.querySelectorAll('#post-list li.post-item').length === 20"))
            check("새 글 2번째(공지 다음)", page.locator("#post-list li.post-item").nth(1).get_attribute("data-id"), new_post_id)

            # 새 글 삭제 → 목록 19편
            page.click(f'#post-list a.post-title[href="#/p/{new_post_id}"]')
            check_true("새 글 상세 재진입", wait_until(page, "!document.querySelector('#view-detail').hidden"))
            page.click('#post-article [data-action="delete-post"]')
            page.wait_for_selector("#modal:not([hidden])")
            page.fill("#delete-password", "5678")
            page.click("#modal-confirm")
            check_true("글 삭제 → 목록 복귀 19편", wait_until(page, "!document.querySelector('#view-list').hidden && document.querySelectorAll('#post-list li.post-item').length === 19"))
            check_true("삭제한 글 사라짐", page.evaluate("!document.body.innerText.includes('UI 테스트로 쓰는 새 글 제목')"))

            # ── XSS 글 (API로 직접 생성) ──
            xss = api_post(base, "/api/posts", {
                "category": "free", "industry": "etc", "nickname": "해커?", "password": "1234",
                "title": "<script>window.__xss=1</script> XSS 제목",
                "body": "<img src=x onerror=\"window.__xss=2\"> <b>굵게</b> 본문입니다 열 글자 넘어요 https://example.com",
            }, ip="121.134.210.1")
            xid = xss["post"]["id"]
            page.goto(base + f"/#/p/{xid}", wait_until="domcontentloaded")
            check_true("XSS 글 상세 로드", wait_until(page, "document.querySelector('#post-article .article-title') && document.querySelector('#post-article .article-title').textContent.includes('XSS 제목')"))
            check("XSS 미실행", page.evaluate("typeof window.__xss"), "undefined")
            check("XSS 제목 이스케이프", "<script>window.__xss=1</script> XSS 제목" in page.inner_text("#post-article .article-title"), True)
            check_true("XSS 본문 img 태그 없음", page.locator("#post-article .article-body img").count() == 0)
            check_true("XSS 본문 링크 있음", page.locator("#post-article .article-body a").count() >= 1)
            check("XSS 후 pageerror 0", errs, [])
            # 삭제 정리
            page.evaluate(f"fetch('/api/posts/{xid}/delete', {{method:'POST', headers:{{'Content-Type':'application/json'}}, body: JSON.stringify({{password:'1234'}})}})")
            time.sleep(0.4)

            page.goto(base + "/", wait_until="domcontentloaded")
            page.wait_for_selector("#post-list li.post-item")
            check("최종 목록 19편", page.locator("#post-list li.post-item").count(), 19)
            check_true("pageerror 0 (데스크톱 전체)", errs == [], str(errs))

            # ── 관리자 페이지 ──
            page.goto(base + "/admin", wait_until="domcontentloaded")
            page.wait_for_selector("#login-form")
            check("관리자 로그인 화면", page.is_visible("#login-view"), True)
            check("대시보드 숨김", page.is_hidden("#dash-view"), True)
            page.fill("#admin-password", "wrong-password")
            page.click("#btn-login")
            check_true("틀린 비번 오류 표시", wait_until(page, "document.querySelector('#login-error').textContent.includes('올바르지 않아요')"))
            page.fill("#admin-password", ADMIN_PW)
            page.click("#btn-login")
            check_true("관리자 로그인 → 대시보드", wait_until(page, "!document.querySelector('#dash-view').hidden"))
            check_true("통계 카드 8개", wait_until(page, "document.querySelectorAll('#stat-grid .stat-card').length === 8"))
            check_true("미처리 신고 pill 1", wait_until(page, "document.querySelector('#pill-reports').textContent === '1'"))
            check_true("신고함 카드 1건", wait_until(page, "document.querySelectorAll('#reports-list .card').length === 1"))
            check_true("신고 카드에 글 제목", "진상 손님 썰" in page.inner_text("#reports-list"))
            # 처리 완료
            page.click('#reports-list [data-act="report-resolve"]')
            check_true("신고 처리 완료 → 신고함 비음", wait_until(page, "document.querySelector('#reports-list').innerText.includes('신고가 없어요')"))
            # 글 관리 탭
            page.click('.admin-tab[data-panel="posts"]')
            check_true("글 관리 목록 로드", wait_until(page, "document.querySelectorAll('#posts-list .card').length === 19"))
            page.select_option("#posts-status", "notice")
            check_true("공지 필터 1편", wait_until(page, "document.querySelectorAll('#posts-list .card').length === 1"))
            page.select_option("#posts-status", "all")
            check_true("전체 복귀", wait_until(page, "document.querySelectorAll('#posts-list .card').length === 19"))
            # 첫 카드 가리기 → 복원
            first_card_id = page.locator("#posts-list .card").first.get_attribute("data-post-id")
            page.locator("#posts-list .card").first.locator('[data-act="post-hide"]').click()
            check_true("관리자 글 가리기 반영", wait_until(page, f"document.querySelector('#posts-list .card[data-post-id=\"{first_card_id}\"] .badge-hidden') !== null"))
            page.locator(f'#posts-list .card[data-post-id="{first_card_id}"] [data-act="post-restore"]').click()
            check_true("관리자 글 복원 반영", wait_until(page, f"document.querySelector('#posts-list .card[data-post-id=\"{first_card_id}\"] [data-act=\"post-hide\"]') !== null"))
            # 댓글 관리 탭
            page.click('.admin-tab[data-panel="comments"]')
            check_true("댓글 관리 로드 (40+)", wait_until(page, "document.querySelectorAll('#comments-list .card').length >= 40"))
            # 차단 IP 탭
            page.click('.admin-tab[data-panel="blocks"]')
            check_true("차단 탭 빈 안내", wait_until(page, "document.querySelector('#blocks-list').innerText.includes('차단된 IP 해시가 없어요')"))
            page.fill("#block-hash", "abababababababab")
            page.fill("#block-prefix", "121.134")
            page.fill("#block-reason", "UI 테스트")
            page.click('#block-form button[type="submit"]')
            check_true("IP 해시 차단 추가", wait_until(page, "document.querySelectorAll('#blocks-list .card').length === 1"))
            page.click('#blocks-list [data-act="block-remove"]')
            check_true("IP 해시 차단 해제", wait_until(page, "document.querySelector('#blocks-list').innerText.includes('차단된 IP 해시가 없어요')"))
            # 일별 통계 탭
            page.click('.admin-tab[data-panel="stats"]')
            check_true("일별 통계 14행", wait_until(page, "document.querySelectorAll('#stats-tbody tr').length === 14"))
            check_true("TOP 5 목록", page.locator("#top-posts li").count() == 5)
            page.screenshot(path=str(SHOTS / "ui-06-admin.png"))
            # 로그아웃
            page.click("#btn-logout")
            check_true("로그아웃 → 로그인 화면", wait_until(page, "!document.querySelector('#login-view').hidden"))
            ctx.close()

            # ══════════════════════ B. 모바일 390×844 ══════════════════════
            print("== B. 모바일 390×844 ==")
            ctx_m = browser.new_context(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True, locale="ko-KR", device_scale_factor=2)
            ctx_m.route("**/*", block_ads)
            pm = ctx_m.new_page()
            errs_m = []
            pm.on("pageerror", lambda e: errs_m.append(str(e)))
            pm.goto(base + "/", wait_until="domcontentloaded")
            pm.wait_for_selector("#post-list li.post-item")
            check("모바일 목록 19편", pm.locator("#post-list li.post-item").count(), 19)
            check("모바일 가로 넘침 0 (홈)", overflow_x(pm), 0)
            pm.screenshot(path=str(SHOTS / "ui-04-mobile-home.png"))
            pm.click('#post-list a.post-title[href="#/p/2"]')
            check_true("모바일 상세 진입", wait_until(pm, "!document.querySelector('#view-detail').hidden && document.querySelector('#post-article .article-title') !== null"))
            check("모바일 상세 가로 넘침 0", overflow_x(pm), 0)
            check_true("모바일 상세 본문", "배달 정산서" in pm.inner_text("#post-article .article-body"))
            pm.screenshot(path=str(SHOTS / "ui-05-mobile-detail.png"))
            # 모바일에서 댓글 작성
            pm.fill("#c-nickname", "모바일러")
            pm.fill("#c-password", "4321")
            pm.fill("#c-body", "모바일에서 남긴 댓글입니다")
            pm.click("#btn-submit-comment")
            check_true("모바일 댓글 등록", wait_until(pm, "document.body.innerText.includes('모바일에서 남긴 댓글입니다')"))
            check("모바일 댓글 후 넘침 0", overflow_x(pm), 0)
            pm.click("#btn-back")
            check_true("모바일 목록 복귀", wait_until(pm, "!document.querySelector('#view-list').hidden"))
            pm.click("#btn-write")
            check_true("모바일 글쓰기 진입", wait_until(pm, "!document.querySelector('#view-write').hidden"))
            check("모바일 글쓰기 넘침 0", overflow_x(pm), 0)
            check_true("모바일 pageerror 0", errs_m == [], str(errs_m))
            ctx_m.close()

            # ── 정적 페이지: 개인정보처리방침 / 404 ──
            print("== C. 개인정보처리방침 ==")
            ctx_p = browser.new_context(viewport={"width": 1440, "height": 900}, locale="ko-KR")
            ctx_p.route("**/*", block_ads)
            pp = ctx_p.new_page()
            pp.goto(base + "/privacy", wait_until="domcontentloaded")
            check("privacy h1", pp.inner_text("h1"), "개인정보처리방침")
            check_true("privacy IP 해시", "IP 해시" in pp.inner_text("main"))
            check_true("privacy AdSense", "AdSense" in pp.inner_text("main"))
            check("privacy 가로 넘침 0", overflow_x(pp), 0)
            pp.screenshot(path=str(SHOTS / "ui-07-privacy.png"))
            resp = pp.goto(base + "/no-such-path", wait_until="domcontentloaded")
            check("없는 경로 404", resp.status, 404)
            ctx_p.close()

            browser.close()
    finally:
        srv.shutdown()

    print(f"\ntest_ui: {passes} PASS / {len(fails)} FAIL")
    if fails:
        print("FAILED:", fails)
        sys.exit(1)


if __name__ == "__main__":
    main()

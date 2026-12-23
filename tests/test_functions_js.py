#!/usr/bin/env python3
"""🏪 사장톡 — 프론트엔드 코어 JS · Functions JS 순수 로직 검사 (Node 없이 QuickJS) + Python↔JS 패리티.

실행: python3 tests/test_functions_js.py
"""
from __future__ import annotations

import json
import pathlib
import sys

import quickjs

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import local_server as LS  # noqa: E402

PUBLIC = ROOT / "public"
app_src = (PUBLIC / "app.js").read_text(encoding="utf-8")
fn_src = (ROOT / "functions" / "api" / "[[path]].js").read_text(encoding="utf-8")
index_html = (PUBLIC / "index.html").read_text(encoding="utf-8")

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


PREAMBLE = r"""
var window = globalThis;
var document = {
  readyState: 'loading',
  addEventListener: function () {},
  querySelector: function () { return null; },
  querySelectorAll: function () { return []; },
  createElement: function () { return {}; },
  head: { appendChild: function () {} }
};
var location = { hash: '#/' };
var localStorage = { getItem: function () { return null; }, setItem: function () {}, removeItem: function () {} };
function URLSearchParams(init) {
  this.map = new Map();
  if (typeof init === 'string') {
    var self = this;
    init.split('&').filter(function (p) { return p.length > 0; }).forEach(function (p) {
      var i = p.indexOf('=');
      var k = decodeURIComponent(i < 0 ? p : p.slice(0, i)).replace(/\+/g, ' ');
      var v = i < 0 ? '' : decodeURIComponent(p.slice(i + 1).replace(/\+/g, ' '));
      self.map.set(k, v);
    });
  }
}
URLSearchParams.prototype.set = function (k, v) { this.map.set(String(k), String(v)); };
URLSearchParams.prototype.get = function (k) { return this.map.has(k) ? this.map.get(k) : null; };
URLSearchParams.prototype.has = function (k) { return this.map.has(k); };
URLSearchParams.prototype.toString = function () {
  return Array.from(this.map.entries()).map(function (e) {
    return encodeURIComponent(e[0]) + '=' + encodeURIComponent(e[1]);
  }).join('&');
};
function URL(u) {
  var m = String(u).match(/^(https?):\/\/([^\/?#]+)(\/[^?#]*)?(\?[^#]*)?/);
  if (!m) throw new Error('invalid url');
  this.protocol = m[1] + ':';
  this.hostname = m[2].toLowerCase();
  this.pathname = m[3] || '/';
  this.searchParams = new URLSearchParams((m[4] || '').slice(1));
}
"""


def main():
    ctx = quickjs.Context()
    ctx.eval(PREAMBLE)
    ctx.eval(app_src)
    ctx.eval(
        "var SJ_FN = (function(){"
        + fn_src.replace("export ", "")
        + "\nreturn {classifyText,bannedMessage,validatePost,validateComment,hotScore,round1,makeExcerpt,"
        + "ipPrefix,categoryLabel,categoryEmoji,industryLabel,authorDisplay,likeEscape,normalizeQuery,"
        + "kstDayKey,kstDayKeyOf,validVoter,postCard,postDetail,commentJson,CONCEPT_MIN_UP,BEST_WINDOW_HOURS,"
        + "REPORT_BLIND_THRESHOLD,PAGE_SIZE,CATEGORIES,INDUSTRIES,REPORT_REASONS,ADSENSE_SLOTS,ADSENSE_CLIENT,"
        + "SITE_URL,SITE_NAME,TITLE_MAX,BODY_MAX,COMMENT_MAX,NICK_MAX,RESERVED_NICKS};})();"
    )

    def js(expr):
        return json.loads(ctx.eval(f"JSON.stringify({expr})"))

    core = "window.SajangTalkCore"

    # ── 노출 확인 ──
    check("SajangTalkCore 노출", ctx.eval(f"typeof {core}"), "object")
    check("SJ_FN 노출", ctx.eval("typeof SJ_FN"), "object")
    check("폴백 adsense 슬롯", js(f"{core}.FALLBACK_CONFIG.adsense.slots"), LS.ADSENSE_SLOTS)
    check("JS ADSENSE_SLOTS = Python", js("SJ_FN.ADSENSE_SLOTS"), LS.ADSENSE_SLOTS)
    check("JS ADSENSE_CLIENT", js("SJ_FN.ADSENSE_CLIENT"), LS.ADSENSE_CLIENT)
    check("JS SITE_URL", js("SJ_FN.SITE_URL"), LS.SITE_URL)
    check("JS SITE_NAME", js("SJ_FN.SITE_NAME"), LS.SITE_NAME)
    check("JS 카테고리", js("SJ_FN.CATEGORIES"), LS.CATEGORIES)
    check("JS 업종", js("SJ_FN.INDUSTRIES"), LS.INDUSTRIES)
    check("JS 신고사유", js("SJ_FN.REPORT_REASONS"), LS.REPORT_REASONS)
    check("JS 상수", js("[SJ_FN.CONCEPT_MIN_UP,SJ_FN.BEST_WINDOW_HOURS,SJ_FN.REPORT_BLIND_THRESHOLD,SJ_FN.PAGE_SIZE,SJ_FN.TITLE_MAX,SJ_FN.BODY_MAX,SJ_FN.COMMENT_MAX,SJ_FN.NICK_MAX]"),
          [LS.CONCEPT_MIN_UP, LS.BEST_WINDOW_HOURS, LS.REPORT_BLIND_THRESHOLD, LS.PAGE_SIZE, LS.TITLE_MAX, LS.BODY_MAX, LS.COMMENT_MAX, LS.NICK_MAX])

    # ── escapeHtml ──
    check("escapeHtml", js(f"{core}.escapeHtml('<script>\"a\"&\\'b\\'</script>')"), "&lt;script&gt;&quot;a&quot;&amp;&#39;b&#39;&lt;/script&gt;")
    check("escapeHtml null", js(f"{core}.escapeHtml(null)"), "")
    check("escapeHtml 숫자", js(f"{core}.escapeHtml(123)"), "123")

    # ── formatNumber ──
    for v, want in [(0, "0"), (999, "999"), (1000, "1,000"), (1840, "1,840"), (1234567, "1,234,567"), (-1234, "-1,234"), (4120, "4,120"), (12, "12")]:
        check(f"formatNumber {v}", js(f"{core}.formatNumber({v})"), want)
    check("formatNumber NaN", js(f"{core}.formatNumber(NaN)"), "0")
    check("formatNumber null", js(f"{core}.formatNumber(null)"), "0")

    # ── 날짜 (KST) ──
    check("fmtDateTime KST 변환", js(f"{core}.fmtDateTime('2026-12-22T00:10:00.000Z')"), "2026.12.22 09:10")
    check("fmtDateTime 자정 직전", js(f"{core}.fmtDateTime('2026-12-21T14:59:00.000Z')"), "2026.12.21 23:59")
    check("fmtDateTime 자정 직후", js(f"{core}.fmtDateTime('2026-12-21T15:00:00.000Z')"), "2026.12.22 00:00")
    check("fmtDate 과거", js(f"{core}.fmtDate('2026-12-22T00:10:00.000Z')"), "12.22")
    check("fmtDate 깨진 값", js(f"{core}.fmtDate('not-a-date')"), "")
    check("fmtDateTime 빈 값", js(f"{core}.fmtDateTime('')"), "")
    check("JS kstDayKey = Python", js("SJ_FN.kstDayKey(1797834600000)"), LS.kst_day_key(1797834600000))
    check("JS kstDayKey 경계 = Python", js("SJ_FN.kstDayKey(1797865200000)"), LS.kst_day_key(1797865200000))
    check("JS kstDayKeyOf = Python", js("SJ_FN.kstDayKeyOf('2026-12-21T15:00:00.000Z')"), LS.kst_day_key_of("2026-12-21T15:00:00.000Z"))

    # ── renderBody: XSS 이스케이프 · 링크 · 유튜브 임베드 ──
    out = js(f"{core}.renderBody('<script>alert(1)</script>')")
    check_true("XSS script 이스케이프", "&lt;script&gt;alert(1)&lt;/script&gt;" in out and "<script>" not in out, out)
    out = js(f"{core}.renderBody('<img src=x onerror=alert(1)>')")
    check_true("XSS img 이스케이프", "&lt;img src=x onerror=alert(1)&gt;" in out and "<img" not in out, out)
    out = js(f"{core}.renderBody('javascript:alert(1)')")
    check_true("javascript: 링크 안 됨", "<a " not in out and "javascript:alert(1)" in out, out)
    out = js(f"{core}.renderBody('첫 줄\\n둘째 줄\\n\\n새 문단')")
    check("문단·줄바꿈", out, "<p>첫 줄<br>둘째 줄</p><p>새 문단</p>")
    out = js(f"{core}.renderBody('참고 https://example.com/guide?id=1&x=2 입니다')")
    check_true("일반 URL 링크", '<a href="https://example.com/guide?id=1&amp;x=2" target="_blank" rel="noopener noreferrer nofollow">https://example.com/guide?id=1&amp;x=2</a>' in out, out)
    out = js(f"{core}.renderBody('영상 https://www.youtube.com/watch?v=dQw4w9WgXcQ 보세요')")
    check_true("유튜브 watch 임베드", 'youtube-nocookie.com/embed/dQw4w9WgXcQ' in out and '<span class="yt-embed"><iframe' in out, out)
    out = js(f"{core}.renderBody('https://youtu.be/dQw4w9WgXcQ')")
    check_true("유튜브 youtu.be 임베드", 'youtube-nocookie.com/embed/dQw4w9WgXcQ' in out, out)
    out = js(f"{core}.renderBody('https://www.youtube.com/shorts/abc123XYZ_-')")
    check_true("유튜브 shorts 임베드", 'embed/abc123XYZ_-' in out, out)
    out = js(f"{core}.renderBody('https://www.youtube.com/watch?v=too_short')")
    check_true("잘못된 유튜브 ID는 일반 링크", 'youtube-nocookie' not in out and '<a href="https://www.youtube.com/watch?v=too_short"' in out, out)
    out = js(f"{core}.renderBody('')")
    check("빈 본문", out, "<p></p>")
    out = js(f"{core}.renderBody('<b>굵게</b> & \"따옴표\"')")
    check_true("HTML 태그 텍스트로", "&lt;b&gt;굵게&lt;/b&gt; &amp; &quot;따옴표&quot;" in out, out)

    check("youtubeIdFromUrl watch", js(f"{core}.youtubeIdFromUrl('https://www.youtube.com/watch?v=dQw4w9WgXcQ&t=10')"), "dQw4w9WgXcQ")
    check("youtubeIdFromUrl youtu.be", js(f"{core}.youtubeIdFromUrl('https://youtu.be/dQw4w9WgXcQ')"), "dQw4w9WgXcQ")
    check("youtubeIdFromUrl shorts", js(f"{core}.youtubeIdFromUrl('https://www.youtube.com/shorts/dQw4w9WgXcQ')"), "dQw4w9WgXcQ")
    check("youtubeIdFromUrl music", js(f"{core}.youtubeIdFromUrl('https://music.youtube.com/watch?v=dQw4w9WgXcQ')"), "dQw4w9WgXcQ")
    check("youtubeIdFromUrl 다른 사이트", js(f"{core}.youtubeIdFromUrl('https://example.com/watch?v=dQw4w9WgXcQ')"), "")
    check("youtubeIdFromUrl 잘못된 ID", js(f"{core}.youtubeIdFromUrl('https://youtu.be/abc')"), "")

    # ── 해시 라우팅 ──
    ctx.eval("location.hash = '#/'")
    check("parseHash 루트", js(f"{core}.parseHash().view"), "list")
    ctx.eval("location.hash = '#/?tab=concept&category=vent&q=%EC%88%98%EC%88%98%EB%A3%8C&page=2'")
    check("parseHash 목록 파라미터", js("(function(){var r=window.SajangTalkCore.parseHash(); return [r.view, r.qs.get('tab'), r.qs.get('category'), r.qs.get('q'), r.qs.get('page')];})()"),
          ["list", "concept", "vent", "수수료", "2"])
    ctx.eval("location.hash = '#/p/12'")
    check("parseHash 상세", js(f"[{core}.parseHash().view, {core}.parseHash().id]"), ["detail", 12])
    ctx.eval("location.hash = '#/p/abc'")
    check("parseHash 잘못된 id", js(f"{core}.parseHash().id"), None)
    ctx.eval("location.hash = '#/write'")
    check("parseHash 쓰기", js(f"{core}.parseHash().view"), "write")

    check("buildListHash 기본", js(f"{core}.buildListHash({{page:2}})"), "#/?page=2")
    ctx.eval("location.hash = '#/'")
    check("buildListHash 탭", js(f"{core}.buildListHash({{tab:'best'}})"), "#/?tab=best")
    check("buildListHash 해제", js(f"{core}.buildListHash({{tab:'all',category:'',industry:'',q:'',page:1}})"), "#/")

    # ── postCard / commentJson (JS) ──
    row = {"id": 7, "category": "money", "industry": "cafe", "title": "제목", "body": "가" * 100, "author_nick": "카페사장",
           "ip_prefix": "118.235", "views": 321, "upvotes": 5, "downvotes": 1, "comment_count": 2, "is_notice": 0,
           "is_hidden": 0, "created_at": "2026-12-22T00:10:00.000Z"}
    card = js(f"SJ_FN.postCard({json.dumps(row)})")
    check("postCard id", card["id"], 7)
    check("postCard authorDisplay", card["authorDisplay"], "카페사장(118.235)")
    check("postCard categoryLabel", card["categoryLabel"], "💰 매출·정산·수수료")
    check("postCard industryLabel", card["industryLabel"], "카페")
    check("postCard isConcept", card["isConcept"], True)
    check("postCard hotScore", card["hotScore"], 60.1)  # up5*8=40 + cm2*4=8 + views321*0.05=16.05 - down1*4=4 → 60.05 → 60.1
    check("postCard excerpt 말줄임", card["excerpt"].endswith("…"), True)
    check("postCard isNotice", card["isNotice"], False)
    detail = js(f"SJ_FN.postDetail({json.dumps(row)})")
    check("postDetail body 포함", detail["body"], "가" * 100)

    crow = {"id": 3, "post_id": 7, "parent_id": None, "body": "댓글 본문", "author_nick": "ㅇㅇ", "ip_prefix": "121.134",
            "is_hidden": 0, "upvotes": 2, "downvotes": 0, "created_at": "2026-12-22T01:00:00.000Z"}
    cj = js(f"SJ_FN.commentJson({json.dumps(crow)})")
    check("commentJson parentId null", cj["parentId"], None)
    check("commentJson authorDisplay", cj["authorDisplay"], "ㅇㅇ(121.134)")
    check("commentJson isHidden", cj["isHidden"], False)
    crow_h = {**crow, "is_hidden": 1}
    cjh = js(f"SJ_FN.commentJson({json.dumps(crow_h)})")
    check("commentJson 숨김 body 비움", cjh["body"], "")
    check("commentJson 숨김 authorDisplay", cjh["authorDisplay"], "숨김")
    check("commentJson 숨김 isHidden", cjh["isHidden"], True)

    # ── Python ↔ JS 패리티 ──
    grid_texts = [
        "배달앱 수수료 30% 찍히는 거 보고 현타 왔습니다",
        "무직자대출 당일대출 가능합니다",
        "바카라 사이트",
        "t.me/abcd1234 로 오세요",
        "010-1234-5678",
        "가나다" + "ㅋ" * 20,
        "http://a.com http://b.com http://c.com http://d.com",
        "정상적인 링크 https://example.com/x 하나",
        "출장안마 예약",
        "카톡 문의 주세요",
        "",
    ]
    for text in grid_texts:
        check(f"classify 패리티 {text[:14]!r}", js(f"SJ_FN.classifyText({json.dumps(text)})"), LS.classify_text(text))

    base = {"category": "vent", "industry": "delivery", "nickname": "치킨집", "title": "제목입니다", "body": "열 글자 이상 되는 본문입니다요.", "password": "1234"}
    variants = [
        base,
        {**base, "category": "xx"},
        {**base, "industry": "xx"},
        {**base, "title": "가"},
        {**base, "title": "가" * 61},
        {**base, "body": "짧아요"},
        {**base, "body": "가" * 3001},
        {**base, "password": "12a4"},
        {**base, "password": "12345"},
        {**base, "nickname": "사장톡지기"},
        {**base, "nickname": "Admin"},
        {**base, "nickname": "  "},
        {**base, "body": "무직자대출 상담 받으세요 열글자 이상"},
        {**base, "body": "첫 줄입니다.\r\n\r\n\r\n\r\n둘째 줄입니다.  "},
        {**base, "title": "  제목   입니다  "},
        {**base, "nickname": "가" * 13},
    ]
    for v in variants:
        j = js(f"SJ_FN.validatePost({json.dumps(v)})")
        p = LS.validate_post(v)
        check(f"validatePost 패리티 code {v.get('title', '')[:6]!r}/{v.get('password')}", j["code"], p["code"])
        if p["code"] == "ok":
            jd, pd = j["data"], p["data"]
            check("validatePost 패리티 data", [jd["title"], jd["body"], jd["nickname"]], [pd["title"], pd["body"], pd["nickname"]])
        else:
            check("validatePost 패리티 field", j.get("field"), p.get("field"))

    cbase = {"body": "좋은 정보 감사합니다", "password": "0000", "nickname": ""}
    for v in [cbase, {**cbase, "body": ""}, {**cbase, "body": "가" * 501}, {**cbase, "body": "카지노 추천"},
              {**cbase, "password": "abcd"}, {**cbase, "nickname": "관리자"}, {**cbase, "nickname": "가" * 13}]:
        j = js(f"SJ_FN.validateComment({json.dumps(v)})")
        p = LS.validate_comment(v)
        check(f"validateComment 패리티 code {v['body'][:6]!r}", j["code"], p["code"])
        if p["code"] == "ok":
            check("validateComment 패리티 data", [j["data"]["body"], j["data"]["nickname"]], [p["data"]["body"], p["data"]["nickname"]])
        else:
            check("validateComment 패리티 field", j.get("field"), p.get("field"))

    for up, down, cm, views in [(0, 0, 0, 0), (5, 0, 2, 100), (23, 2, 8, 1840), (0, 5, 0, 0), (0, 0, 0, 99999), (46, 0, 2, 4120)]:
        check(f"hotScore 패리티 {up},{down},{cm},{views}", js(f"SJ_FN.hotScore({up},{down},{cm},{views})"), LS.hot_score(up, down, cm, views))
    for val in ["121.134.55.66", "10.20.30.40", "2001:db8:85a3::8a2e:370:7334", ""]:
        check(f"ipPrefix 패리티 {val!r}", js(f"SJ_FN.ipPrefix({json.dumps(val)})"), LS.ip_prefix(val))
    for val in ["가나다라마바사아자차카타파하" * 6, "짧은 본문", "  줄  바꿈 \n 텍스트  "]:
        check(f"makeExcerpt 패리티 {val[:8]!r}", js(f"SJ_FN.makeExcerpt({json.dumps(val)}, 70)"), LS.make_excerpt(val, 70))
    for key, emoji, label in [("vent", LS.CATEGORIES["vent"]["emoji"], LS.CATEGORIES["vent"]["label"]), ("tax", LS.CATEGORIES["tax"]["emoji"], LS.CATEGORIES["tax"]["label"])]:
        check(f"categoryLabel 패리티 {key}", js(f"SJ_FN.categoryLabel('{key}')"), LS.category_label(key))
        check(f"categoryEmoji 패리티 {key}", js(f"SJ_FN.categoryEmoji('{key}')"), LS.category_emoji(key))
    for key in LS.INDUSTRY_KEYS:
        check(f"industryLabel 패리티 {key}", js(f"SJ_FN.industryLabel('{key}')"), LS.industry_label(key))
    check("authorDisplay 패리티", js("SJ_FN.authorDisplay('치킨집','121.134')"), LS.author_display("치킨집", "121.134"))
    check("authorDisplay 패리티 빈값", js("SJ_FN.authorDisplay('','')"), LS.author_display("", ""))
    for val in ["100% 매출_상승", "a\\b", "normal"]:
        check(f"likeEscape 패리티 {val!r}", js(f"SJ_FN.likeEscape({json.dumps(val)})"), LS.like_escape(val))
    for val in ["  배달  수수료  ", "가" * 50, "a\nb"]:
        check(f"normalizeQuery 패리티 {val[:8]!r}", js(f"SJ_FN.normalizeQuery({json.dumps(val)})"), LS.normalize_query(val))
    for val in ["voter-aaaa1111", "short", "has space inside", "A" * 65, None]:
        check(f"validVoter 패리티 {str(val)[:12]!r}", js(f"SJ_FN.validVoter({json.dumps(val)})"), LS.valid_voter(val))
    for code in ["banned_word", "spam"]:
        check(f"bannedMessage 패리티 {code}", js(f"SJ_FN.bannedMessage('{code}')"), LS.banned_message(code))

    print(f"\ntest_functions_js: {passes} PASS / {len(fails)} FAIL")
    if fails:
        print("FAILED:", fails)
        sys.exit(1)


if __name__ == "__main__":
    main()

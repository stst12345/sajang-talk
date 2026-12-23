# 🏪 사장톡 — 자영업자 익명 커뮤니티 (sajang.1yeol.com)

자영업자·소상공인 사장님들이 **가입 없이 익명으로** 장사 고민을 나누는 한국형 모바일 퍼스트 게시판.
디시인사이드식 목록 밀도 + 자영업자 친화 업종 태그 + 공감·비추천·개념글·실시간 베스트·신고 자동 가림.

- 라이브: https://sajang.1yeol.com
- 스택: HTML/CSS/JS + Cloudflare Pages Functions + Cloudflare D1 + Cloudflare Turnstile (서버비 0원)
- 저장소: https://github.com/stst12345/sajang-talk

## 구조

```
schema.sql            D1/SQLite 스키마 — 계정 D1 슬롯이 가득 차 kw-analyzer-db에 sj_ 프리픽스 테이블로 저장
seed.sql              시드 데이터 (도구 tools/build_seed.py로 생성)
tools/build_seed.py   시드 글 19편(공지 1 + 자유 18) · 댓글 41개(대댓글 6) · 공감/비추천 421행
tools/make_og.py      og-image.png (1200×630)
functions/api/[[path]].js   Pages Functions API (D1)
public/               정적 프론트엔드 (index.html · app.js · style.css · admin.* · privacy.html …)
local_server.py       로컬 D1(SQLite) 에뮬레이션 + API 서버 (Functions와 같은 계약)
tests/                test_core · test_functions_js(QuickJS) · test_api · test_ui(Playwright)
wrangler.toml         Pages 프로젝트 이름 · D1 바인딩 · 공개 vars (TURNSTILE_SITE_KEY)
```

## 기능

- **말머리 5개**: 😤 오늘 장사 한탄 · 💰 매출·정산·수수료 · 📋 세무·대출·지원금 · 🙋 알바·손님·진상 · ☕ 자유·노하우
- **업종 태그 7개**: 음식점 · 카페 · 배달 · 소매 · 미용·뷰티 · 서비스 · 기타 (칩 필터 · 업종 프리셋 닉네임)
- **탭/정렬**: 전체글 / 개념글(공감 5개 이상 자동 승격) / 실시간 베스트(최근 48시간 hot score)
- **글쓰기**: 닉네임(기본 `ㅇㅇ`) · 삭제 비밀번호 숫자 4자리(해시 저장) · IP 앞 두 자리 자동 표시 `치킨집(121.134)` · Turnstile
- **공감·힘내요 / 비추천**: IP+익명 voter 해시(`actor_key`)로 중복 방지 · 토글/전환
- **댓글·대댓글**: 1단계 트리(대댓글의 대댓글은 부모 1단계로 정규화) · 비밀번호 삭제(답글 동반 삭제)
- **신고 + 자동 블라인드**: 신고 3회 누적 시 글·댓글 자동 가림 · 운영자 복원 시 신고 종결
- **금칙어·도배 자동 필터**: 불법 사금융·도박·성인·텔레그램/오픈채팅/단축 링크·전화번호·반복 문자·링크 4개 이상 도배 차단 + IP 해시 차단
- **`/admin`**: 비밀번호 로그인(HMAC 쿠키 12시간) · 통계(일별 글/댓글/조회 14일·TOP 5) · 신고함 · 글/댓글 가리기·복원·삭제·공지 고정 · IP 해시 차단
- **SEO**: `/privacy` · meta description · OG · JSON-LD · `robots.txt` · `sitemap.xml` · favicon · 404
- **우리 자산 위젯**: krfinanceman.com(1순위) · welfare.1yeol.com · biz.1yeol.com · tax.1yeol.com
- **애드센스 3슬롯**(`ca-pub-3132562341790872`): 상단 디스플레이 · 본문 중간 인아티클(상세 화면) · 하단 멀티플렉스 + unfilled 빈 공간 접기 CSS

## API 요약

- `GET /api/health` → `{ok:true, db:"ok", runtime}`
- `GET /api/config` → 슬롯·Turnstile 사이트 키·말머리·업종·한도·통계 (시크릿 없음)
- `GET /api/posts?tab=all|concept|best&category=&industry=&q=&page=` · `GET /api/posts/:id` (조회수 +1) · `GET /api/posts/:id/comments`
- `POST /api/posts` · `POST /api/posts/:id/(verify|delete|vote|report)` · `POST /api/posts/:id/comments`
- `POST /api/comments/:id/(verify|delete|vote|report)`
- `POST /api/admin/login` · `/logout` · `GET /api/admin/(me|overview|posts|comments|reports|blocks)` · `POST /api/admin/posts/:id/(hide|restore|pin|unpin)` · `POST /api/admin/comments/:id/(hide|restore)` · `DELETE /api/admin/posts/:id` · `DELETE /api/admin/comments/:id` · `POST /api/admin/reports/:id/(resolve|dismiss)` · `POST/DELETE /api/admin/blocks`

## 환경 값

| 이름 | 위치 | 설명 |
|---|---|---|
| `TURNSTILE_SITE_KEY` | wrangler.toml `[vars]` | 공개 사이트 키 (`0x4AAAAAAG94TbCP4gXI4Jwh`) |
| `TURNSTILE_SECRET_KEY` | Pages secret | Turnstile 비밀 키 (vault `SAJANG_TURNSTILE_SECRET_KEY`) |
| `SAJANG_ADMIN_PASSWORD` | Pages secret | `/admin` 비밀번호 (vault `SAJANG_ADMIN_PASSWORD`, 보안 입력 카드) |
| `TURNSTILE_TEST_MODE` | 테스트에서만 | `1`이면 `local-test-pass` 토큰 허용 |

## 테스트

```bash
python3 tests/test_core.py
python3 tests/test_functions_js.py
python3 tests/test_api.py
LD_LIBRARY_PATH=/workspace/.libs/usr/lib/x86_64-linux-gnu python3 tests/test_ui.py
```

## 배포

GitHub `main` 푸시 → Cloudflare Pages `sajang-talk` 자동 배포(빌드 명령 없음, 출력 `public`).
D1 바인딩 `DB` → `kw-analyzer-db` (`sj_` 프리픽스 테이블), 커스텀 도메인 `sajang.1yeol.com`, DNS CNAME `sajang` → `sajang-talk.pages.dev`.

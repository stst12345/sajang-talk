/* 🏪 사장톡 — 자영업자 익명 커뮤니티 프론트엔드 (바닐라 JS, 의존성 0) */
(function () {
  'use strict';

  const FALLBACK_CONFIG = {
    siteUrl: 'https://sajang.1yeol.com',
    siteName: '사장톡',
    adsense: { client: 'ca-pub-3132562341790872', enabled: true, slots: { top: '7802302382', mid: '7830222545', bottom: '6560363742' } },
    turnstileEnabled: false,
    turnstileSiteKey: '',
    turnstileTestMode: false,
    categories: [
      { key: 'vent', emoji: '😤', label: '오늘 장사 한탄' },
      { key: 'money', emoji: '💰', label: '매출·정산·수수료' },
      { key: 'tax', emoji: '📋', label: '세무·대출·지원금' },
      { key: 'staff', emoji: '🙋', label: '알바·손님·진상' },
      { key: 'free', emoji: '☕', label: '자유·노하우' },
    ],
    industries: [
      { key: 'food', label: '음식점' }, { key: 'cafe', label: '카페' }, { key: 'delivery', label: '배달' },
      { key: 'retail', label: '소매' }, { key: 'beauty', label: '미용·뷰티' }, { key: 'service', label: '서비스' }, { key: 'etc', label: '기타' },
    ],
    reportReasons: [
      { key: 'spam', label: '광고·스팸' }, { key: 'abuse', label: '욕설·비방' }, { key: 'sexual', label: '음란·성적' },
      { key: 'illegal', label: '불법·사기' }, { key: 'other', label: '기타' },
    ],
    limits: { titleMax: 60, titleMin: 2, bodyMax: 3000, bodyMin: 10, commentMax: 500, nickMax: 12, pageSize: 20, conceptMinUp: 5, bestWindowHours: 48, reportBlindThreshold: 3 },
    stats: { posts: 0, comments: 0, todayPosts: 0 },
  };

  const state = {
    config: FALLBACK_CONFIG,
    list: { tab: 'all', category: '', industry: '', q: '', page: 1, data: null, loading: false },
    detail: { postId: null, data: null, votes: { post: 0, comments: {} } },
    voter: '',
    midAdPushed: false,
    tsPromise: null,
    writeDefaultsDone: false,
  };

  const $ = (sel, root) => (root || document).querySelector(sel);
  const $$ = (sel, root) => Array.from((root || document).querySelectorAll(sel));

  // ───────────────────────────── 유틸 ─────────────────────────────

  function escapeHtml(value) {
    return String(value === null || value === undefined ? '' : value)
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;')
      .replace(/'/g, '&#39;');
  }

  function formatNumber(n) {
    const num = Number(n);
    if (!Number.isFinite(num)) return '0';
    const neg = num < 0;
    const parts = String(Math.abs(Math.trunc(num))).split('');
    let out = '';
    for (let i = 0; i < parts.length; i += 1) {
      if (i > 0 && (parts.length - i) % 3 === 0) out += ',';
      out += parts[i];
    }
    return (neg ? '-' : '') + out;
  }

  function pad2(n) { return String(n).padStart(2, '0'); }

  function kstParts(iso) {
    const ms = Date.parse(iso);
    if (!Number.isFinite(ms)) return null;
    const d = new Date(ms + 9 * 3600 * 1000);
    return { y: d.getUTCFullYear(), m: d.getUTCMonth() + 1, d: d.getUTCDate(), hh: d.getUTCHours(), mm: d.getUTCMinutes() };
  }

  function fmtDate(iso) {
    const p = kstParts(iso);
    if (!p) return '';
    const now = kstParts(new Date().toISOString());
    if (now && now.y === p.y && now.m === p.m && now.d === p.d) return `${pad2(p.hh)}:${pad2(p.mm)}`;
    return `${p.m}.${p.d}`;
  }

  function fmtDateTime(iso) {
    const p = kstParts(iso);
    if (!p) return '';
    return `${p.y}.${pad2(p.m)}.${pad2(p.d)} ${pad2(p.hh)}:${pad2(p.mm)}`;
  }

  function getVoterId() {
    try {
      const saved = localStorage.getItem('sajang_voter');
      if (saved && /^[A-Za-z0-9_-]{8,64}$/.test(saved)) return saved;
      const bytes = new Uint8Array(12);
      (window.crypto || window.msCrypto).getRandomValues(bytes);
      const id = Array.from(bytes, (b) => b.toString(16).padStart(2, '0')).join('');
      localStorage.setItem('sajang_voter', id);
      return id;
    } catch (e) {
      return 'anon' + Math.random().toString(36).slice(2, 12);
    }
  }

  function loadVotes(postId) {
    try {
      const raw = localStorage.getItem(`sajang_votes_${postId}`);
      const parsed = raw ? JSON.parse(raw) : null;
      if (parsed && typeof parsed === 'object') {
        return { post: Number(parsed.post) || 0, comments: parsed.comments && typeof parsed.comments === 'object' ? parsed.comments : {} };
      }
    } catch (e) { /* ignore */ }
    return { post: 0, comments: {} };
  }

  function saveVotes() {
    try {
      if (state.detail.postId) localStorage.setItem(`sajang_votes_${state.detail.postId}`, JSON.stringify(state.detail.votes));
    } catch (e) { /* ignore */ }
  }

  function toast(message, ms) {
    const el = $('#toast');
    if (!el) return;
    el.textContent = message;
    el.hidden = false;
    clearTimeout(toast._t);
    toast._t = setTimeout(() => { el.hidden = true; }, ms || 2600);
  }

  async function api(path, opts) {
    const options = Object.assign({}, opts || {});
    options.headers = Object.assign({ 'Content-Type': 'application/json' }, options.headers || {});
    let res;
    try {
      res = await fetch(path, options);
    } catch (e) {
      const err = new Error('네트워크 연결을 확인해 주세요.');
      err.code = 'network';
      throw err;
    }
    let data = null;
    try { data = await res.json(); } catch (e) { data = null; }
    if (!res.ok || !data || data.ok === false) {
      const err = new Error((data && data.message) || '요청을 처리하지 못했어요. 잠시 후 다시 시도해 주세요.');
      err.status = res.status;
      err.code = data && data.error;
      err.fields = data && data.fields;
      throw err;
    }
    return data;
  }

  // ───────────────────────────── 본문 렌더 (XSS 안전 + 링크 + 유튜브 임베드) ─────────────────────────────

  const URL_RE = /https?:\/\/[^\s<]+/g;

  function youtubeIdFromUrl(rawUrl) {
    let url;
    try { url = new URL(rawUrl); } catch (e) { return ''; }
    const host = url.hostname.replace(/^www\./, '').toLowerCase();
    let id = '';
    if (host === 'youtu.be') id = url.pathname.replace(/^\//, '').split('/')[0];
    else if (host === 'youtube.com' || host === 'm.youtube.com' || host === 'music.youtube.com') {
      if (url.pathname === '/watch') id = url.searchParams.get('v') || '';
      else if (url.pathname.startsWith('/shorts/')) id = url.pathname.split('/')[2] || '';
      else if (url.pathname.startsWith('/embed/')) id = url.pathname.split('/')[2] || '';
      else if (url.pathname.startsWith('/live/')) id = url.pathname.split('/')[2] || '';
    }
    return /^[A-Za-z0-9_-]{11}$/.test(id) ? id : '';
  }

  function linkifyEscaped(escaped) {
    return escaped.replace(URL_RE, (match) => {
      const clean = match.replace(/[).,;!?]+$/, '');
      const trail = match.slice(clean.length);
      const yt = youtubeIdFromUrl(clean);
      if (yt) {
        return `<span class="yt-embed"><iframe src="https://www.youtube-nocookie.com/embed/${yt}" title="YouTube 영상" loading="lazy" allowfullscreen referrerpolicy="strict-origin-when-cross-origin"></iframe></span>${trail}`;
      }
      return `<a href="${clean}" target="_blank" rel="noopener noreferrer nofollow">${clean}</a>${trail}`;
    });
  }

  function renderBody(text) {
    const escaped = escapeHtml(text);
    const lines = escaped.split('\n');
    let html = '';
    let buf = [];
    const flush = () => {
      if (!buf.length) return;
      html += '<p>' + linkifyEscaped(buf.join('<br>')) + '</p>';
      buf = [];
    };
    lines.forEach((line) => {
      if (line.trim() === '') flush();
      else buf.push(line);
    });
    flush();
    return html || '<p></p>';
  }

  // ───────────────────────────── Turnstile ─────────────────────────────

  function loadTurnstileScript() {
    if (window.turnstile) return Promise.resolve(true);
    if (state.tsPromise) return state.tsPromise;
    state.tsPromise = new Promise((resolve) => {
      const s = document.createElement('script');
      s.src = 'https://challenges.cloudflare.com/turnstile/v0/api.js?render=explicit';
      s.async = true;
      s.defer = true;
      s.onload = () => resolve(true);
      s.onerror = () => resolve(false);
      document.head.appendChild(s);
    });
    return state.tsPromise;
  }

  async function mountTurnstile(el) {
    if (!el) return;
    const cfg = state.config;
    if (!cfg.turnstileEnabled || !cfg.turnstileSiteKey) return;
    const ok = await loadTurnstileScript();
    if (!ok || !window.turnstile) return;
    if (el.dataset.widgetId) {
      try { window.turnstile.remove(Number(el.dataset.widgetId)); } catch (e) { /* ignore */ }
      el.dataset.widgetId = '';
      el.innerHTML = '';
    }
    el.dataset.token = '';
    try {
      el.dataset.widgetId = String(window.turnstile.render(el, {
        sitekey: cfg.turnstileSiteKey,
        callback: (token) => { el.dataset.token = token || ''; },
        'expired-callback': () => { el.dataset.token = ''; },
        'error-callback': () => { el.dataset.token = ''; },
      }));
    } catch (e) { /* ignore */ }
  }

  function turnstileTokenOf(el) {
    if (!el) return '';
    return el.dataset.token || '';
  }

  // ───────────────────────────── 설정/통계 ─────────────────────────────

  function normalizeConfig(raw) {
    const cfg = Object.assign({}, FALLBACK_CONFIG, raw || {});
    cfg.adsense = Object.assign({}, FALLBACK_CONFIG.adsense, cfg.adsense || {});
    cfg.adsense.slots = Object.assign({}, FALLBACK_CONFIG.adsense.slots, cfg.adsense.slots || {});
    if (!Array.isArray(cfg.categories) || !cfg.categories.length) cfg.categories = FALLBACK_CONFIG.categories;
    if (!Array.isArray(cfg.industries) || !cfg.industries.length) cfg.industries = FALLBACK_CONFIG.industries;
    if (!Array.isArray(cfg.reportReasons) || !cfg.reportReasons.length) cfg.reportReasons = FALLBACK_CONFIG.reportReasons;
    cfg.limits = Object.assign({}, FALLBACK_CONFIG.limits, cfg.limits || {});
    cfg.stats = Object.assign({ posts: 0, comments: 0, todayPosts: 0 }, cfg.stats || {});
    return cfg;
  }

  async function refreshConfig() {
    try {
      const raw = await api('/api/config');
      state.config = normalizeConfig(raw);
      updateStats();
    } catch (e) { /* fallback 유지 */ }
  }

  function updateStats() {
    const el = $('#board-stats');
    if (!el) return;
    const s = state.config.stats || {};
    el.textContent = `글 ${formatNumber(s.posts)} · 댓글 ${formatNumber(s.comments)} · 오늘 새 글 ${formatNumber(s.todayPosts)} · 가입 없이 익명`;
  }

  // ───────────────────────────── 라우터 ─────────────────────────────

  function parseHash() {
    const raw = location.hash.replace(/^#\/?/, '');
    if (raw.startsWith('p/')) {
      const id = parseInt(raw.slice(2), 10);
      return { view: 'detail', id: Number.isFinite(id) ? id : null };
    }
    if (raw === 'write') return { view: 'write' };
    const qi = raw.indexOf('?');
    const qs = new URLSearchParams(qi >= 0 ? raw.slice(qi + 1) : raw);
    return { view: 'list', qs };
  }

  function buildListHash(patch) {
    const next = Object.assign({}, state.list, patch || {});
    const qs = new URLSearchParams();
    if (next.tab && next.tab !== 'all') qs.set('tab', next.tab);
    if (next.category) qs.set('category', next.category);
    if (next.industry) qs.set('industry', next.industry);
    if (next.q) qs.set('q', next.q);
    if (next.page && next.page > 1) qs.set('page', String(next.page));
    const s = qs.toString();
    return '#/' + (s ? '?' + s : '');
  }

  function showView(name) {
    $('#view-list').hidden = name !== 'list';
    $('#view-detail').hidden = name !== 'detail';
    $('#view-write').hidden = name !== 'write';
    if (name !== 'detail') { const ad = $('#ad-mid'); if (ad) ad.hidden = true; }
    if (name === 'list') document.title = '사장톡 — 자영업자 익명 커뮤니티 | 배달 수수료·세금·손님 썰·장사 고민';
    if (name === 'write') document.title = '글쓰기 — 사장톡';
  }

  async function route() {
    const r = parseHash();
    if (r.view === 'detail') {
      showView('detail');
      await loadDetail(r.id);
      window.scrollTo(0, 0);
      return;
    }
    if (r.view === 'write') {
      showView('write');
      setupWriteView();
      window.scrollTo(0, 0);
      return;
    }
    const tab = r.qs.get('tab') || 'all';
    state.list.tab = ['all', 'concept', 'best'].includes(tab) ? tab : 'all';
    state.list.category = r.qs.get('category') || '';
    state.list.industry = r.qs.get('industry') || '';
    state.list.q = (r.qs.get('q') || '').slice(0, 40);
    const page = parseInt(r.qs.get('page') || '1', 10);
    state.list.page = Number.isFinite(page) && page > 0 ? page : 1;
    showView('list');
    syncFilterUI();
    await loadList();
    window.scrollTo(0, 0);
  }

  // ───────────────────────────── 목록 ─────────────────────────────

  function syncFilterUI() {
    $$('#tabs .tab').forEach((btn) => {
      const on = btn.dataset.tab === state.list.tab;
      btn.classList.toggle('is-active', on);
      btn.setAttribute('aria-selected', on ? 'true' : 'false');
    });
    const catWrap = $('#category-chips');
    if (catWrap) {
      const items = [{ key: '', label: '전체 말머리' }].concat(state.config.categories.map((c) => ({ key: c.key, label: `${c.emoji} ${c.label}` })));
      catWrap.innerHTML = items.map((c) => `<button type="button" class="chip${state.list.category === c.key ? ' is-active' : ''}" data-filter="category" data-value="${escapeHtml(c.key)}">${escapeHtml(c.label)}</button>`).join('');
    }
    const indWrap = $('#industry-chips');
    if (indWrap) {
      const items = [{ key: '', label: '전체 업종' }].concat(state.config.industries.map((i) => ({ key: i.key, label: i.label })));
      indWrap.innerHTML = items.map((i) => `<button type="button" class="chip${state.list.industry === i.key ? ' is-active' : ''}" data-filter="industry" data-value="${escapeHtml(i.key)}">${escapeHtml(i.label)}</button>`).join('');
    }
    const input = $('#search-input');
    if (input && document.activeElement !== input) input.value = state.list.q || '';
  }

  function postItemHtml(p) {
    const badges = (p.isNotice ? '<span class="post-badge badge-notice">공지</span>' : '')
      + (p.isConcept && !p.isNotice ? '<span class="post-badge badge-concept">개념</span>' : '');
    return `<li class="post-item${p.isNotice ? ' is-notice' : ''}" data-id="${p.id}">
      <div class="post-row">
        <span class="post-cat cat-${escapeHtml(p.category)}">${escapeHtml(p.categoryLabel)}</span>
        <a class="post-title" href="#/p/${p.id}">${escapeHtml(p.title)}</a>
        <span class="post-comments">[${p.commentCount}]</span>
        ${badges}
        <span class="post-meta">
          <span class="m-author">${escapeHtml(p.authorDisplay)}</span>
          <span>${escapeHtml(p.industryLabel)}</span>
          <span>조회 ${formatNumber(p.views)}</span>
          <span class="m-up">공감 ${p.upvotes}</span>
          <span class="m-down">비추 ${p.downvotes}</span>
          <span>${escapeHtml(fmtDate(p.createdAt))}</span>
        </span>
      </div>
    </li>`;
  }

  function renderPagination(data) {
    const nav = $('#pagination');
    if (!nav) return;
    const totalPages = Math.max(1, data.totalPages || 1);
    const cur = data.page || 1;
    if (totalPages <= 1) { nav.innerHTML = ''; return; }
    const buttons = [];
    buttons.push(`<button type="button" class="page-btn" data-page="${cur - 1}" ${cur <= 1 ? 'disabled' : ''} aria-label="이전 페이지">‹</button>`);
    let start = Math.max(1, cur - 2);
    let end = Math.min(totalPages, start + 4);
    start = Math.max(1, end - 4);
    if (start > 1) buttons.push(`<button type="button" class="page-btn" data-page="1">1</button>${start > 2 ? '<span class="page-gap">…</span>' : ''}`);
    for (let p = start; p <= end; p += 1) {
      buttons.push(`<button type="button" class="page-btn${p === cur ? ' is-active' : ''}" data-page="${p}" ${p === cur ? 'aria-current="page"' : ''}>${p}</button>`);
    }
    if (end < totalPages) buttons.push(`${end < totalPages - 1 ? '<span class="page-gap">…</span>' : ''}<button type="button" class="page-btn" data-page="${totalPages}">${totalPages}</button>`);
    buttons.push(`<button type="button" class="page-btn" data-page="${cur + 1}" ${cur >= totalPages ? 'disabled' : ''} aria-label="다음 페이지">›</button>`);
    nav.innerHTML = buttons.join('');
  }

  function renderList(data) {
    const list = $('#post-list');
    const empty = $('#list-empty');
    const err = $('#list-error');
    err.hidden = true;
    if (!data.posts || !data.posts.length) {
      list.innerHTML = '';
      empty.hidden = false;
      if (state.list.q) empty.textContent = `‘${state.list.q}’ 검색 결과가 없어요. 다른 검색어로 찾아보세요.`;
      else if (state.list.tab === 'best') empty.textContent = '최근 48시간 안에 인기 글이 없어요. 첫 글을 써 보세요!';
      else if (state.list.tab === 'concept') empty.textContent = '아직 개념글이 없어요. 공감 5개를 모으면 개념글로 올라갑니다!';
      else empty.textContent = '조건에 맞는 글이 없어요. 첫 글을 써 보세요!';
    } else {
      empty.hidden = true;
      list.innerHTML = data.posts.map(postItemHtml).join('');
    }
    renderPagination(data);
  }

  async function loadList() {
    state.list.loading = true;
    const qs = new URLSearchParams();
    qs.set('tab', state.list.tab);
    if (state.list.category) qs.set('category', state.list.category);
    if (state.list.industry) qs.set('industry', state.list.industry);
    if (state.list.q) qs.set('q', state.list.q);
    qs.set('page', String(state.list.page));
    try {
      const data = await api('/api/posts?' + qs.toString());
      state.list.data = data;
      renderList(data);
    } catch (e) {
      const err = $('#list-error');
      err.textContent = e.message || '글 목록을 불러오지 못했어요.';
      err.hidden = false;
      $('#post-list').innerHTML = '';
      $('#pagination').innerHTML = '';
    } finally {
      state.list.loading = false;
    }
  }

  // ───────────────────────────── 상세 ─────────────────────────────

  function voteButtonHtml(target, id, type, count, myVote) {
    const on = myVote === (type === 'up' ? 1 : -1);
    const label = type === 'up' ? '👍 공감·힘내요' : '👎 비추천';
    return `<button type="button" class="vote-btn vote-${type}${on ? ' is-on' : ''}" data-action="vote" data-target="${target}" data-id="${id}" data-type="${type}" aria-pressed="${on ? 'true' : 'false'}">${label} <span class="count">${formatNumber(count)}</span></button>`;
  }

  function commentItemHtml(c, votes) {
    const my = votes.comments && votes.comments[c.id] ? Number(votes.comments[c.id]) : 0;
    const isReply = c.parentId !== null && c.parentId !== undefined;
    const hidden = !!c.isHidden;
    const actions = hidden ? '' : `<div class="comment-actions">
        ${voteButtonHtml('comment', c.id, 'up', c.upvotes, my)}
        ${voteButtonHtml('comment', c.id, 'down', c.downvotes, my)}
        <button type="button" class="text-btn" data-action="reply" data-id="${c.id}">↳ 답글</button>
        <button type="button" class="text-btn" data-action="report-comment" data-id="${c.id}">신고</button>
        <button type="button" class="text-btn is-danger" data-action="delete-comment" data-id="${c.id}">삭제</button>
      </div>`;
    return `<li class="comment-item${isReply ? ' is-reply' : ''}${hidden ? ' is-hidden' : ''}" data-cid="${c.id}">
      <div class="comment-top">
        ${isReply ? '<span class="comment-reply-tag">↳ 답글</span>' : ''}
        <span class="comment-nick">${escapeHtml(hidden ? '숨김' : c.authorDisplay)}</span>
        <span>${escapeHtml(fmtDateTime(c.createdAt))}</span>
      </div>
      <div class="comment-body${hidden ? ' is-hidden' : ''}">${hidden ? '신고가 누적되어 가려진 댓글입니다.' : escapeHtml(c.body)}</div>
      ${actions}
    </li>`;
  }

  function buildCommentTree(comments) {
    const tops = comments.filter((c) => c.parentId === null || c.parentId === undefined);
    const repliesBy = {};
    comments.forEach((c) => {
      if (c.parentId !== null && c.parentId !== undefined) {
        const key = String(c.parentId);
        (repliesBy[key] = repliesBy[key] || []).push(c);
      }
    });
    return { tops, repliesBy };
  }

  function renderDetail() {
    const d = state.detail;
    const errEl = $('#detail-error');
    errEl.hidden = true;
    if (!d.data) return;
    const p = d.data.post;
    const votes = d.votes || { post: 0, comments: {} };
    const myPostVote = Number(votes.post) || 0;
    const article = $('#post-article');
    const badges = (p.isNotice ? '<span class="post-badge badge-notice">공지</span> ' : '')
      + (p.isConcept ? '<span class="post-badge badge-concept">개념글</span>' : '');
    article.className = 'post-article' + (p.isNotice ? ' is-notice' : '');
    article.innerHTML = `
      <div class="article-head">
        <span class="article-cat">${escapeHtml(p.categoryLabel)}</span> ${badges}
        <h1 class="article-title">${escapeHtml(p.title)}</h1>
        <div class="article-meta">
          <span class="m-author">${escapeHtml(p.authorDisplay)}</span>
          <span>${escapeHtml(p.industryLabel)}</span>
          <span>${escapeHtml(fmtDateTime(p.createdAt))}</span>
          <span>조회 ${formatNumber(p.views)}</span>
        </div>
      </div>
      <div class="article-body">${renderBody(p.body)}</div>
      <div class="article-actions">
        ${voteButtonHtml('post', p.id, 'up', p.upvotes, myPostVote)}
        ${voteButtonHtml('post', p.id, 'down', p.downvotes, myPostVote)}
        <span class="spacer"></span>
        <button type="button" class="text-btn" data-action="report-post" data-id="${p.id}">🚨 신고</button>
        <button type="button" class="text-btn is-danger" data-action="delete-post" data-id="${p.id}">🗑️ 삭제</button>
      </div>`;

    const comments = (d.data.comments || []).slice().sort((a, b) => (a.createdAt < b.createdAt ? -1 : a.createdAt > b.createdAt ? 1 : a.id - b.id));
    const tree = buildCommentTree(comments);
    const html = [];
    tree.tops.forEach((c) => {
      html.push(commentItemHtml(c, votes));
      (tree.repliesBy[String(c.id)] || []).forEach((r) => html.push(commentItemHtml(r, votes)));
    });
    $('#comment-list').innerHTML = html.join('');
    const visibleCount = comments.filter((c) => !c.isHidden).length;
    $('#comment-count').textContent = String(visibleCount);
    document.title = `${p.title} — 사장톡`;
  }

  function renderDetailError(e) {
    $('#post-article').innerHTML = '';
    $('#comment-list').innerHTML = '';
    $('#comment-count').textContent = '0';
    const errEl = $('#detail-error');
    errEl.textContent = (e && e.message) || '글을 불러오지 못했어요.';
    errEl.hidden = false;
    document.title = '사장톡 — 자영업자 익명 커뮤니티';
  }

  async function loadDetail(id) {
    if (!id) {
      state.detail = { postId: null, data: null, votes: { post: 0, comments: {} } };
      renderDetailError(new Error('없는 글 주소예요.'));
      return;
    }
    try {
      const data = await api(`/api/posts/${id}`);
      state.detail = { postId: id, data, votes: loadVotes(id) };
      renderDetail();
      activateMidAd();
      mountTurnstile($('#comment-turnstile'));
    } catch (e) {
      state.detail = { postId: id, data: null, votes: { post: 0, comments: {} } };
      renderDetailError(e);
    }
  }

  function activateMidAd() {
    const ad = $('#ad-mid');
    if (!ad) return;
    const cfg = state.config.adsense || {};
    if (!cfg.enabled) return;
    if (!state.midAdPushed) {
      // 숨김 상태에서 인아티클 <ins>가 DOM에 있으면 하단 멀티플렉스 push가 밀리므로,
      // 상세 진입 시점에 template에서 꺼내 붙이고 바로 push한다.
      const tpl = $('#ad-mid-template');
      if (tpl && tpl.content && !ad.querySelector('ins.adsbygoogle')) {
        ad.appendChild(tpl.content.cloneNode(true));
      }
      ad.hidden = false;
      state.midAdPushed = true;
      try { (window.adsbygoogle = window.adsbygoogle || []).push({}); } catch (e) { /* ignore */ }
    } else {
      ad.hidden = false;
    }
  }

  function updateVoteUI(target, id) {
    const d = state.detail;
    if (!d.data) return;
    if (target === 'post') {
      const p = d.data.post;
      const my = Number(d.votes.post) || 0;
      $$('.vote-btn[data-target="post"]').forEach((btn) => {
        const type = btn.dataset.type;
        const on = (type === 'up' && my === 1) || (type === 'down' && my === -1);
        btn.classList.toggle('is-on', on);
        btn.setAttribute('aria-pressed', on ? 'true' : 'false');
        const count = btn.querySelector('.count');
        if (count) count.textContent = formatNumber(type === 'up' ? p.upvotes : p.downvotes);
      });
      return;
    }
    const c = (d.data.comments || []).find((x) => x.id === id);
    if (!c) return;
    const my = Number((d.votes.comments || {})[id]) || 0;
    const li = document.querySelector(`.comment-item[data-cid="${id}"]`);
    if (!li) return;
    $$('.vote-btn', li).forEach((btn) => {
      const type = btn.dataset.type;
      const on = (type === 'up' && my === 1) || (type === 'down' && my === -1);
      btn.classList.toggle('is-on', on);
      btn.setAttribute('aria-pressed', on ? 'true' : 'false');
      const count = btn.querySelector('.count');
      if (count) count.textContent = formatNumber(type === 'up' ? c.upvotes : c.downvotes);
    });
  }

  async function handleVote(target, id, type) {
    try {
      const base = target === 'post' ? 'posts' : 'comments';
      const data = await api(`/api/${base}/${id}/vote`, { method: 'POST', body: JSON.stringify({ type, voter: state.voter }) });
      const d = state.detail;
      if (!d.data) return;
      if (target === 'post') {
        d.data.post.upvotes = data.upvotes;
        d.data.post.downvotes = data.downvotes;
        d.data.post.isConcept = !!data.isConcept;
        d.votes.post = data.myVote;
      } else {
        const c = (d.data.comments || []).find((x) => x.id === id);
        if (c) { c.upvotes = data.upvotes; c.downvotes = data.downvotes; }
        d.votes.comments = d.votes.comments || {};
        d.votes.comments[id] = data.myVote;
      }
      saveVotes();
      updateVoteUI(target, id);
    } catch (e) {
      toast(e.message || '잠시 후 다시 시도해 주세요.');
    }
  }

  // ───────────────────────────── 모달 ─────────────────────────────

  let modalConfirm = null;

  function openModal(opts) {
    $('#modal-title').textContent = opts.title || '';
    $('#modal-body').innerHTML = opts.bodyHtml || '';
    $('#modal-error').textContent = '';
    const confirmBtn = $('#modal-confirm');
    confirmBtn.textContent = opts.confirmLabel || '확인';
    confirmBtn.disabled = false;
    confirmBtn.hidden = !!opts.hideConfirm;
    modalConfirm = opts.onConfirm || null;
    $('#modal').hidden = false;
    const focusEl = $('#modal-body input, #modal-body select, #modal-body textarea');
    if (focusEl) setTimeout(() => focusEl.focus(), 30);
  }

  function closeModal() {
    $('#modal').hidden = true;
    modalConfirm = null;
  }

  function openReportModal(targetType, id) {
    const reasons = state.config.reportReasons.map((r) => `<option value="${escapeHtml(r.key)}">${escapeHtml(r.label)}</option>`).join('');
    openModal({
      title: '🚨 신고하기',
      bodyHtml: `<p>신고 사유를 골라 주세요. 신고가 3회 누적되면 자동으로 가려집니다.</p>
        <div class="field"><label for="report-reason">사유</label><select id="report-reason">${reasons}</select></div>
        <div class="field"><label for="report-detail">설명 (선택, 200자 이내)</label><textarea id="report-detail" rows="2" maxlength="200" placeholder="예) 광고 링크가 있습니다"></textarea></div>`,
      confirmLabel: '신고 접수',
      onConfirm: async () => {
        const reason = $('#report-reason').value;
        const detail = $('#report-detail').value.trim();
        const base = targetType === 'post' ? 'posts' : 'comments';
        const data = await api(`/api/${base}/${id}/report`, { method: 'POST', body: JSON.stringify({ reason, detail, voter: state.voter }) });
        closeModal();
        toast(data.message || '신고가 접수됐어요.');
        if (state.detail.postId) await loadDetail(state.detail.postId);
        else await loadList();
      },
    });
  }

  function openDeleteModal(targetType, id) {
    openModal({
      title: '🗑️ 삭제 확인',
      bodyHtml: `<p>${targetType === 'post' ? '글' : '댓글'}을 삭제하려면 작성할 때 정한 숫자 4자리 비밀번호를 입력해 주세요.${targetType === 'post' ? ' 댓글도 함께 삭제됩니다.' : ' 답글이 달린 댓글이면 답글도 함께 삭제됩니다.'}</p>
        <div class="field"><label for="delete-password">삭제 비밀번호</label><input id="delete-password" type="password" inputmode="numeric" maxlength="4" pattern="\\d{4}" placeholder="0000" autocomplete="off"></div>`,
      confirmLabel: '삭제',
      onConfirm: async () => {
        const password = $('#delete-password').value.trim();
        if (!/^\d{4}$/.test(password)) throw new Error('숫자 4자리 비밀번호를 입력해 주세요.');
        const base = targetType === 'post' ? 'posts' : 'comments';
        const data = await api(`/api/${base}/${id}/delete`, { method: 'POST', body: JSON.stringify({ password }) });
        closeModal();
        toast(data.message || '삭제했어요.');
        refreshConfig();
        if (targetType === 'post') {
          location.hash = buildListHash({});
        } else {
          await loadDetail(state.detail.postId);
        }
      },
    });
  }

  // ───────────────────────────── 댓글/답글 ─────────────────────────────

  function openReplyForm(cid) {
    const li = document.querySelector(`.comment-item[data-cid="${cid}"]`);
    if (!li) return;
    const existing = li.querySelector('.reply-form');
    if (existing) { existing.remove(); return; }
    $$('.reply-form').forEach((el) => el.remove());
    const form = document.createElement('form');
    form.className = 'reply-form';
    form.dataset.parentId = String(cid);
    form.setAttribute('autocomplete', 'off');
    form.innerHTML = `
      <div class="field"><label class="sr-only" for="reply-body-${cid}">답글 내용</label><textarea id="reply-body-${cid}" name="body" rows="2" maxlength="500" placeholder="답글을 남겨 주세요 (개인정보·연락처 금지)" required></textarea></div>
      <div class="form-row form-row-2">
        <div class="field"><label class="sr-only" for="reply-nick-${cid}">닉네임</label><input id="reply-nick-${cid}" name="nickname" type="text" maxlength="12" placeholder="닉네임 (ㅇㅇ)"></div>
        <div class="field"><label class="sr-only" for="reply-pw-${cid}">삭제 비밀번호</label><input id="reply-pw-${cid}" name="password" type="password" inputmode="numeric" maxlength="4" placeholder="삭제 비밀번호 4자리" required></div>
      </div>
      <input class="hp-field" name="website" type="text" tabindex="-1" autocomplete="off" aria-hidden="true">
      <div class="turnstile-wrap reply-turnstile"></div>
      <div class="form-actions"><span class="form-error" role="alert"></span><button type="submit" class="btn btn-primary btn-sm">답글 등록</button></div>`;
    li.appendChild(form);
    mountTurnstile(form.querySelector('.reply-turnstile'));
    form.addEventListener('submit', async (ev) => {
      ev.preventDefault();
      const errEl = form.querySelector('.form-error');
      errEl.textContent = '';
      const fd = new FormData(form);
      const password = String(fd.get('password') || '').trim();
      if (!/^\d{4}$/.test(password)) { errEl.textContent = '숫자 4자리 비밀번호를 입력해 주세요.'; return; }
      const submitBtn = form.querySelector('button[type="submit"]');
      submitBtn.disabled = true;
      try {
        const data = await api(`/api/posts/${state.detail.postId}/comments`, {
          method: 'POST',
          body: JSON.stringify({
            body: String(fd.get('body') || ''),
            nickname: String(fd.get('nickname') || ''),
            password,
            parentId: cid,
            website: String(fd.get('website') || ''),
            voter: state.voter,
            turnstileToken: turnstileTokenOf(form.querySelector('.reply-turnstile')),
          }),
        });
        toast(data.message || '답글을 등록했어요.');
        refreshConfig();
        await loadDetail(state.detail.postId);
      } catch (e) {
        errEl.textContent = e.message;
      } finally {
        submitBtn.disabled = false;
      }
    });
    const ta = form.querySelector('textarea');
    if (ta) setTimeout(() => ta.focus(), 30);
  }

  // ───────────────────────────── 글쓰기 ─────────────────────────────

  function fillWriteOptions() {
    const catSel = $('#w-category');
    const indSel = $('#w-industry');
    if (catSel && !catSel.options.length) {
      catSel.innerHTML = state.config.categories.map((c) => `<option value="${escapeHtml(c.key)}">${escapeHtml(c.emoji + ' ' + c.label)}</option>`).join('');
    }
    if (indSel && !indSel.options.length) {
      indSel.innerHTML = state.config.industries.map((i) => `<option value="${escapeHtml(i.key)}">${escapeHtml(i.label)}</option>`).join('');
    }
  }

  function setupWriteView() {
    fillWriteOptions();
    if (!state.writeDefaultsDone) {
      state.writeDefaultsDone = true;
      try {
        const savedNick = localStorage.getItem('sajang_nick');
        if (savedNick && $('#w-nickname') && !$('#w-nickname').value) $('#w-nickname').value = savedNick;
        const savedInd = localStorage.getItem('sajang_industry');
        if (savedInd && $('#w-industry')) $('#w-industry').value = savedInd;
      } catch (e) { /* ignore */ }
    }
    mountTurnstile($('#write-turnstile'));
    $('#write-error').textContent = '';
  }

  async function submitWrite(ev) {
    ev.preventDefault();
    const errEl = $('#write-error');
    errEl.textContent = '';
    const password = $('#w-password').value.trim();
    if (!/^\d{4}$/.test(password)) { errEl.textContent = '삭제 비밀번호는 숫자 4자리로 정해 주세요.'; return; }
    const title = $('#w-title').value.trim();
    const body = $('#w-body').value;
    if (title.length < 2) { errEl.textContent = '제목은 2자 이상 적어 주세요.'; return; }
    if (body.trim().length < 10) { errEl.textContent = '본문은 10자 이상 적어 주세요.'; return; }
    const payload = {
      category: $('#w-category').value,
      industry: $('#w-industry').value,
      nickname: $('#w-nickname').value.trim(),
      title,
      body,
      password,
      website: $('#w-website').value,
      voter: state.voter,
      turnstileToken: turnstileTokenOf($('#write-turnstile')),
    };
    const btn = $('#btn-submit-post');
    btn.disabled = true;
    try {
      const data = await api('/api/posts', { method: 'POST', body: JSON.stringify(payload) });
      try {
        localStorage.setItem('sajang_nick', payload.nickname || '');
        localStorage.setItem('sajang_industry', payload.industry || '');
      } catch (e) { /* ignore */ }
      toast(data.message || '글을 등록했어요.');
      $('#write-form').reset();
      state.writeDefaultsDone = false;
      fillWriteOptions();
      refreshConfig();
      location.hash = `#/p/${data.post.id}`;
    } catch (e) {
      errEl.textContent = e.message || '글을 등록하지 못했어요.';
    } finally {
      btn.disabled = false;
    }
  }

  // ───────────────────────────── 이벤트 ─────────────────────────────

  function bindEvents() {
    window.addEventListener('hashchange', route);

    $('#btn-write').addEventListener('click', () => { location.hash = '#/write'; });
    $('#btn-back').addEventListener('click', () => { location.hash = buildListHash({}); });
    $('#btn-write-cancel').addEventListener('click', () => { location.hash = buildListHash({}); });

    $('#tabs').addEventListener('click', (ev) => {
      const btn = ev.target.closest('.tab');
      if (!btn) return;
      location.hash = buildListHash({ tab: btn.dataset.tab, page: 1 });
    });

    $('#category-chips').addEventListener('click', (ev) => {
      const chip = ev.target.closest('.chip');
      if (!chip) return;
      const val = chip.dataset.value || '';
      location.hash = buildListHash({ category: state.list.category === val ? '' : val, page: 1 });
    });

    $('#industry-chips').addEventListener('click', (ev) => {
      const chip = ev.target.closest('.chip');
      if (!chip) return;
      const val = chip.dataset.value || '';
      location.hash = buildListHash({ industry: state.list.industry === val ? '' : val, page: 1 });
    });

    $('#search-form').addEventListener('submit', (ev) => {
      ev.preventDefault();
      const q = ($('#search-input').value || '').replace(/\s+/g, ' ').trim().slice(0, 40);
      location.hash = buildListHash({ q, page: 1 });
    });

    $('#pagination').addEventListener('click', (ev) => {
      const btn = ev.target.closest('.page-btn');
      if (!btn || btn.disabled) return;
      const page = parseInt(btn.dataset.page, 10);
      if (!Number.isFinite(page) || page < 1) return;
      location.hash = buildListHash({ page });
    });

    $('#post-article').addEventListener('click', (ev) => {
      const btn = ev.target.closest('[data-action]');
      if (!btn) return;
      const action = btn.dataset.action;
      const id = parseInt(btn.dataset.id, 10);
      if (action === 'vote') handleVote(btn.dataset.target, id, btn.dataset.type);
      else if (action === 'report-post') openReportModal('post', id);
      else if (action === 'delete-post') openDeleteModal('post', id);
    });

    $('#comment-list').addEventListener('click', (ev) => {
      const btn = ev.target.closest('[data-action]');
      if (!btn) return;
      const action = btn.dataset.action;
      const id = parseInt(btn.dataset.id, 10);
      if (action === 'vote') handleVote(btn.dataset.target, id, btn.dataset.type);
      else if (action === 'reply') openReplyForm(id);
      else if (action === 'report-comment') openReportModal('comment', id);
      else if (action === 'delete-comment') openDeleteModal('comment', id);
    });

    $('#comment-form').addEventListener('submit', async (ev) => {
      ev.preventDefault();
      const errEl = $('#comment-error');
      errEl.textContent = '';
      if (!state.detail.postId) return;
      const password = $('#c-password').value.trim();
      if (!/^\d{4}$/.test(password)) { errEl.textContent = '숫자 4자리 삭제 비밀번호를 입력해 주세요.'; return; }
      const body = $('#c-body').value;
      if (!body.trim()) { errEl.textContent = '댓글 내용을 적어 주세요.'; return; }
      const btn = $('#btn-submit-comment');
      btn.disabled = true;
      try {
        const data = await api(`/api/posts/${state.detail.postId}/comments`, {
          method: 'POST',
          body: JSON.stringify({
            body,
            nickname: $('#c-nickname').value.trim(),
            password,
            website: $('#c-website').value,
            voter: state.voter,
            turnstileToken: turnstileTokenOf($('#comment-turnstile')),
          }),
        });
        toast(data.message || '댓글을 등록했어요.');
        refreshConfig();
        await loadDetail(state.detail.postId);
      } catch (e) {
        errEl.textContent = e.message || '댓글을 등록하지 못했어요.';
      } finally {
        btn.disabled = false;
      }
    });

    $('#write-form').addEventListener('submit', submitWrite);

    $('#modal-close').addEventListener('click', closeModal);
    $('#modal-cancel').addEventListener('click', closeModal);
    $('#modal').addEventListener('click', (ev) => { if (ev.target === $('#modal')) closeModal(); });
    document.addEventListener('keydown', (ev) => {
      if (ev.key === 'Escape' && !$('#modal').hidden) closeModal();
    });
    $('#modal-confirm').addEventListener('click', async () => {
      if (!modalConfirm) return;
      const btn = $('#modal-confirm');
      const errEl = $('#modal-error');
      errEl.textContent = '';
      btn.disabled = true;
      try {
        await modalConfirm();
      } catch (e) {
        errEl.textContent = e.message || '처리하지 못했어요.';
      } finally {
        btn.disabled = false;
      }
    });
  }

  // ───────────────────────────── 시작 ─────────────────────────────

  async function init() {
    state.voter = getVoterId();
    bindEvents();
    await refreshConfig();
    fillWriteOptions();
    await route();
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
  else init();

  // 테스트(QuickJS)·디버그용 노출
  window.SajangTalkCore = {
    escapeHtml, formatNumber, fmtDate, fmtDateTime, renderBody, linkifyEscaped, youtubeIdFromUrl,
    parseHash, buildListHash, postItemHtml, commentItemHtml, buildCommentTree, voteButtonHtml,
    normalizeConfig, hotScore: null, FALLBACK_CONFIG,
  };
})();

/* 🏪 사장톡 — 관리자 페이지 스크립트 */
(function () {
  'use strict';

  const $ = (sel, root) => (root || document).querySelector(sel);
  const $$ = (sel, root) => Array.from((root || document).querySelectorAll(sel));

  const state = { panel: 'reports', reportStatus: 'open', postsStatus: 'all', postsQ: '', commentsStatus: 'all', overview: null };

  function escapeHtml(value) {
    return String(value === null || value === undefined ? '' : value)
      .replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;').replace(/'/g, '&#39;');
  }

  function fmtNum(n) {
    const num = Number(n);
    if (!Number.isFinite(num)) return '0';
    return String(Math.trunc(num)).replace(/\B(?=(\d{3})+(?!\d))/g, ',');
  }

  function fmtDateTime(iso) {
    const ms = Date.parse(iso);
    if (!Number.isFinite(ms)) return '';
    const d = new Date(ms + 9 * 3600 * 1000);
    const p = (x) => String(x).padStart(2, '0');
    return `${d.getUTCFullYear()}.${p(d.getUTCMonth() + 1)}.${p(d.getUTCDate())} ${p(d.getUTCHours())}:${p(d.getUTCMinutes())}`;
  }

  function shortHash(h) { return h ? String(h).slice(0, 10) : '-'; }

  function toast(message) {
    const el = $('#toast');
    el.textContent = message;
    el.hidden = false;
    clearTimeout(toast._t);
    toast._t = setTimeout(() => { el.hidden = true; }, 2400);
  }

  function showError(message) {
    const el = $('#admin-error');
    if (!message) { el.hidden = true; el.textContent = ''; return; }
    el.textContent = message;
    el.hidden = false;
  }

  async function api(path, opts) {
    const options = Object.assign({}, opts || {});
    options.headers = Object.assign({ 'Content-Type': 'application/json' }, options.headers || {});
    const res = await fetch(path, options);
    let data = null;
    try { data = await res.json(); } catch (e) { data = null; }
    if (res.status === 401 && path !== '/api/admin/login') {
      showLogin();
      const err = new Error('관리자 로그인이 필요해요.');
      err.status = 401;
      throw err;
    }
    if (!res.ok || !data || data.ok === false) {
      const err = new Error((data && data.message) || '요청을 처리하지 못했어요.');
      err.status = res.status;
      err.code = data && data.error;
      throw err;
    }
    return data;
  }

  // ── 로그인 ──
  function showLogin() {
    $('#login-view').hidden = false;
    $('#dash-view').hidden = true;
    $('#btn-logout').hidden = true;
  }

  function showDash() {
    $('#login-view').hidden = true;
    $('#dash-view').hidden = false;
    $('#btn-logout').hidden = false;
  }

  async function onLogin(ev) {
    ev.preventDefault();
    const errEl = $('#login-error');
    errEl.textContent = '';
    const password = $('#admin-password').value;
    if (!password) { errEl.textContent = '비밀번호를 입력해 주세요.'; return; }
    const btn = $('#btn-login');
    btn.disabled = true;
    try {
      await api('/api/admin/login', { method: 'POST', body: JSON.stringify({ password }) });
      $('#admin-password').value = '';
      showDash();
      await reloadAll();
    } catch (e) {
      errEl.textContent = e.message || '로그인에 실패했어요.';
    } finally {
      btn.disabled = false;
    }
  }

  async function onLogout() {
    try { await api('/api/admin/logout', { method: 'POST', body: '{}' }); } catch (e) { /* ignore */ }
    showLogin();
  }

  // ── 탭 ──
  function switchPanel(name) {
    state.panel = name;
    $$('.admin-tab').forEach((b) => b.classList.toggle('is-active', b.dataset.panel === name));
    ['reports', 'posts', 'comments', 'blocks', 'stats'].forEach((p) => {
      const el = $(`#panel-${p}`);
      if (el) el.hidden = p !== name;
    });
    if (name === 'reports') loadReports();
    if (name === 'posts') loadPosts();
    if (name === 'comments') loadComments();
    if (name === 'blocks') loadBlocks();
    if (name === 'stats') loadOverview();
  }

  // ── 개요/통계 ──
  function renderStats(stats) {
    const t = stats.totals;
    const cards = [
      ['공개 글', t.posts], ['공개 댓글', t.comments], ['누적 조회', t.views],
      ['가려진 글', t.hiddenPosts], ['가려진 댓글', t.hiddenComments],
      ['미처리 신고', t.openReports], ['공지 글', t.notices], ['차단 IP 해시', t.blockedIps],
    ];
    $('#stat-grid').innerHTML = cards.map(([label, value]) => `<div class="stat-card"><span class="stat-label">${escapeHtml(label)}</span><strong class="stat-value">${fmtNum(value)}</strong></div>`).join('');
    $('#pill-reports').textContent = String(t.openReports);
    $('#stats-tbody').innerHTML = stats.daily.map((d) => `<tr><td>${escapeHtml(d.day)}</td><td>${fmtNum(d.posts)}</td><td>${fmtNum(d.comments)}</td><td>${fmtNum(d.views)}</td></tr>`).join('');
    $('#top-posts').innerHTML = (stats.topPosts || []).map((p) => `<li><a href="/#/p/${p.id}" target="_blank" rel="noopener">${escapeHtml(p.title)}</a> <span class="muted">조회 ${fmtNum(p.views)} · 공감 ${p.upvotes} · 댓글 ${p.commentCount}</span></li>`).join('');
  }

  async function loadOverview() {
    try {
      const data = await api('/api/admin/overview');
      state.overview = data.stats;
      renderStats(data.stats);
      showError('');
    } catch (e) { if (e.status !== 401) showError(e.message); }
  }

  // ── 신고함 ──
  function reportCard(r) {
    const targetLabel = r.targetType === 'post' ? '글' : '댓글';
    return `<article class="card" data-report-id="${r.id}">
      <div class="card-head">
        <span class="badge badge-target">${targetLabel} #${r.targetId}</span>
        <span class="badge badge-reason">${escapeHtml(r.reasonLabel)}</span>
        ${r.targetHidden ? '<span class="badge badge-hidden">가려짐</span>' : '<span class="badge badge-open">공개중</span>'}
        <span class="badge badge-count">신고 ${r.targetReportCount}회</span>
        <span class="muted">${escapeHtml(fmtDateTime(r.createdAt))}</span>
      </div>
      <p class="card-preview">${escapeHtml(r.preview || '(원문 없음)')}</p>
      ${r.detail ? `<p class="card-detail">신고 설명: ${escapeHtml(r.detail)}</p>` : ''}
      <p class="card-meta">작성자 ${escapeHtml(r.authorNick || '-')} (${escapeHtml(r.ipPrefix || '-')}) · IP 해시 <code>${escapeHtml(shortHash(r.ipHash))}</code></p>
      <div class="card-actions">
        ${r.targetHidden
          ? `<button type="button" class="btn btn-sm" data-act="${r.targetType}-restore" data-id="${r.targetId}">복원</button>`
          : `<button type="button" class="btn btn-sm" data-act="${r.targetType}-hide" data-id="${r.targetId}">가리기</button>`}
        <button type="button" class="btn btn-sm btn-primary" data-act="report-resolve" data-id="${r.id}">처리 완료</button>
        <button type="button" class="btn btn-sm" data-act="report-dismiss" data-id="${r.id}" data-target-type="${r.targetType}" data-target-id="${r.targetId}">기각(복원)</button>
        ${r.ipHash ? `<button type="button" class="btn btn-sm btn-danger" data-act="block-ip" data-hash="${escapeHtml(r.ipHash)}" data-prefix="${escapeHtml(r.ipPrefix || '')}" data-reason="신고 처리">IP 차단</button>` : ''}
        <a class="btn btn-sm" href="/#/p/${r.targetType === 'post' ? r.targetId : ''}" target="_blank" rel="noopener" data-act="link-post" data-target-type="${r.targetType}" data-id="${r.targetId}">글 보기</a>
      </div>
    </article>`;
  }

  async function loadReports() {
    try {
      const data = await api(`/api/admin/reports?status=${state.reportStatus}`);
      const el = $('#reports-list');
      if (!data.reports.length) { el.innerHTML = '<p class="empty">신고가 없어요. 🌿</p>'; return; }
      el.innerHTML = data.reports.map(reportCard).join('');
    } catch (e) { if (e.status !== 401) showError(e.message); }
  }

  // ── 글 관리 ──
  function postCard(p) {
    return `<article class="card" data-post-id="${p.id}">
      <div class="card-head">
        <span class="badge badge-target">#${p.id}</span>
        <span class="badge">${escapeHtml(p.categoryLabel)}</span>
        <span class="badge">${escapeHtml(p.industryLabel)}</span>
        ${p.isNotice ? '<span class="badge badge-notice">공지</span>' : ''}
        ${p.isHidden ? '<span class="badge badge-hidden">가려짐</span>' : ''}
        ${p.isSeed ? '<span class="badge badge-seed">시드</span>' : ''}
        ${p.reportCount ? `<span class="badge badge-count">신고 ${p.reportCount}</span>` : ''}
        <span class="muted">${escapeHtml(fmtDateTime(p.createdAt))}</span>
      </div>
      <p class="card-title"><a href="/#/p/${p.id}" target="_blank" rel="noopener">${escapeHtml(p.title)}</a></p>
      <p class="card-meta">${escapeHtml(p.authorNick)} (${escapeHtml(p.ipPrefix || '-')}) · IP 해시 <code>${escapeHtml(shortHash(p.ipHash))}</code> · 조회 ${fmtNum(p.views)} · 공감 ${p.upvotes} · 비추 ${p.downvotes} · 댓글 ${p.commentCount}</p>
      <div class="card-actions">
        ${p.isHidden
          ? `<button type="button" class="btn btn-sm" data-act="post-restore" data-id="${p.id}">복원</button>`
          : `<button type="button" class="btn btn-sm" data-act="post-hide" data-id="${p.id}">가리기</button>`}
        ${p.isNotice
          ? `<button type="button" class="btn btn-sm" data-act="post-unpin" data-id="${p.id}">공지 해제</button>`
          : `<button type="button" class="btn btn-sm" data-act="post-pin" data-id="${p.id}">공지 고정</button>`}
        ${p.ipHash ? `<button type="button" class="btn btn-sm btn-danger" data-act="block-ip" data-hash="${escapeHtml(p.ipHash)}" data-prefix="${escapeHtml(p.ipPrefix || '')}" data-reason="글 차단">IP 차단</button>` : ''}
        <button type="button" class="btn btn-sm btn-danger" data-act="post-delete" data-id="${p.id}" data-title="${escapeHtml(p.title)}">삭제</button>
      </div>
    </article>`;
  }

  async function loadPosts() {
    try {
      const qs = new URLSearchParams({ status: state.postsStatus });
      if (state.postsQ) qs.set('q', state.postsQ);
      const data = await api('/api/admin/posts?' + qs.toString());
      const el = $('#posts-list');
      if (!data.posts.length) { el.innerHTML = '<p class="empty">글이 없어요.</p>'; return; }
      el.innerHTML = data.posts.map(postCard).join('');
    } catch (e) { if (e.status !== 401) showError(e.message); }
  }

  // ── 댓글 관리 ──
  function commentCard(c) {
    return `<article class="card" data-comment-id="${c.id}">
      <div class="card-head">
        <span class="badge badge-target">댓글 #${c.id}</span>
        ${c.parentId ? '<span class="badge">답글</span>' : ''}
        ${c.isHidden ? '<span class="badge badge-hidden">가려짐</span>' : ''}
        ${c.isSeed ? '<span class="badge badge-seed">시드</span>' : ''}
        ${c.reportCount ? `<span class="badge badge-count">신고 ${c.reportCount}</span>` : ''}
        <span class="muted">${escapeHtml(fmtDateTime(c.createdAt))}</span>
      </div>
      <p class="card-preview">${escapeHtml(c.body)}</p>
      <p class="card-meta">글: ${escapeHtml(c.postTitle || '#' + c.postId)} · ${escapeHtml(c.authorNick)} (${escapeHtml(c.ipPrefix || '-')}) · IP 해시 <code>${escapeHtml(shortHash(c.ipHash))}</code> · 공감 ${c.upvotes} · 비추 ${c.downvotes}</p>
      <div class="card-actions">
        ${c.isHidden
          ? `<button type="button" class="btn btn-sm" data-act="comment-restore" data-id="${c.id}">복원</button>`
          : `<button type="button" class="btn btn-sm" data-act="comment-hide" data-id="${c.id}">가리기</button>`}
        ${c.ipHash ? `<button type="button" class="btn btn-sm btn-danger" data-act="block-ip" data-hash="${escapeHtml(c.ipHash)}" data-prefix="${escapeHtml(c.ipPrefix || '')}" data-reason="댓글 차단">IP 차단</button>` : ''}
        <button type="button" class="btn btn-sm btn-danger" data-act="comment-delete" data-id="${c.id}">삭제</button>
      </div>
    </article>`;
  }

  async function loadComments() {
    try {
      const data = await api(`/api/admin/comments?status=${state.commentsStatus}`);
      const el = $('#comments-list');
      if (!data.comments.length) { el.innerHTML = '<p class="empty">댓글이 없어요.</p>'; return; }
      el.innerHTML = data.comments.map(commentCard).join('');
    } catch (e) { if (e.status !== 401) showError(e.message); }
  }

  // ── 차단 IP ──
  async function loadBlocks() {
    try {
      const data = await api('/api/admin/blocks');
      const el = $('#blocks-list');
      if (!data.blocks.length) { el.innerHTML = '<p class="empty">차단된 IP 해시가 없어요.</p>'; return; }
      el.innerHTML = data.blocks.map((b) => `<article class="card">
        <div class="card-head">
          <span class="badge badge-hidden">차단</span>
          <code>${escapeHtml(b.ipHash)}</code>
          <span class="muted">${escapeHtml(b.ipPrefix || '-')} · ${escapeHtml(fmtDateTime(b.createdAt))}</span>
        </div>
        ${b.reason ? `<p class="card-detail">사유: ${escapeHtml(b.reason)}</p>` : ''}
        <div class="card-actions">
          <button type="button" class="btn btn-sm" data-act="block-remove" data-hash="${escapeHtml(b.ipHash)}">차단 해제</button>
        </div>
      </article>`).join('');
    } catch (e) { if (e.status !== 401) showError(e.message); }
  }

  async function onSubmitBlock(ev) {
    ev.preventDefault();
    const ipHash = $('#block-hash').value.trim();
    const ipPrefix = $('#block-prefix').value.trim();
    const reason = $('#block-reason').value.trim();
    if (!/^[a-fA-F0-9]{6,64}$/.test(ipHash)) { toast('IP 해시는 a-f0-9 6~64자로 입력해 주세요.'); return; }
    try {
      await api('/api/admin/blocks', { method: 'POST', body: JSON.stringify({ ipHash, ipPrefix, reason }) });
      $('#block-form').reset();
      toast('IP 해시를 차단했어요.');
      await loadBlocks();
      await loadOverview();
    } catch (e) { showError(e.message); }
  }

  // ── 카드 액션 ──
  async function doAction(act, el) {
    const id = Number(el.dataset.id);
    try {
      if (act === 'post-hide') { await api(`/api/admin/posts/${id}/hide`, { method: 'POST', body: '{}' }); toast('글을 가렸어요.'); }
      else if (act === 'post-restore') { await api(`/api/admin/posts/${id}/restore`, { method: 'POST', body: '{}' }); toast('글을 복원했어요.'); }
      else if (act === 'post-pin') { await api(`/api/admin/posts/${id}/pin`, { method: 'POST', body: '{}' }); toast('공지로 고정했어요.'); }
      else if (act === 'post-unpin') { await api(`/api/admin/posts/${id}/unpin`, { method: 'POST', body: '{}' }); toast('공지 고정을 풀었어요.'); }
      else if (act === 'post-delete') {
        if (!window.confirm(`글 #${id} 「${el.dataset.title || ''}」을(를) 영구 삭제할까요? 댓글·공감·신고도 함께 삭제됩니다.`)) return;
        await api(`/api/admin/posts/${id}`, { method: 'DELETE' });
        toast('글을 삭제했어요.');
      } else if (act === 'comment-hide') { await api(`/api/admin/comments/${id}/hide`, { method: 'POST', body: '{}' }); toast('댓글을 가렸어요.'); }
      else if (act === 'comment-restore') { await api(`/api/admin/comments/${id}/restore`, { method: 'POST', body: '{}' }); toast('댓글을 복원했어요.'); }
      else if (act === 'comment-delete') {
        if (!window.confirm(`댓글 #${id}을(를) 영구 삭제할까요?`)) return;
        await api(`/api/admin/comments/${id}`, { method: 'DELETE' });
        toast('댓글을 삭제했어요.');
      } else if (act === 'report-resolve') { await api(`/api/admin/reports/${id}/resolve`, { method: 'POST', body: '{}' }); toast('신고를 처리 완료했어요.'); }
      else if (act === 'report-dismiss') { await api(`/api/admin/reports/${id}/dismiss`, { method: 'POST', body: '{}' }); toast('신고를 기각했어요.'); }
      else if (act === 'block-ip') {
        await api('/api/admin/blocks', { method: 'POST', body: JSON.stringify({ ipHash: el.dataset.hash, ipPrefix: el.dataset.prefix || '', reason: el.dataset.reason || '' }) });
        toast('IP 해시를 차단했어요.');
      } else if (act === 'block-remove') {
        await api(`/api/admin/blocks/${el.dataset.hash}`, { method: 'DELETE' });
        toast('차단을 해제했어요.');
      } else if (act === 'link-post') {
        if (el.dataset.targetType === 'comment') {
          el.preventDefault();
          toast('댓글은 글 상세 페이지에서 확인해 주세요. (댓글 #' + el.dataset.id + ')');
          return;
        }
        return;
      }
      await loadOverview();
      await Promise.all([loadReports(), loadPosts(), loadComments(), loadBlocks()]);
    } catch (e) {
      if (e.status !== 401) showError(e.message);
    }
  }

  async function reloadAll() {
    await loadOverview();
    await Promise.all([loadReports(), loadPosts(), loadComments(), loadBlocks()]);
  }

  function bindEvents() {
    $('#login-form').addEventListener('submit', onLogin);
    $('#btn-logout').addEventListener('click', onLogout);
    $('#admin-tabs').addEventListener('click', (ev) => {
      const btn = ev.target.closest('.admin-tab');
      if (btn) switchPanel(btn.dataset.panel);
    });
    $('#btn-reload-reports').addEventListener('click', loadReports);
    $('#btn-reload-posts').addEventListener('click', loadPosts);
    $('#btn-reload-comments').addEventListener('click', loadComments);
    $('#btn-reload-blocks').addEventListener('click', loadBlocks);
    $('#btn-reload-stats').addEventListener('click', loadOverview);

    $$('input[name="report-status"]').forEach((el) => el.addEventListener('change', () => {
      state.reportStatus = el.value;
      loadReports();
    }));
    $('#posts-status').addEventListener('change', (ev) => { state.postsStatus = ev.target.value; loadPosts(); });
    $('#posts-q').addEventListener('keydown', (ev) => {
      if (ev.key === 'Enter') { state.postsQ = ev.target.value.trim(); loadPosts(); }
    });
    $('#comments-status').addEventListener('change', (ev) => { state.commentsStatus = ev.target.value; loadComments(); });
    $('#block-form').addEventListener('submit', onSubmitBlock);

    document.addEventListener('click', (ev) => {
      const btn = ev.target.closest('[data-act]');
      if (!btn) return;
      if (btn.dataset.act === 'link-post') return;
      doAction(btn.dataset.act, btn);
    });
  }

  async function init() {
    bindEvents();
    try {
      await api('/api/admin/me');
      showDash();
      await reloadAll();
    } catch (e) {
      showLogin();
    }
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
  else init();
})();

/* Yajurveda reader. All text comes from data/yajurveda/ (made by tools/ from the book);
   this code only arranges it. */
'use strict';
const D = 'data/yajurveda/';
const $ = (id) => document.getElementById(id);
const esc = (s) => String(s).replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const DEV = '०१२३४५६७८९';
const num = (n) => String(n).replace(/\d/g, (d) => DEV[d]);
const pad = (n) => String(n).padStart(2, '0');
const cache = {};
const get = (p) => cache[p] || (cache[p] = fetch(p, { cache: 'no-cache' }).then((r) => { if (!r.ok) throw new Error(p); return r.json(); }));
const S = { view: 'chapters', ch: 0, m: 0, accents: localStorage.getItem('yv-accents') !== 'off', heads: localStorage.getItem('yv-heads') === 'on', iast: localStorage.getItem('yv-iast') !== 'off', kn: localStorage.getItem('yv-kn') === 'on', knm: localStorage.getItem('yv-knm') !== 'off' };
let INDEX = null;

const ACC = /[॒॑\u1cd5]/g;
/* Kannada script: the same letters, one to one (ꣳ, which Kannada lacks, as ಗ್ಂ). Marks and dandas stay. */
const KEEP = new Set([0x951, 0x952, 0x964, 0x965]);
const toKn = (t) => t.replace(/\ua8f3/g, 'ಗ್ಂ').replace(/[\u0901-\u096f]/g, (c) => (KEEP.has(c.charCodeAt(0)) ? c : String.fromCharCode(c.charCodeAt(0) + 0x380)));
const toDev = (t) => t.replace(/ಗ್ಂ/g, '\ua8f3').replace(/[\u0c81-\u0cef]/g, (c) => String.fromCharCode(c.charCodeAt(0) - 0x380));
const scr = (t) => (S.kn ? toKn(t) : t);
const show = (t) => scr(S.accents ? t : t.replace(ACC, ''));
const IACC = /[\u0331\u030d]/g;
const showI = (t) => (S.accents ? t : t.replace(IACC, ''));
const latin = (t) => t.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase().replace(/[^a-z]/g, '');
const plain = (t) => t.replace(ACC, '').replace(/ꣳ/g, 'ं').replace(/[ऽ॥।\s]/g, '');
const chapterName = (n) => scr(`अध्यायः ${num(n)}`);
const chFiles = (n) => Promise.all([get(`${D}sa/${pad(n)}.json`), get(`${D}mantras/${pad(n)}.json`), get(`${D}iast/${pad(n)}.json`), get(`${D}kn/${pad(n)}.json`).catch(() => ({}))]);
const KNLABEL = '<div class="kn-label">ಕನ್ನಡ ಅರ್ಥ: ಸಂಸ್ಕೃತದಿಂದ ನೇರವಾಗಿ ಯಂತ್ರ (AI) ಮಾಡಿದ ಅನುವಾದ. ಪುಸ್ತಕದ್ದಲ್ಲ; ತಪ್ಪುಗಳಿರಬಹುದು.</div>';
const knDiv = (t) => (S.knm && t ? `<div class="sl-kn">${esc(t)}</div>` : '');
const keysOf = (sa) => Object.keys(sa).sort((a, b) => Number(a.split('.')[1]) - Number(b.split('.')[1]));
window.go = (h) => { if (location.hash === h) route(); else location.hash = h; };

function grid(sel) {
  return '<div class="ch-grid">' + `<button class="ch-btn ch-btn-all${sel ? '' : ' active'}" onclick="go('#/')">All</button>` +
    INDEX.map((c) => `<button class="ch-btn${c.chapter === sel ? ' active' : ''}" onclick="go('#/${c.chapter}')">${c.chapter}</button>`).join('') + '</div>';
}
function toolsBar() {
  return `<div class="tools"><button class="${S.accents ? 'on' : ''}" onclick="toggle('accents')">Accent marks</button>` +
    `<button class="${S.iast ? 'on' : ''}" onclick="toggle('iast')">Transliteration</button>` +
    `<button class="${S.kn ? 'on' : ''}" onclick="toggle('kn')">ಕನ್ನಡ script</button>` +
    `<button class="${S.knm ? 'on' : ''}" onclick="toggle('knm')">ಕನ್ನಡ ಅರ್ಥ</button>` +
    `<button class="${S.heads ? 'on' : ''}" onclick="toggle('heads')">Devatā and ṛṣi</button></div>`;
}
window.toggle = (k) => { S[k] = !S[k]; localStorage.setItem('yv-' + k, S[k] ? 'on' : 'off'); route(); };

function card(k, t, md, ia, extra = '', kt = '') {
  const [c, m] = k.split('.');
  const pages = md.pages.map((p) => `PDF p. ${p}`).join(', ');
  const note = md.printed ? `<div class="sl-note">The book prints this mantra's number as ${esc(scr('॥' + md.printed + '॥'))}.</div>` : '';
  const head = S.heads && md.head ? `<div class="sl-head">${esc(md.head)}</div>` : '';
  return `<div class="sl-card${extra}" id="m-${m}"><div class="sl-ref"><a class="ref-link" onclick="go('#/m/${k}')">${c}.${m}</a></div>${head}` +
    `<div class="sl-verse">${esc(show(t))}</div>${S.iast && ia ? `<div class="sl-iast">${esc(showI(ia))}</div>` : ''}${knDiv(kt)}${note}<div class="sl-page">${pages}</div></div>`;
}

async function renderChapters() {
  const root = $('view-chapters');
  if (!S.ch) {
    const total = INDEX.reduce((a, c) => a + c.mantras, 0);
    root.innerHTML = grid(0) + `<div class="ch-list-wrap"><div class="ch-hd">40 chapters · ${total} mantras</div>` +
      INDEX.map((c) => `<div class="ch-row" onclick="go('#/${c.chapter}')"><span><span class="sa">${chapterName(c.chapter)}</span></span><span class="n">${c.mantras} mantras · PDF pp. ${c.pages[0]}–${c.pages[1]}</span></div>`).join('') +
      `</div><div class="about">The Sanskrit is that of Dr. Tulsi Ram's edition of the Yajurveda (Paropakarini Sabha, Ajmer), read letter for letter from the book with its accent marks: the underline is the anudātta and the stroke above is the svarita. Nothing is added to the Sanskrit. The transliteration under each mantra is not the book's: it is generated from this Sanskrit letter by letter (IAST, with the same accent marks: a line below for the anudātta, a stroke above for the svarita). The book's own transliteration and English translation are not shown, because the publisher does not allow their distribution. The ಕನ್ನಡ script button shows the same Sanskrit in Kannada letters, also generated letter by letter; it is not a translation. The ಕನ್ನಡ ಅರ್ಥ button shows a Kannada meaning under each mantra: a machine translation made by Claude, an AI, directly from this Sanskrit, at the owner's request. It is not the book's and follows no commentary; it may contain errors.</div>`;
    return;
  }
  const c = INDEX.find((x) => x.chapter === S.ch);
  if (!c) { root.innerHTML = grid(S.ch) + '<div class="empty">—</div>'; return; }
  root.innerHTML = grid(S.ch) + '<div class="empty">Loading…</div>';
  const [sa, md, ia, kt] = await chFiles(S.ch);
  if (S.view !== 'chapters' || S.ch !== c.chapter) return;
  const cards = keysOf(sa).map((k) => card(k, sa[k], md[k], ia[k], Number(k.split('.')[1]) === S.m ? ' target' : '', kt[k])).join('');
  root.innerHTML = grid(S.ch) + `<div class="ch-list-wrap"><div class="ch-hd sa">${chapterName(S.ch)}</div><div class="ch-sub">${c.mantras} mantras · PDF pp. ${c.pages[0]}–${c.pages[1]}</div>${toolsBar()}${S.knm && Object.keys(kt).length ? KNLABEL : ''}${cards}` +
    (c.end ? `<div class="colophon sa">${esc(scr(c.end))}</div>` : '') + pager(S.ch) + '</div>';
  const t = S.m && $('m-' + S.m);
  if (t) t.scrollIntoView({ block: 'center' }); else window.scrollTo(0, 0);
}
function pager(n) {
  const prev = n > 1 ? `onclick="go('#/${n - 1}')"` : 'disabled', next = n < INDEX.length ? `onclick="go('#/${n + 1}')"` : 'disabled';
  return `<div class="pager"><button ${prev}>← Chapter ${n - 1 || ''}</button><button ${next}>Chapter ${n < INDEX.length ? n + 1 : ''} →</button></div>`;
}

async function renderFocus() {
  const root = $('view-focus');
  if (!S.ch) { S.ch = 1; S.m = 1; }
  const [sa, md, ia, kt] = await chFiles(S.ch);
  const keys = keysOf(sa);
  let i = keys.indexOf(`${S.ch}.${S.m}`); if (i < 0) i = 0;
  const k = keys[i];
  const prev = i > 0 ? keys[i - 1] : (S.ch > 1 ? `${S.ch - 1}.${INDEX[S.ch - 2].mantras}` : null);
  const next = i < keys.length - 1 ? keys[i + 1] : (S.ch < INDEX.length ? `${S.ch + 1}.1` : null);
  root.innerHTML = `<div class="ch-list-wrap">${toolsBar()}<div class="focus-card sl-card"><div class="ref">${k}</div>` +
    (S.heads && md[k].head ? `<div class="sl-head">${esc(md[k].head)}</div>` : '') +
    `<div class="sl-verse">${esc(show(sa[k]))}</div>${S.iast ? `<div class="sl-iast">${esc(showI(ia[k]))}</div>` : ''}${knDiv(kt[k])}${S.knm && kt[k] ? KNLABEL : ''}<div class="sl-page">${md[k].pages.map((p) => `PDF p. ${p}`).join(', ')} · <a class="ref-link" onclick="go('#/${S.ch}/${k.split('.')[1]}')">in chapter ${S.ch}</a></div></div>` +
    `<div class="pager"><button ${prev ? `onclick="go('#/m/${prev}')"` : 'disabled'}>← ${prev || ''}</button><button ${next ? `onclick="go('#/m/${next}')"` : 'disabled'}>${next || ''} →</button></div></div>`;
  window.scrollTo(0, 0);
}

let ALL = null;
async function loadAll() {
  if (ALL) return ALL;
  const parts = await Promise.all(INDEX.map((c) => chFiles(c.chapter)));
  ALL = [];
  parts.forEach(([sa, md, ia, kt]) => keysOf(sa).forEach((k) => ALL.push({ k, t: sa[k], p: plain(sa[k]), l: latin(ia[k]), ia: ia[k], md: md[k], kt: kt[k] || '' })));
  return ALL;
}
async function renderSearch(q) {
  const root = $('view-search');
  const lat = /[a-z]/i.test(q);
  const needle = lat ? latin(q) : plain(toDev(q));
  if (!needle) { root.innerHTML = '<div class="empty">Type a word in Devanāgarī, Kannada or Roman letters.</div>'; return; }
  root.innerHTML = '<div class="empty">Searching…</div>';
  const all = await loadAll();
  if ($('q').value.trim() !== q) return;
  const knq = /[\u0c80-\u0cff]/.test(q) ? q.replace(/\s+/g, ' ') : '';
  const hits = all.filter((x) => (lat ? x.l : x.p).includes(needle) || (knq && x.kt.includes(knq)));
  root.innerHTML = `<div class="ch-list-wrap"><div class="ch-hd">${hits.length} mantra${hits.length === 1 ? '' : 's'}</div>` +
    hits.slice(0, 200).map((x) => card(x.k, x.t, x.md, x.ia, '', x.kt)).join('') + (hits.length > 200 ? '<div class="empty">Showing the first 200.</div>' : '') + '</div>';
}

function setView(v) {
  S.view = v;
  for (const x of ['chapters', 'focus', 'search']) $('view-' + x).hidden = x !== v;
  document.querySelectorAll('#view-tabs button').forEach((b) => b.classList.toggle('on', b.dataset.view === v));
}
async function route() {
  document.body.classList.toggle('kn', S.kn);
  if (!INDEX) INDEX = (await get(D + 'index.json')).chapters;
  const h = location.hash.replace(/^#\/?/, '');
  let m;
  if ((m = h.match(/^m\/(\d+)\.(\d+)$/))) { S.ch = +m[1]; S.m = +m[2]; setView('focus'); return renderFocus(); }
  if (h === 'focus') { setView('focus'); return renderFocus(); }
  if ((m = h.match(/^search\/(.*)$/))) { const q = decodeURIComponent(m[1]); $('q').value = q; setView('search'); return renderSearch(q); }
  m = h.match(/^(\d+)(?:\/(\d+))?$/);
  S.ch = m ? +m[1] : 0; S.m = m && m[2] ? +m[2] : 0;
  setView('chapters'); return renderChapters();
}
document.querySelectorAll('#view-tabs button').forEach((b) => b.addEventListener('click', () => go(b.dataset.view === 'focus' ? (S.ch ? `#/m/${S.ch}.${S.m || 1}` : '#/focus') : (S.ch ? `#/${S.ch}` : '#/'))));
let timer = null;
$('q').addEventListener('input', () => { clearTimeout(timer); timer = setTimeout(() => { const q = $('q').value.trim(); go(q ? '#/search/' + encodeURIComponent(q) : '#/'); }, 300); });
window.addEventListener('hashchange', route);
route().then(() => { $('stats').textContent = `${INDEX.length} chapters · ${INDEX.reduce((a, c) => a + c.mantras, 0)} mantras`; })
  .catch((e) => { $('view-chapters').innerHTML = `<div class="empty">Could not load the text (${esc(e.message)}).</div>`; });

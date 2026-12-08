// Mounts the Agentation feedback toolbar. Built into assets/vendor/agentation.js by `npm run build:agentation`.
//
// Copy: the notes go to the clipboard; if the browser blocks that (as it can inside a preview frame),
//       a small panel shows them so they can be copied by hand.
// Send: shown only inside the Claude artifact viewer, where the page may comment on itself. It posts the
//       notes as a comment and sends it to Claude, who answers in that comment thread. Long notes are split
//       into replies in the same thread. If sending is not possible, the notes are shown for copying instead.
import React, { useEffect, useState } from 'react';
import { createRoot } from 'react-dom/client';
import { Agentation } from 'agentation';

const PAGE = /products\.html$/i.test(location.pathname) ? 'Products page' : 'Homepage';
const LIMIT = 3600; // bytes of text per comment (the comment store takes 4 KiB of UTF-8; room is left for a part label)
const enc = new TextEncoder();
const size = (s) => enc.encode(s).length;
const wait = (ms) => new Promise((r) => setTimeout(r, ms));
// the comment store refuses control characters other than newlines and tabs
const clean = (s) => String(s || '').replace(/\r\n?/g, '\n').replace(/[\u0000-\u0008\u000B-\u001F\u007F]/g, '').trim();

/* ---------- the artifact viewer's comments, when this page runs inside it ---------- */
let comments; // undefined while the viewer is asked, then the namespace or null
const commentsReady = window.claude && typeof window.claude.use === 'function'
  ? window.claude.use('comments').then((c) => (comments = c || null), () => (comments = null))
  : Promise.resolve((comments = null));

async function sendState() {
  if (comments === undefined) await Promise.race([commentsReady, wait(2500)]);
  if (!comments) return 'off';
  try { return await comments.canSendToClaude(); } catch { return 'off'; }
}

/* ---------- small UI: a toast and a copy panel, in the site's own colours ---------- */
const css = `
#agt-toast{position:fixed;left:50%;bottom:28px;transform:translate(-50%,16px);opacity:0;z-index:2147483600;
  background:#1d1d1d;color:#fff;font:600 14px/1.4 Manrope,system-ui,sans-serif;padding:12px 18px;border-radius:999px;
  box-shadow:0 10px 30px rgba(0,0,0,.25);transition:opacity .3s ease,transform .3s ease;pointer-events:none;max-width:calc(100vw - 32px);text-align:center}
#agt-toast.on{opacity:1;transform:translate(-50%,0)}
#agt-panel{position:fixed;inset:0;z-index:2147483601;display:grid;place-items:center;background:rgba(17,17,17,.45);padding:16px}
#agt-panel .box{width:min(640px,100%);background:#fff;color:#1d1d1d;border-radius:20px;padding:24px;box-shadow:0 24px 60px rgba(0,0,0,.3);
  font:400 15px/1.5 Manrope,system-ui,sans-serif}
#agt-panel h2{margin:0 0 6px;font:700 20px/1.25 Manrope,system-ui,sans-serif;letter-spacing:-.01em}
#agt-panel p{margin:0 0 14px;color:#555}
#agt-panel textarea{width:100%;height:min(48vh,360px);resize:vertical;border:1px solid #ddd;border-radius:12px;padding:12px;
  font:13px/1.5 ui-monospace,SFMono-Regular,Menlo,monospace;color:#1d1d1d;background:#fafafa;box-sizing:border-box}
#agt-panel .row{display:flex;gap:10px;justify-content:flex-end;margin-top:14px;flex-wrap:wrap}
#agt-panel button{font:700 14px/1 Manrope,system-ui,sans-serif;border-radius:999px;padding:12px 20px;cursor:pointer;border:1px solid #1d1d1d;background:#fff;color:#1d1d1d}
#agt-panel button.pri{background:#ED1651;border-color:#ED1651;color:#fff}
#agt-panel button:focus-visible{outline:3px solid #ED1651;outline-offset:2px}`;
const style = document.createElement('style');
style.textContent = css;
document.head.appendChild(style);

let toastTimer = 0;
function toast(msg) {
  let t = document.getElementById('agt-toast');
  if (!t) { t = document.createElement('div'); t.id = 'agt-toast'; t.setAttribute('role', 'status'); document.body.appendChild(t); }
  t.textContent = msg;
  requestAnimationFrame(() => t.classList.add('on'));
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => t.classList.remove('on'), 4200);
}

function execCopy(text) {
  const ta = document.createElement('textarea');
  ta.value = text; ta.setAttribute('readonly', '');
  ta.style.cssText = 'position:fixed;top:0;left:0;width:1px;height:1px;opacity:0';
  document.body.appendChild(ta); ta.select();
  let ok = false;
  try { ok = document.execCommand('copy'); } catch { ok = false; }
  ta.remove();
  return ok;
}
async function copyText(text) {
  try { if (navigator.clipboard && window.isSecureContext) { await navigator.clipboard.writeText(text); return true; } } catch {}
  return execCopy(text);
}

function panel(text, title, note) {
  document.getElementById('agt-panel')?.remove();
  const wrap = document.createElement('div');
  wrap.id = 'agt-panel';
  wrap.setAttribute('data-lenis-prevent', '');
  wrap.innerHTML = '<div class="box" role="dialog" aria-modal="true" aria-labelledby="agt-h"><h2 id="agt-h"></h2><p></p>'
    + '<textarea readonly aria-label="Your notes"></textarea><div class="row"><button type="button" class="x">Close</button>'
    + '<button type="button" class="pri c">Copy notes</button></div></div>';
  wrap.querySelector('h2').textContent = title;
  wrap.querySelector('p').textContent = note;
  const ta = wrap.querySelector('textarea');
  ta.value = text;
  const close = () => { wrap.remove(); document.removeEventListener('keydown', onKey, true); };
  const onKey = (e) => { if (e.key === 'Escape') { e.stopPropagation(); close(); } };
  document.addEventListener('keydown', onKey, true);
  wrap.addEventListener('click', (e) => { if (e.target === wrap) close(); });
  wrap.querySelector('.x').addEventListener('click', close);
  wrap.querySelector('.c').addEventListener('click', async () => {
    ta.focus(); ta.select();
    const ok = await copyText(text);
    wrap.querySelector('.c').textContent = ok ? 'Copied' : 'Press Ctrl+C / Cmd+C';
  });
  document.body.appendChild(wrap);
  ta.focus(); ta.select();
}

/* ---------- Copy ---------- */
async function onCopy(output) {
  const text = clean(output);
  if (!text) return;
  if (await copyText(text)) { toast('Notes copied. Paste them into the chat with Claude.'); return; }
  panel(text, 'Copy your notes', 'This browser blocked automatic copying here. Copy the notes below, then paste them into the chat with Claude.');
}

/* ---------- Send ---------- */
function pieces(text, max) {
  const out = [];
  let cur = '';
  const add = (s) => {
    if (cur && size(cur + '\n' + s) > max) { out.push(cur); cur = s; } else cur = cur ? cur + '\n' + s : s;
  };
  for (let line of text.split('\n')) {
    while (size(line) > max) { // one very long line: cut it by characters
      const chars = Array.from(line);
      let k = 0, b = 0;
      while (k < chars.length && b + size(chars[k]) <= max) b += size(chars[k++]);
      add(chars.slice(0, k).join(''));
      line = chars.slice(k).join('');
    }
    add(line);
  }
  if (cur) out.push(cur);
  return out;
}

// the element the comment pin goes on: the first noted element that can still be found, else the header
function pinTarget(list) {
  for (const a of list || []) {
    for (const sel of [a.fullPath, a.elementPath]) {
      if (!sel) continue;
      try { const el = document.querySelector(sel); if (el && el.isConnected) return el; } catch {}
    }
  }
  return document.querySelector('#hdr, header') || document.body;
}

const WHY = {
  writers_only: 'Only people who can edit this page can send notes to Claude from here.',
  no_session: 'No Claude session is open to receive notes right now.',
  off: 'Sending to Claude is not available in this view.',
};

async function onSubmit(output, list) {
  const text = clean(output);
  if (!text) return;
  const state = await sendState();
  if (state !== 'available') {
    panel(text, 'Copy your notes', (WHY[state] || WHY.off) + ' Copy the notes below and paste them into the chat with Claude.');
    throw new Error('Send to Claude unavailable: ' + state);
  }
  const parts = pieces(text, LIMIT);
  const n = parts.length;
  const label = (i) => (n > 1 ? `[Agentation notes, ${PAGE}, part ${i + 1} of ${n}]\n` : '');
  try {
    const anchor = await comments.anchorFor(pinTarget(list));
    // the first part goes to Claude straight away, while the click still counts; the rest follow as replies
    const first = label(0) + parts[0] + (n > 1 ? `\n\n(The other ${n - 1} part${n > 2 ? 's follow' : ' follows'} as replies in this thread.)` : '');
    const { threadId } = await comments.sendToClaude({ anchor, text: first });
    for (let i = 1; i < n; i++) await comments.reply(threadId, label(i) + parts[i]);
    toast('Sent to Claude. The reply will appear in the comment thread.');
  } catch (e) {
    const code = e && e.code;
    const note = code === 'consent_required' ? 'Commenting as you was not allowed, so nothing was sent.'
      : code === 'claude_unavailable' ? 'Claude could not take the notes right now, so nothing was sent.'
      : code === 'rate_limited' ? 'Too many comments in a short time. Wait a moment and try again, or copy the notes.'
      : 'The notes could not be sent to Claude.';
    panel(text, 'Copy your notes', note + ' Copy the notes below and paste them into the chat with Claude.');
    throw e;
  }
}

/* ---------- mount ---------- */
function Toolbar() {
  // Send appears once the viewer offers comments; if Claude cannot take the notes at that moment,
  // pressing it says why and shows the notes for copying (see onSubmit)
  const [canSend, setCanSend] = useState(false);
  useEffect(() => {
    let live = true;
    commentsReady.then(() => live && setCanSend(!!comments));
    return () => { live = false; };
  }, []);
  return React.createElement(Agentation, {
    appName: 'UBIK website, ' + PAGE,
    copyToClipboard: false,
    onCopy,
    onSubmit: canSend ? onSubmit : undefined,
  });
}

function mount() {
  if (document.getElementById('agentation-root')) return;
  const host = document.createElement('div');
  host.id = 'agentation-root';
  host.setAttribute('data-lenis-prevent', ''); // let the toolbar's own panels scroll under Lenis smooth scrolling
  document.body.appendChild(host);
  createRoot(host).render(React.createElement(Toolbar));
  // Agentation draws into its own portal at the end of <body>; mark it too, so Lenis leaves its panels' scrolling alone
  const tag = () => document.querySelectorAll('[data-agentation-portal]:not([data-lenis-prevent])')
    .forEach((el) => el.setAttribute('data-lenis-prevent', ''));
  tag();
  new MutationObserver(tag).observe(document.body, { childList: true });
}
if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', mount); else mount();

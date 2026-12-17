#!/usr/bin/env python3
"""Draw the map of a folder as a web page, and write its plain-text twin.

    python .claude/skills/map-workspace/scripts/render_map.py .claude/skills/map-workspace/maps/file-map.json

Run from AI-base. Reads the map's data, which /map-workspace writes after the person has
accepted the proposal, and writes two files into references/: file-map.html, the
picture, a quiet tree of folders drawn with lines between them, each level named
across the top, a card on any folder saying what it holds and what belongs there,
folders folded and unfolded with a click, a search line that dims what does not
match; and file-map.md, the same map as plain text, whose last section, "Our
notes", is the person's own.

What the script carries over and adds:
- "Our notes" from the old file-map.md, word for word. A note line that begins with
  a folder's path, as the map writes it (for example `rooms/remember/` ...), is also
  shown on that folder's card under "From us".
- The previous map, if /map-workspace kept it as file-map-previous.json beside the data
  file: every folder not in it is marked new, every folder in it that is gone is
  listed on its parent's card and under "Changed since the last map".
- The out-of-place list: each item is attached to the folder it is in, so the card
  says what, why and where it would go.

Nothing else is read; no file is moved. The page uses no fonts or scripts from
the internet.

The data file:
{
  "folder": "AI-base",                 the folder mapped, as the person calls it
  "written": "2026-11-05",             the date of the scan
  "levels": [                          what each depth of the tree means, top first
    {"name": "the workspace", "meaning": "one folder for everything ..."}, ...
  ],
  "tree": [                            one object per folder, nested
    {"name": "rooms", "path": "rooms/", "kind": "rooms",
     "label": "one folder per kind of work", "files": 159, "newest": "2026-11-04",
     "types": "text, notes, PDFs, spreadsheets",
     "belongs": "a room per kind of work", "not_here": "settled documents: a binder",
     "proposed": false, "flag": "", "children": [ ... ]}
  ],
  "where": [{"what": "Skills", "path": ".claude/skills/"}, ...],
  "not_found": ["privacy impact assessments", ...],
  "out_of_place": [{"path": "...", "why": "...", "goes": "..."}, ...]
}
"kind" is one of: rules, shared, skills, rooms, room, binder, stage, project, other.
"""
import html as html_mod
import json
import os
import re
import sys

KINDS = {
    "rules":   ("#6b56b3", "the house rules"),
    "shared":  ("#2f7f9a", "shared knowledge"),
    "skills":  ("#c0653d", "the skills"),
    "rooms":   ("#3b8a5c", "the rooms"),
    "room":    ("#3b8a5c", "a room: one kind of work"),
    "binder":  ("#4e9a78", "a binder: one body of knowledge"),
    "stage":   ("#7f9a3a", "a stage inside a room"),
    "project": ("#9a7b4a", "a project folder, work in flight"),
    "other":   ("#7d7f85", "not in the house map"),
}

PAGE = r"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Map of @@FOLDER@@</title>
<style>
  :root { --paper:#faf9f6; --ink:#2b2b2e; --text:#444449; --muted:#8a8a8f; --line:#d9d6ce; --card:#ffffff;
          --ok:#4f8a6a; --no:#b86a5a; --flag:#c9962a; --new:#5b7fb8; --shadow:rgba(40,40,50,.12); --edge:#c9c5ba; }
  @media (prefers-color-scheme: dark) {
    :root { --paper:#1d1c1a; --ink:#ecebe6; --text:#cfcec8; --muted:#8f8e88; --line:#3a3936; --card:#262523;
            --shadow:rgba(0,0,0,.5); --edge:#4a4946; }
  }
  @media (prefers-reduced-motion: reduce) { * { transition:none !important; animation:none !important; } }
  * { box-sizing:border-box; }
  html, body { margin:0; background:var(--paper); color:var(--ink);
    font:15px/1.55 -apple-system, "Segoe UI", Roboto, Helvetica, Arial, sans-serif; }
  .top { padding:40px 56px 6px; display:flex; align-items:baseline; gap:18px; flex-wrap:wrap; }
  .top h1 { margin:0; font-size:22px; font-weight:600; letter-spacing:.2px; }
  .top .sub { color:var(--muted); font-size:14px; flex:1; }
  .top input { font:inherit; font-size:14px; color:var(--ink); background:transparent; border:0; border-bottom:1px solid transparent;
               padding:4px 2px; width:230px; outline:none; transition:border-color .2s; }
  .top input::placeholder { color:var(--muted); }
  .top input:focus, .top input:not(:placeholder-shown) { border-bottom-color:var(--line); }
  .stage { position:relative; margin:8px 24px 16px; overflow:auto; }
  .canvas { position:relative; }
  svg.links { position:absolute; left:0; top:0; pointer-events:none; }
  svg.links path { fill:none; stroke:var(--line); stroke-width:1.6; transition:opacity .25s; }
  svg.links path.dim { opacity:.3; }
  .col { position:absolute; top:0; font-size:12px; letter-spacing:.9px; text-transform:uppercase;
         color:var(--muted); white-space:nowrap; cursor:default; transition:left .3s ease; }
  .node { position:absolute; display:flex; align-items:center; gap:10px; height:42px; padding:0 14px;
          background:var(--card); border:1px solid var(--line); border-radius:999px; cursor:default; color:var(--ink);
          box-shadow:0 1px 2px rgba(0,0,0,.04); white-space:nowrap; outline:none; opacity:1;
          transition:left .3s ease, top .3s ease, transform .18s ease, box-shadow .18s ease, border-color .18s ease, opacity .18s ease; }
  .node.enter { opacity:0; }
  .node.leave { opacity:0; pointer-events:none; }
  .node.dim { opacity:.28; }
  .node:hover, .node:focus, .node.on { transform:translateY(-1px); box-shadow:0 6px 18px var(--shadow); border-color:var(--edge); }
  .node .dot { width:10px; height:10px; border-radius:50%; background:var(--c); flex:none; }
  .node .nm { font-size:15px; font-weight:600; max-width:34ch; overflow:hidden; text-overflow:ellipsis; }
  .node .sub { font-size:12px; color:var(--muted); }
  .node .plus { font-size:12px; color:var(--muted); }
  .node .flagdot { width:7px; height:7px; border-radius:50%; background:var(--flag); flex:none; }
  .node .newdot { width:7px; height:7px; border-radius:50%; border:1.5px solid var(--new); flex:none; }
  .node .chev { width:10px; height:10px; flex:none; opacity:0; transition:opacity .15s, transform .2s; color:var(--muted); }
  .node .chev.open { transform:rotate(90deg); }
  .node.hasKids:hover .chev, .node.hasKids:focus .chev, .node.hasKids.on .chev { opacity:1; }
  .node.hasKids { cursor:pointer; }
  .tip { position:absolute; z-index:5; width:330px; background:var(--card); border:1px solid var(--line); border-radius:16px;
         padding:16px 18px 14px; box-shadow:0 14px 40px var(--shadow); opacity:0; pointer-events:none; color:var(--ink);
         transform:translateY(4px); transition:opacity .16s ease, transform .16s ease; white-space:normal; }
  .tip.show { opacity:1; transform:translateY(0); }
  .tip .k { font-size:11px; letter-spacing:.9px; text-transform:uppercase; color:var(--c); font-weight:600; }
  .tip h3 { margin:3px 0 6px; font-size:16px; font-weight:600; overflow-wrap:anywhere; }
  .tip .path { font-family:ui-monospace, Menlo, Consolas, monospace; font-size:12px; color:var(--muted); margin-bottom:8px; overflow-wrap:anywhere; }
  .tip p { margin:0 0 8px; font-size:14px; color:var(--text); }
  .tip .meta { font-size:12.5px; color:var(--muted); margin-bottom:8px; }
  .tip .r { font-size:13.5px; margin:3px 0; padding-left:18px; text-indent:-18px; color:var(--text); }
  .tip .r::before { display:inline-block; width:18px; text-indent:0; font-weight:700; }
  .tip .r.ok::before { content:"\2713"; color:var(--ok); }
  .tip .r.no::before { content:"\2192"; color:var(--no); }
  .tip .r.fl::before { content:"\25CF"; color:var(--flag); }
  .tip .r.nw::before { content:"\25CB"; color:var(--new); }
  .tip .r.gn::before { content:"\2013"; color:var(--muted); }
  .tip .r.us::before { content:"\201C"; color:var(--muted); }
  .tip .prop { color:var(--muted); font-style:italic; }
  .tip .h { font-size:11px; letter-spacing:.9px; text-transform:uppercase; color:var(--muted); margin:10px 0 2px; }
  .foot { padding:4px 56px 36px; display:flex; flex-wrap:wrap; gap:8px 22px; align-items:center; }
  .foot .lg { display:inline-flex; align-items:center; gap:7px; font-size:12.5px; color:var(--muted); }
  .foot .lg i { width:9px; height:9px; border-radius:50%; display:inline-block; }
  .foot .lg i.hollow { background:transparent; border:1.5px solid var(--new); }
  .foot .hint { width:100%; font-size:12.5px; color:var(--muted); margin-top:6px; }
  .more { padding:0 56px 40px; }
  .more details { margin:6px 0; }
  .more summary { cursor:pointer; color:var(--muted); font-size:13.5px; list-style:none; }
  .more summary::before { content:"+ "; }
  .more details[open] summary::before { content:"\2013 "; }
  .more ul { margin:8px 0 0 18px; padding:0; font-size:14px; color:var(--text); }
  .more li { margin:4px 0; }
  .more code { font-family:ui-monospace, Menlo, Consolas, monospace; font-size:12.5px; color:var(--muted); }
  .more .notes { white-space:pre-wrap; margin:8px 0 0; font-size:14px; color:var(--text); }
  @media print {
    html, body { background:#fff; color:#000; }
    .top input, .foot .hint, .tip { display:none; }
    .node { box-shadow:none; border-color:#999; }
    svg.links path { stroke:#999; }
    .more details { break-inside:avoid; }
  }
</style>
</head>
<body>
<div class="top"><h1>@@FOLDER@@</h1><span class="sub">a map of what is where, drawn @@WRITTEN@@</span><input id="q" type="search" placeholder="find a folder or a kind of thing" aria-label="Find a folder"></div>
<div class="stage" id="stage"><div class="canvas" id="canvas"><svg class="links" id="links"></svg></div><div class="tip" id="tip" role="tooltip"></div></div>
<div class="foot">@@LEGEND@@<span class="lg"><i style="background:var(--flag)"></i>something may be out of place</span><span class="lg"><i class="hollow"></i>new since the last map</span><div class="hint">Rest the pointer on any folder, or tap it, to see what it holds and what belongs there. Click a folder with a chevron to fold or unfold it; a faint + says how many folders are inside. Press Escape to clear. Nothing here was moved.</div></div>
<div class="more">
  <details><summary>Where things are</summary><ul>@@WHERE@@</ul>@@NOT_FOUND@@</details>
  <details><summary>Looks out of place</summary>@@OUT_OF_PLACE@@</details>
  @@CHANGED@@
  <details><summary>Our notes</summary><div class="notes">@@NOTES@@</div></details>
</div>
<script>
const DATA = @@DATA@@;
const KINDS = @@KINDS@@;
const ROW = 58, NODE_H = 42, PAD_X = 36, PAD_Y = 44, GAP = 64;
const root = { name: DATA.folder, path: DATA.folder + "/", kind: "root", isRoot: true, children: DATA.tree,
               label: (DATA.levels[0] || {}).meaning || "" };
const all = []; (function walk(n, parent){ n.parent = parent; all.push(n); (n.children || []).forEach(k => walk(k, n)); })(root, null);
const totalFolders = all.length - 1, totalFiles = (DATA.tree || []).reduce((s, n) => s + (n.files || 0), 0);
(function fold(n, d){ if (all.length > 40 && d >= 2 && (n.children || []).length) n.folded = true; (n.children || []).forEach(k => fold(k, d + 1)); })(root, 0);
const stage = document.getElementById('stage'), canvas = document.getElementById('canvas'), links = document.getElementById('links'), tip = document.getElementById('tip'), q = document.getElementById('q');
const els = new Map(); let shown = null, pinned = false, query = '';
const CHEV = '<svg class="chev" viewBox="0 0 10 10" aria-hidden="true"><path d="M3 1.5 L7 5 L3 8.5" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></svg>';
function esc(s){ return String(s == null ? '' : s).replace(/[&<>"]/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c])); }
function foldersBelow(n){ return (n.children || []).reduce((s, k) => s + 1 + foldersBelow(k), 0); }
function ago(iso){ const d = new Date(iso + 'T12:00:00'); if (isNaN(d)) return ''; const days = Math.round((Date.now() - d) / 86400000);
  if (days <= 0) return 'today'; if (days === 1) return 'yesterday'; if (days < 14) return days + ' days ago';
  if (days < 60) return Math.round(days / 7) + ' weeks ago'; if (days < 540) return Math.round(days / 30) + ' months ago'; return Math.round(days / 365) + ' years ago'; }
function matches(n){ if (!query) return true; const t = (n.name + ' ' + n.path + ' ' + (n.label || '') + ' ' + (n.types || '')).toLowerCase(); return t.includes(query); }
function visible(n){ const out = [n]; if (!n.folded) (n.children || []).forEach(k => out.push(...visible(k))); return out; }
function depthOf(n){ let d = 0; while (n.parent) { d++; n = n.parent; } return d; }
function makeEl(n){
  const el = document.createElement('div'); el.className = 'node enter' + ((n.children || []).length ? ' hasKids' : ''); el.tabIndex = 0;
  el.setAttribute('role', 'button'); el.setAttribute('aria-label', n.name);
  el.style.setProperty('--c', n.isRoot ? 'var(--ink)' : (KINDS[n.kind] || KINDS.other)[0]);
  el.addEventListener('mouseenter', () => { if (!pinned) show(n); }); el.addEventListener('focus', () => show(n));
  el.addEventListener('mouseleave', () => { if (!pinned) hide(); }); el.addEventListener('blur', () => { if (!pinned) hide(); });
  el.addEventListener('click', e => { e.stopPropagation();
    if ((n.children || []).length && shown === n) { n.folded = !n.folded; pinned = false; draw(); show(n); return; }
    pinned = true; show(n); });
  canvas.appendChild(el); requestAnimationFrame(() => requestAnimationFrame(() => el.classList.remove('enter')));
  return el;
}
function fillEl(n, el){
  const sub = n.isRoot ? (totalFolders + ' folders') : (n.files === 0 ? 'empty' : (n.files != null ? n.files + ' files' : ''));
  const more = (n.folded && (n.children || []).length) ? '+ ' + foldersBelow(n) : '';
  el.innerHTML = '<span class="dot"></span><span class="nm"></span>' + (sub ? '<span class="sub"></span>' : '') + (more ? '<span class="plus"></span>' : '')
    + (n.flags && n.flags.length ? '<span class="flagdot"></span>' : '') + (n.status === 'new' ? '<span class="newdot"></span>' : '')
    + ((n.children || []).length ? CHEV : '');
  el.querySelector('.nm').textContent = n.name; el.title = n.name.length > 34 ? n.name : '';
  if (sub) el.querySelector('.sub').textContent = sub; if (more) el.querySelector('.plus').textContent = more;
  const c = el.querySelector('.chev'); if (c) c.classList.toggle('open', !n.folded);
}
function draw(){
  const vis = visible(root), set = new Set(vis);
  vis.forEach(n => { let el = els.get(n); if (!el) { el = makeEl(n); els.set(n, el); } fillEl(n, el); el.classList.toggle('dim', !matches(n)); });
  els.forEach((el, n) => { if (!set.has(n)) { els.delete(n); el.classList.add('leave'); setTimeout(() => el.remove(), 200); } });
  const widest = []; vis.forEach(n => { const d = depthOf(n); widest[d] = Math.max(widest[d] || 0, els.get(n).offsetWidth); });
  const colX = [PAD_X]; for (let d = 1; d < widest.length; d++) colX[d] = colX[d - 1] + widest[d - 1] + GAP;
  let cursor = PAD_Y + 26; const limit = Math.max(300, window.innerHeight * 0.7);
  (function layout(n){ const kids = n.folded ? [] : (n.children || []);
    if (!kids.length) { n.y = cursor; cursor += ROW; }
    else { kids.forEach(layout); const h = kids[kids.length - 1].y - kids[0].y; n.y = h > limit ? kids[0].y : (kids[0].y + kids[kids.length - 1].y) / 2; }
    n.x = colX[depthOf(n)]; })(root);
  const W = colX[widest.length - 1] + (widest[widest.length - 1] || 0) + 120, H = cursor + 20;
  canvas.style.width = W + 'px'; canvas.style.height = H + 'px'; links.setAttribute('width', W); links.setAttribute('height', H);
  canvas.querySelectorAll('.col').forEach(e => e.remove());
  (DATA.levels || []).forEach((l, i) => { if (i >= widest.length) return; const c = document.createElement('div'); c.className = 'col';
    c.style.left = colX[i] + 'px'; c.style.top = (PAD_Y - 30) + 'px'; c.textContent = l.name; c.title = l.meaning; canvas.appendChild(c); });
  vis.forEach(n => { const el = els.get(n); el.style.left = n.x + 'px'; el.style.top = (n.y - NODE_H / 2) + 'px'; });
  links.innerHTML = '';
  vis.forEach(n => { if (n.folded) return; (n.children || []).forEach(k => {
    const x1 = n.x + els.get(n).offsetWidth, x2 = k.x, mx = (x1 + x2) / 2;
    const p = document.createElementNS('http://www.w3.org/2000/svg', 'path');
    p.setAttribute('d', 'M' + x1 + ' ' + n.y + ' C' + mx + ' ' + n.y + ' ' + mx + ' ' + k.y + ' ' + x2 + ' ' + k.y);
    if (query && !matches(k)) p.classList.add('dim'); links.appendChild(p); }); });
}
function show(n){
  const el = els.get(n); if (!el) return; shown = n; els.forEach(e => e.classList.remove('on')); el.classList.add('on');
  const kind = n.isRoot ? ['var(--ink)', (DATA.levels[0] || {}).name || 'the workspace'] : (KINDS[n.kind] || KINDS.other);
  let h = '<div class="k" style="--c:' + kind[0] + '">' + esc(kind[1]) + '</div><h3>' + esc(n.name) + '</h3><div class="path">' + esc(n.path) + '</div>';
  if (n.label) h += '<p>' + esc(n.label) + '</p>';
  const meta = [];
  if (n.isRoot) { meta.push(totalFolders + ' folders'); meta.push(totalFiles + ' files'); meta.push('drawn ' + DATA.written + (ago(DATA.written) ? ', ' + ago(DATA.written) : '')); }
  else { if (n.files != null) meta.push(n.files === 0 ? 'empty' : n.files + ' files in it and below'); if (n.newest) meta.push('last changed ' + ago(n.newest) + ' (' + n.newest + ')'); if (n.types) meta.push(n.types); }
  if (meta.length) h += '<div class="meta">' + esc(meta.join(' · ')) + '</div>';
  if (n.belongs) h += '<div class="r ok">Belongs here: ' + esc(n.belongs) + (n.proposed ? ' <span class="prop">(proposed)</span>' : '') + '</div>';
  if (n.not_here) h += '<div class="r no">Not here: ' + esc(n.not_here) + '</div>';
  (n.flags || []).forEach(f => { h += '<div class="r fl">' + esc(f.what) + (f.why ? ' ' + esc(f.why) : '') + (f.goes ? ' Would go to: ' + esc(f.goes) : '') + '</div>'; });
  if (n.status === 'new') h += '<div class="r nw">New since the last map' + (DATA.previous ? ' (' + esc(DATA.previous) + ')' : '') + '</div>';
  (n.gone || []).forEach(g => { h += '<div class="r gn">Gone since the last map: ' + esc(g) + '</div>'; });
  if (n.notes && n.notes.length) { h += '<div class="h">From us</div>'; n.notes.forEach(t => { h += '<div class="r us">' + esc(t) + '</div>'; }); }
  tip.innerHTML = h;
  const sr = stage.getBoundingClientRect(), er = el.getBoundingClientRect();
  let left = er.right - sr.left + stage.scrollLeft + 14, top = er.top - sr.top + stage.scrollTop - 8;
  if (left + 350 > stage.scrollLeft + stage.clientWidth) left = Math.max(0, er.left - sr.left + stage.scrollLeft - 344);
  tip.style.left = left + 'px'; tip.style.top = top + 'px'; tip.classList.add('show');
  const th = tip.offsetHeight, bottom = Math.min(window.innerHeight - sr.top, stage.clientHeight) + stage.scrollTop;
  if (top + th > bottom) tip.style.top = Math.max(stage.scrollTop, er.bottom - sr.top + stage.scrollTop - th + 8) + 'px';
}
function hide(){ tip.classList.remove('show'); els.forEach(e => e.classList.remove('on')); shown = null; pinned = false; }
function unfoldTo(n){ for (let p = n.parent; p; p = p.parent) p.folded = false; }
q.addEventListener('input', () => { query = q.value.trim().toLowerCase(); if (query) all.forEach(n => { if (matches(n)) unfoldTo(n); }); draw(); });
document.addEventListener('keydown', e => { if (e.key === 'Escape') { if (q.value) { q.value = ''; query = ''; draw(); } hide(); q.blur(); } });
document.addEventListener('click', e => { if (!e.target.closest('.node') && !e.target.closest('.tip')) hide(); });
window.addEventListener('resize', draw);
window.addEventListener('beforeprint', () => { all.forEach(n => { n._f = n.folded; n.folded = false; }); draw(); document.querySelectorAll('.more details').forEach(d => d.open = true); });
window.addEventListener('afterprint', () => { all.forEach(n => { n.folded = n._f; }); draw(); });
draw();
(function openHash(){ const h = decodeURIComponent(location.hash.replace(/^#/, '')); if (!h) return;
  const n = all.find(x => x.path === h || x.path === h + '/'); if (!n) return; unfoldTo(n); draw();
  setTimeout(() => { const el = els.get(n); if (!el) return; el.scrollIntoView({ block: 'center', inline: 'center' }); pinned = true; show(n); el.focus(); }, 350); })();
</script>
</body>
</html>
"""


def esc(s):
    return html_mod.escape(str(s or ""))


def walk(nodes):
    for n in nodes:
        yield n
        yield from walk(n.get("children") or [])


def attach_flags(data):
    nodes = list(walk(data.get("tree") or []))
    for n in nodes:
        n["flags"] = [{"what": n["flag"], "why": "", "goes": ""}] if n.get("flag") else []
    for o in data.get("out_of_place") or []:
        path = o.get("path", "")
        best = None
        for n in nodes:
            p = n.get("path", "")
            if p and (path.startswith(p) or path.startswith(data.get("folder", "") + "/" + p)) and (best is None or len(p) > len(best.get("path", ""))):
                best = n
        if best is None and nodes:
            best = nodes[0]
        if best is not None:
            best["flags"] = [f for f in best["flags"] if f.get("goes")]
            best["flags"].append({"what": path + ":", "why": o.get("why", ""), "goes": o.get("goes", "")})


def attach_previous(data, prev_path):
    if not os.path.isfile(prev_path):
        return
    try:
        prev = json.load(open(prev_path, encoding="utf-8"))
    except Exception:
        return
    old = {n.get("path") for n in walk(prev.get("tree") or [])}
    new_nodes = list(walk(data.get("tree") or []))
    new = {n.get("path") for n in new_nodes}
    data["previous"] = prev.get("written", "")
    for n in new_nodes:
        if n.get("path") not in old:
            n["status"] = "new"
    gone = sorted(p for p in old if p and p not in new)
    data["gone"] = gone
    for g in gone:
        parent = None
        for n in new_nodes:
            p = n.get("path", "")
            if p and g.startswith(p) and (parent is None or len(p) > len(parent.get("path", ""))):
                parent = n
        if parent is not None:
            parent.setdefault("gone", []).append(g)


def attach_notes(data, notes):
    paths = {n.get("path"): n for n in walk(data.get("tree") or [])}
    for line in notes.splitlines():
        t = line.strip().lstrip("-*").strip()
        m = re.match(r"^`?([^`\s]+/)`?\s*[:,]?\s*(.+)$", t)
        if not m:
            continue
        p, text = m.group(1), m.group(2).strip()
        if p in paths and text:
            paths[p].setdefault("notes", []).append(text)


def node_md(n, depth):
    pad = "  " * depth
    bits = [f"`{n.get('path','')}`", n.get("label", "")]
    if n.get("files") is not None:
        bits.append(f"{n['files']} files" + (f", newest {n['newest']}" if n.get("newest") else ""))
    if n.get("types"):
        bits.append(n["types"])
    line = f"{pad}- " + "; ".join(b for b in bits if b) + "."
    if n.get("belongs"):
        line += f" Belongs here: {n['belongs']}" + (" (proposed)" if n.get("proposed") else "") + "."
    if n.get("not_here"):
        line += f" Not here: {n['not_here']}."
    for f in n.get("flags") or []:
        line += (f" Looks out of place: {f['what']} {f.get('why','')}").rstrip() + (f" Would go to: {f['goes']}" if f.get("goes") else "") + "."
    if n.get("status") == "new":
        line += " New since the last map."
    for g in n.get("gone") or []:
        line += f" Gone since the last map: {g}."
    return "\n".join([line] + [node_md(c, depth + 1) for c in n.get("children") or []])


def old_notes(md_path):
    if not os.path.isfile(md_path):
        return ""
    text = open(md_path, encoding="utf-8").read()
    marker = "## Our notes"
    if marker not in text:
        return ""
    return text.split(marker, 1)[1].strip("\n")


NOTES_HINT = ("(Yours. Where things used to be, why a folder is arranged as it is, what a successor should know. "
              "A line that starts with a folder's path, as this file writes it, for example `rooms/remember/` and then the note, "
              "also appears on that folder's card on the page. /map-workspace keeps this section word for word.)")


def main(data_path):
    data = json.load(open(data_path, encoding="utf-8"))
    stem = os.path.splitext(os.path.basename(data_path))[0]
    out_dir = os.path.join(os.getcwd(), "references")
    os.makedirs(out_dir, exist_ok=True)
    md_path = os.path.join(out_dir, stem + ".md")
    html_path = os.path.join(out_dir, stem + ".html")
    prev_path = os.path.join(os.path.dirname(os.path.abspath(data_path)), stem + "-previous.json")
    notes = old_notes(md_path)
    if notes.strip().startswith("(Yours."):
        notes = ""
    attach_flags(data)
    attach_previous(data, prev_path)
    attach_notes(data, notes)

    legend = "".join(f'<span class="lg"><i style="background:{c}"></i>{esc(m)}</span>' for c, m in KINDS.values())
    where = "".join(f'<li>{esc(w["what"])} <code>{esc(w["path"])}</code></li>' for w in data.get("where", []))
    nf = data.get("not_found") or []
    not_found = f'<p class="notes">Not found here: {esc("; ".join(nf))}.</p>' if nf else ""
    oop = data.get("out_of_place") or []
    out_of_place = ("<ul>" + "".join(f'<li><code>{esc(o["path"])}</code> {esc(o["why"])} Would go to: {esc(o["goes"])}</li>' for o in oop) + "</ul>") if oop else '<p class="notes">Nothing found.</p>'
    changed = ""
    if data.get("previous"):
        new_paths = [n["path"] for n in walk(data.get("tree") or []) if n.get("status") == "new"]
        items = "".join(f"<li>New: <code>{esc(p)}</code></li>" for p in new_paths) + "".join(f"<li>Gone: <code>{esc(p)}</code></li>" for p in data.get("gone") or [])
        changed = f'<details><summary>Changed since the last map ({esc(data["previous"])})</summary>' + (f"<ul>{items}</ul>" if items else '<p class="notes">Nothing changed.</p>') + "</details>"
    page = PAGE
    for k, v in dict(FOLDER=esc(data.get("folder")), WRITTEN=esc(data.get("written")), LEGEND=legend, WHERE=where, NOT_FOUND=not_found,
                     OUT_OF_PLACE=out_of_place, CHANGED=changed, NOTES=esc(notes or NOTES_HINT),
                     DATA=json.dumps(data, ensure_ascii=False).replace("</", "<\\/"), KINDS=json.dumps(KINDS)).items():
        page = page.replace("@@" + k + "@@", v)
    open(html_path, "w", encoding="utf-8").write(page)

    md = [f"# Map of {data.get('folder')}", "",
          f"Folder mapped: {data.get('folder')}. Written {data.get('written')} by /map-workspace. The picture is {stem}.html, beside this file. Refresh with /map-workspace; find with /map-workspace QUESTION.", "",
          "## What each level means", ""]
    md += [f"- Level {i}, {l['name']}: {l['meaning']}" for i, l in enumerate(data.get("levels", []))]
    md += ["", "## What is where", ""] + [node_md(n, 0) for n in data.get("tree", [])]
    md += ["", "## Where things are", ""] + [f"- {w['what']}: `{w['path']}`" for w in data.get("where", [])]
    if nf:
        md += ["", "Not found here: " + "; ".join(nf) + "."]
    md += ["", "## Looks out of place", ""]
    md += [f"- `{o['path']}`: {o['why']} Would go to: {o['goes']}" for o in oop] or ["Nothing found."]
    if data.get("previous"):
        md += ["", f"## Changed since the last map ({data['previous']})", ""]
        md += ([f"- New: `{n['path']}`" for n in walk(data.get("tree") or []) if n.get("status") == "new"]
               + [f"- Gone: `{p}`" for p in data.get("gone") or []]) or ["Nothing changed."]
    md += ["", "## Our notes", "", notes or NOTES_HINT, ""]
    open(md_path, "w", encoding="utf-8").write("\n".join(md))
    print(html_path)
    print(md_path)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])

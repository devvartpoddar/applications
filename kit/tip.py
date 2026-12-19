"""One tooltip for everything with a `data-tip` (bars, heat cells, tags): what it is, then the count.
A mouse hovers, a finger taps (the tip stays until the next tap elsewhere), the keyboard focuses.
CSS and JS are what kit.page adds to every page."""
from __future__ import annotations

CSS = """
.kit-tip { position: fixed; z-index: 3000; display: none; pointer-events: none; max-width: 320px; padding: 6px 10px; border-radius: var(--k-radius);
  background: var(--k-ink); color: #fff; font: 400 var(--k-fs-s)/var(--k-lh-s) var(--k-font); box-shadow: 0 2px 8px rgba(0,0,0,.25); }
.kit-tip b { display: block; font-weight: 600; }
"""

JS = """
(function () {
  var tip = document.createElement('div'); tip.className = 'kit-tip'; document.addEventListener('DOMContentLoaded', function () { document.body.appendChild(tip); });
  var cur = null;
  function show(t, x, y) {
    var lines = t.getAttribute('data-tip').split('\\n');
    tip.innerHTML = ''; var b = document.createElement('b'); b.textContent = lines[0]; tip.appendChild(b);
    lines.slice(1).forEach(function (l) { var d = document.createElement('div'); d.textContent = l; tip.appendChild(d); });
    tip.style.display = 'block'; cur = t; place(x, y);
  }
  function hide() { tip.style.display = 'none'; cur = null; }
  function place(cx, cy) {
    var w = tip.offsetWidth, h = tip.offsetHeight, x = cx + 14, y = cy + 16;
    if (x + w > window.innerWidth - 8) x = cx - w - 14;
    if (y + h > window.innerHeight - 8) y = cy - h - 12;
    tip.style.left = Math.max(4, x) + 'px'; tip.style.top = Math.max(4, y) + 'px';
  }
  function at(t) { var r = t.getBoundingClientRect(); return [Math.min(r.left + 24, window.innerWidth - 24), r.bottom - 8]; }
  function owner(e) { return e.target.closest && e.target.closest('[data-tip]'); }
  // a mouse hovers; a finger taps (the tip stays until the next tap elsewhere); the keyboard focuses
  document.addEventListener('mouseover', function (e) { var t = owner(e); if (t) show(t, e.clientX, e.clientY); else hide(); });
  document.addEventListener('mousemove', function (e) { if (cur && e.pointerType !== 'touch') place(e.clientX, e.clientY); });
  document.addEventListener('click', function (e) { var t = owner(e); if (!t) return hide(); var p = at(t); show(t, e.clientX || p[0], e.clientY || p[1]); });
  document.addEventListener('focusin', function (e) { var t = owner(e); if (t) { var p = at(t); show(t, p[0], p[1]); } });
  document.addEventListener('focusout', hide);
  document.addEventListener('keydown', function (e) { if (e.key === 'Escape') hide(); });
  document.addEventListener('mouseleave', hide);
})();
"""

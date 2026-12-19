"""One look, in one place. Every visual constant of an app built on the kit
(the font and its sizes, the blue ramp that says how much, the investment
and policy colours, the lines and labels, the corner radius, how a thing that
can be clicked behaves) is set here once. The HTML components
read it as CSS variables (css()), the plotly figures read it as Python
(look(), ramp()), so a chart and a table drawn by different tools cannot drift
apart. The house palette in _brand.yml wins where it names a colour, and its body font where it names one;
the type sizes are set here only."""
from __future__ import annotations

from kit.theme import brand, palette

_DEFAULT = {
    "font": "Inter, system-ui, sans-serif",     # only if the brand file names no font
    # the one type scale: a page title and a big number, a subtitle, body text, small text (notes, labels, axes); two
    # weights (400, 600) and three greys (ink for text, ink2 for labels, muted for notes)
    "type": {"t": (22, 1.2), "h": (16, 1.3), "b": (14, 1.45), "s": (12.5, 1.45)},
    "size_s": 12.5,
    # one card: its padding, its title bar, the gap between cards
    "pad": 16, "head_h": 44, "gap": 16,
    "ink": "#1b1f24", "ink2": "#4b5563", "muted": "#6b7280", "line": "#d9dde3", "rule": "#eceef1", "mist": "#f4f5f7",
    "blue": "#2458b3", "hover": "#f4f7fc",
    # the one blue ramp that says how much (map, heat map, bars): its first step is clearly apart from the
    # no-data grey, its last a deep blue; numbers on the darker half are written in white
    "ramp": ((185, 208, 239), (141, 179, 230), (90, 143, 214), (47, 104, 189), (19, 63, 140)), "ramp_light_text": 0.5,
    "bar_t": 0.62,
    "investment": ("#e1f1ed", "#17695a"), "policy": ("#fbefd9", "#8a5a00"),
    "radius": 4, "radius_lg": 6, "row_h": 30,
}


def look() -> dict:
    """The look: the defaults, with the brand's palette and body font over them. The type sizes are
    this file's (the scale above), not _brand.yml's."""
    p = palette()
    out = dict(_DEFAULT)
    family = ((brand().get("typography") or {}).get("base") or {}).get("family")
    if family:
        out["font"] = f"{family}, system-ui, sans-serif"
    for k in ("ink", "mist", "line", "blue"):
        if p.get(k):
            out[k] = p[k]
    out["bar"] = ramp(out["bar_t"], out)
    return out


def ramp(t: float, L: dict | None = None) -> str:
    """The blue that says how much: 0 is the lightest step with data (clearly apart from the no-data grey), 1 a deep
    blue. Every map, heat map and bar takes its colour from here."""
    stops = (L or _DEFAULT)["ramp"]
    t = max(0.0, min(1.0, float(t))) * (len(stops) - 1)
    i = min(int(t), len(stops) - 2)
    f = t - i
    return "rgb(" + ",".join(str(round(a + (b - a) * f)) for a, b in zip(stops[i], stops[i + 1])) + ")"


def ramp_ink(t: float) -> str:
    """The colour a number is written in on ramp(t): dark on the light half, white on the dark half."""
    return "#ffffff" if t > _DEFAULT["ramp_light_text"] else _DEFAULT["ink"]


def css() -> str:
    """The variables every component reads, and the rules that make everything clickable behave the same way."""
    L = look()
    ty = L["type"]
    fs = "".join(f"--k-fs-{k}: {v[0]}px; " for k, v in ty.items())
    return f"""
:root {{ {fs}--k-lh-t: {ty['t'][1]}; --k-lh: {ty['b'][1]}; --k-lh-s: {ty['s'][1]}; --k-pad: {L['pad']}px; --k-gap: {L['gap']}px;
  --bs-body-font-size: {ty['b'][0]}px; --bs-body-line-height: {ty['b'][1]}; --bs-card-spacer-y: {L['pad']}px; --bs-card-spacer-x: {L['pad']}px;
  --k-font: {L['font']}; --k-size-s: {L['size_s']}px; --k-ink: {L['ink']}; --k-ink2: {L['ink2']};
  --k-muted: {L['muted']}; --k-line: {L['line']}; --k-rule: {L['rule']}; --k-mist: {L['mist']}; --k-blue: {L['blue']};
  --k-bar: {L['bar']}; --k-hover: {L['hover']}; --k-radius: {L['radius']}px;
  --k-radius-lg: {L['radius_lg']}px; --k-row-h: {L['row_h']}px; --k-inv-bg: {L['investment'][0]}; --k-inv: {L['investment'][1]};
  --k-pol-bg: {L['policy'][0]}; --k-pol: {L['policy'][1]}; }}
/* the type scale everywhere: body, inputs, cards */
body {{ font-size: var(--k-fs-b); line-height: var(--k-lh); color: var(--k-ink); }}
.form-control, .form-select, .selectize-input, .selectize-input input, .selectize-dropdown, .form-check-label, .control-label,
.shiny-input-container > label, .btn, .navbar .nav-link {{ font-size: var(--k-fs-b); }}
.selectize-input, .selectize-input input {{ color: var(--k-ink); }}
.shiny-input-container > label, .control-label {{ font-weight: 600; color: var(--k-ink2); font-size: var(--k-fs-s); margin-bottom: 4px; }}
.btn-sm {{ font-size: var(--k-fs-s); }}
h1, h2, h3, .h3, .h4 {{ font-size: var(--k-fs-t); line-height: var(--k-lh-t); font-weight: 600; }}
h4, h5, h6, .h5 {{ font-size: var(--k-fs-h); line-height: var(--k-lh-t); font-weight: 600; }}
.card {{ margin-bottom: var(--k-gap); }}
.card > .card-header {{ font-size: var(--k-fs-b); font-weight: 600; line-height: var(--k-lh); padding: 0 var(--k-pad); min-height: {L['head_h']}px;
  display: flex; align-items: center; justify-content: space-between; gap: 8px; }}
.card > .card-body {{ padding: var(--k-pad); }}
.bslib-grid {{ gap: var(--k-gap); }}
.bslib-grid > .card, .bslib-grid > div > .card {{ margin-bottom: 0; }}
.bslib-grid {{ margin-bottom: var(--k-gap); }}
/* anything that can be clicked: the same pointer, the same hover, the same focus ring */
.kit-heat .h, .kit-card {{ cursor: pointer; }}
.kb-row:hover {{ background: var(--k-hover); }}
.kit-heat .h:hover {{ outline: 2px solid var(--k-blue); outline-offset: -2px; }}
button:focus-visible {{ outline: 2px solid var(--k-blue); outline-offset: 1px; }}
/* one tooltip: what it is, then the count */
.kit-tip {{ position: fixed; z-index: 3000; display: none; pointer-events: none; max-width: 320px; padding: 6px 10px; border-radius: var(--k-radius);
  background: var(--k-ink); color: #fff; font: 400 var(--k-fs-s)/var(--k-lh-s) var(--k-font); box-shadow: 0 2px 8px rgba(0,0,0,.25); }}
.kit-tip b {{ display: block; font-weight: 600; }}
"""


def js() -> str:
    return """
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

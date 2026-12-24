"""Small HTML pieces Streamlit does not provide. All file text is escaped."""

from html import escape

CSS = """
<style>
.block-container {max-width: 1160px; padding-top: 2.2rem; padding-bottom: 4rem;}
h1, h2, h3 {letter-spacing: -0.01em;}
.brand {font-weight:700; font-size:1.15rem; color:#1b64be;}
[class*="st-key-card"] {background:#fff;}
.hero h1 {font-size:clamp(1.9rem,4.4vw,2.9rem); line-height:1.12; padding:0; margin:.4rem 0 .8rem; max-width:18ch;}
.hero p {font-size:1.08rem; color:#4b525b; max-width:52ch; margin:0 0 .4rem;}
.gets {list-style:none; padding:0 !important; margin:1.4rem 0 0 !important; max-width:30rem;}
.gets li {margin:0 !important; padding:.7rem 0; border-top:1px solid #dfe4ea; color:#4b525b; font-size:.98rem;}
.gets b {color:#191919; display:block;}
.kpis {display:grid; grid-template-columns:repeat(4,1fr); background:#fff; border:1px solid #dfe4ea;
  border-radius:.75rem; overflow:hidden;}
.kpi {padding:1.05rem 1.25rem; border-left:1px solid #e8ebef; min-width:0;}
.kpi:first-child {border-left:0;}
.kpi .l {font-size:.9rem; color:#5f6670;}
.kpi .v {font-size:clamp(1.35rem,2.6vw,1.95rem); font-weight:700; color:#191919; line-height:1.3;}
.kpi .d {font-size:.86rem; color:#5f6670;}
.up {color:#006c10; font-weight:600;} .down {color:#b42526; font-weight:600;}
.acts {display:grid; gap:.6rem;}
.act {display:grid; grid-template-columns:8.2rem 1fr auto; gap:1.1rem; align-items:center; background:#fff;
  border:1px solid #dfe4ea; border-radius:.75rem; padding:.9rem 1.25rem;}
.tag {justify-self:start; font-size:.84rem; font-weight:600; padding:.2rem .6rem; border-radius:.4rem; white-space:nowrap;}
.tag.critical {background:#fdeaea; color:#a11d1e;} .tag.warning {background:#fff3d6; color:#7a4d00;}
.tag.good {background:#e4f6e7; color:#00600e;}
.act .t {font-weight:650; color:#191919; font-size:1.03rem;} .act .x {color:#4b525b; font-size:.94rem;}
.act .n {text-align:right;} .act .n b {display:block; font-size:1.25rem; color:#191919;}
.act .n span {font-size:.82rem; color:#5f6670; display:block; max-width:9.5rem; margin-left:auto; line-height:1.3;}
@media (max-width:760px) {
  .gets {display:none;}
  .kpis {grid-template-columns:1fr 1fr;} .kpi {padding:.85rem 1rem;}
  .kpi:nth-child(3) {border-left:0;} .kpi:nth-child(n+3) {border-top:1px solid #e8ebef;}
  .act {grid-template-columns:1fr; gap:.45rem; padding:.95rem 1rem;}
  .act .n {text-align:left; display:flex; gap:.5rem; align-items:baseline;} .act .n span {margin:0; max-width:none;}
}
</style>
"""

BRAND = '<div class="brand">Shop Sales Analyst</div>'

HERO = """<div class="hero"><h1>See what your shop should do next</h1>
<p>Upload the sales file from your billing software. In a minute you know what earns, what is stuck and what to reorder.</p>
<ul class="gets"><li><b>Where money is lost</b>Items sold below cost, and busy items with thin margins</li>
<li><b>What to buy this week</b>Items about to run out, with a quantity to order</li>
<li><b>What to clear</b>Stock that stopped selling, and the cash tied up in it</li></ul></div>"""


def kpis(items) -> str:
    """items: (label, value, change or None, note). change is a fraction vs the previous period."""
    cells = []
    for label, value, change, note in items:
        if change is None:
            sub = escape(note)
        else:
            word, cls, arrow = ("up", "up", "▲") if change >= 0 else ("down", "down", "▼")
            sub = f'<span class="{cls}">{arrow} {abs(change):.0%} {word}</span> {escape(note)}'
        cells.append(f'<div class="kpi"><div class="l">{escape(label)}</div>'
                     f'<div class="v">{escape(value)}</div><div class="d">{sub}</div></div>')
    return f'<div class="kpis">{"".join(cells)}</div>'


def actions(items) -> str:
    rows = [f'<div class="act"><span class="tag {a.kind}">{escape(a.tag)}</span>'
            f'<div><div class="t">{escape(a.title)}</div><div class="x">{escape(a.detail)}</div></div>'
            f'<div class="n"><b>{escape(a.value)}</b><span>{escape(a.value_label)}</span></div></div>' for a in items]
    return f'<div class="acts">{"".join(rows)}</div>'

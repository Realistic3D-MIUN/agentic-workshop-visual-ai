"""Rebuild everything: simulate -> data.json -> report.html -> report.pdf + page-1.png -> tests.

Usage: python build.py [--no-render]   (--no-render skips the browser step)
Only the Python standard library is needed; Playwright is used for PDF/PNG.
"""
import hashlib, json, math, random, subprocess, sys
from pathlib import Path

HERE = Path(__file__).parent
F_PX = 800.0                      # focal length, pixels
SIGMA_D = 0.25                    # disparity noise, pixels (std dev)
BASELINES = [0.05, 0.10, 0.20]    # metres
DISTANCES = list(range(1, 13))    # metres
TRIALS = 4000
SEED = 20260101
REL_LIMIT = 0.05                  # usable range: RMS error below 5 % of distance


def simulate():
    rng = random.Random(SEED)
    rows = []
    for b in BASELINES:
        for z in DISTANCES:
            d = F_PX * b / z
            se = 0.0
            for _ in range(TRIALS):
                dm = d + rng.gauss(0, SIGMA_D)
                err = F_PX * b / dm - z
                se += err * err
            rms = math.sqrt(se / TRIALS)
            theory = z * z * SIGMA_D / (F_PX * b)
            rows.append({"b": b, "z": z, "rms": rms, "theory": theory})
    return rows


def slope(xs, ys):
    lx = [math.log(x) for x in xs]; ly = [math.log(y) for y in ys]
    mx = sum(lx) / len(lx); my = sum(ly) / len(ly)
    return sum((a - mx) * (c - my) for a, c in zip(lx, ly)) / sum((a - mx) ** 2 for a in lx)


def derive(rows):
    """Every number the text may quote: key -> (value, format spec)."""
    n = {}
    n["f"] = (F_PX, ".0f"); n["sigma"] = (SIGMA_D, ".2f"); n["trials"] = (TRIALS, "d")
    n["nbase"] = (len(BASELINES), "d")
    n["zmin"] = (min(DISTANCES), "d"); n["zmax"] = (max(DISTANCES), "d")
    n["zA"] = (2, "d"); n["zB"] = (5, "d"); n["zC"] = (10, "d")
    n["limit"] = (REL_LIMIT * 100, ".0f")
    for i, b in enumerate(BASELINES):
        n[f"b{i}"] = (b * 100, ".0f")  # centimetres
        rs = [r for r in rows if r["b"] == b]
        for z in (2, 5, 10):
            r = next(r for r in rs if r["z"] == z)
            n[f"rms_b{i}_z{z}"] = (r["rms"] * 100, ".1f")   # centimetres
        n[f"th_b{i}_z10"] = (next(r for r in rs if r["z"] == 10)["theory"] * 100, ".1f")
        n[f"slope_b{i}"] = (slope([r["z"] for r in rs], [r["rms"] for r in rs]), ".2f")
        ok = [r["z"] for r in rs if r["rms"] / r["z"] <= REL_LIMIT]
        n[f"range_b{i}"] = (max(ok), "d")
        n[f"relmax_b{i}"] = (max(r["rms"] / r["z"] for r in rs) * 100, ".1f")
    r10 = lambda i: n[f"rms_b{i}_z10"][0]
    n["ratio_01"] = (r10(0) / r10(1), ".1f")
    n["ratio_02"] = (r10(0) / r10(2), ".1f")
    n["maxdev"] = (max(abs(r["rms"] / r["theory"] - 1) for r in rows) * 100, ".1f")
    n["maxdev_near"] = (max(abs(r["rms"] / r["theory"] - 1) for r in rows if r["z"] <= 8) * 100, ".1f")
    return n


def data_hash(rows):
    return hashlib.sha256(json.dumps(rows, sort_keys=True).encode()).hexdigest()[:12]


COLORS = ["#0D76BD", "#E07B00", "#4A4A4A"]


def svg_chart(rows, kind, h):
    """Hand-drawn SVG line chart. kind 'abs' = RMS error (cm), 'rel' = percent of distance."""
    W, H, L, R, T, B = 520, 250, 52, 12, 12, 40
    def val(r, key="rms"):
        v = r[key] * 100
        return v if kind == "abs" else v / r["z"]
    ymax_raw = max(val(r) for r in rows)
    step = {"abs": 20, "rel": 1}[kind]
    ymax = math.ceil(ymax_raw / step) * step
    X = lambda z: L + (z - 1) / (max(DISTANCES) - 1) * (W - L - R)
    Y = lambda v: T + (1 - v / ymax) * (H - T - B)
    o = [f'<svg viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg" role="img" '
         f'data-source-hash="{h}" font-family="Arial, sans-serif" font-size="10">']
    for k in range(int(ymax / step) + 1):
        v = k * step
        o.append(f'<line x1="{L}" x2="{W-R}" y1="{Y(v):.1f}" y2="{Y(v):.1f}" stroke="#DDE3E8"/>'
                 f'<text x="{L-6}" y="{Y(v)+3:.1f}" text-anchor="end" fill="#444">{v}</text>')
    for z in DISTANCES:
        o.append(f'<text x="{X(z):.1f}" y="{H-B+14}" text-anchor="middle" fill="#444">{z}</text>')
    o.append(f'<line x1="{L}" x2="{W-R}" y1="{Y(0)}" y2="{Y(0)}" stroke="#444"/>')
    o.append(f'<text x="{(L+W-R)/2}" y="{H-6}" text-anchor="middle" fill="#222">Distance z (m)</text>')
    yl = "RMS depth error (cm)" if kind == "abs" else "RMS error (% of distance)"
    o.append(f'<text transform="translate(12 {(T+H-B)/2}) rotate(-90)" text-anchor="middle" fill="#222">{yl}</text>')
    for i, b in enumerate(BASELINES):
        rs = [r for r in rows if r["b"] == b]
        c = COLORS[i]
        th = " ".join(f'{X(r["z"]):.1f},{Y(val(r, "theory")):.1f}' for r in rs)
        o.append(f'<polyline points="{th}" fill="none" stroke="{c}" stroke-width="1" stroke-dasharray="4 3" opacity=".7"/>')
        pts = " ".join(f'{X(r["z"]):.1f},{Y(val(r)):.1f}' for r in rs)
        o.append(f'<polyline points="{pts}" fill="none" stroke="{c}" stroke-width="1.8"/>')
        for r in rs:
            o.append(f'<circle cx="{X(r["z"]):.1f}" cy="{Y(val(r)):.1f}" r="2.4" fill="{c}"/>')
        ly = T + 8 + 13 * i
        o.append(f'<line x1="{L+10}" x2="{L+30}" y1="{ly}" y2="{ly}" stroke="{c}" stroke-width="1.8"/>'
                 f'<text x="{L+35}" y="{ly+3}" fill="#222">b = {b*100:.0f} cm</text>')
    o.append('</svg>')
    return "".join(o)


def N(n, k):
    v, f = n[k]
    return f'<span data-key="{k}">{format(v, f)}</span>'


def build_html(rows, n, h):
    x = lambda k: N(n, k)
    table = [f"<table><tr><th>Baseline</th><th>RMS error at {x('zA')} m (cm)</th><th>at {x('zB')} m (cm)</th>"
             f"<th>at {x('zC')} m (cm)</th><th>Fitted slope</th><th>Range within limit (m)</th></tr>"]
    for i in range(3):
        table.append(f"<tr><td>{x(f'b{i}')} cm</td><td>{x(f'rms_b{i}_z2')}</td><td>{x(f'rms_b{i}_z5')}</td>"
                     f"<td>{x(f'rms_b{i}_z10')}</td><td>{x(f'slope_b{i}')}</td><td>{x(f'range_b{i}')}</td></tr>")
    table.append("</table>")
    tpl = (HERE / "template.html").read_text(encoding="utf-8")
    subs = {"{{FIG1}}": svg_chart(rows, "abs", h), "{{FIG2}}": svg_chart(rows, "rel", h),
            "{{TABLE}}": "".join(table), "{{HASH}}": h}
    for k in n:
        subs["{{" + k + "}}"] = x(k)
    for a, b in subs.items():
        tpl = tpl.replace(a, b)
    assert "{{" not in tpl, "unfilled placeholder"
    (HERE / "report.html").write_text(tpl, encoding="utf-8")


def render():
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        br = p.chromium.launch()
        try:
            pg = br.new_page(viewport={"width": 794, "height": 1123}, device_scale_factor=1200 / 794)
            pg.goto((HERE / "report.html").as_uri())
            pg.pdf(path=str(HERE / "report.pdf"), prefer_css_page_size=True, print_background=True)
            pg.locator(".page").first.screenshot(path=str(HERE / "page-1.png"))
        finally:
            br.close()


def main():
    rows = simulate()
    h = data_hash(rows)
    n = derive(rows)
    (HERE / "data.json").write_text(json.dumps(
        {"params": {"f_px": F_PX, "sigma_px": SIGMA_D, "trials": TRIALS, "seed": SEED},
         "hash": h, "rows": rows,
         "numbers": {k: {"value": v, "fmt": f} for k, (v, f) in n.items()}}, indent=1))
    build_html(rows, n, h)
    if "--no-render" not in sys.argv:
        render()
    r = subprocess.run([sys.executable, str(HERE / "test_report.py")])
    sys.exit(r.returncode)


if __name__ == "__main__":
    main()

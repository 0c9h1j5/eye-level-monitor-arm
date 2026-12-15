"""results.json(+ results_nogscale.json, check_wrist_dense.txt, scan_gas_scale.txt) → report.html. 실행: uv run --frozen python make_report.py"""
import json, math
R = json.load(open("results.json")); R0 = json.load(open("results_f1fit.json"))
M, S, M0 = R["mixed"], R["serial"], R0["mixed"]
Z, G, GG = M["zfl"], M["gas"], M["gas_geo"]
MG, LIM = 1.35, 21.0
pct = lambda st, dy, t: 100 * (st + dy / t) * MG / LIM
cls = lambda p: "ok" if p <= 90 else ("warn" if p <= 100 else "bad")
cell = lambda p: f'<td class="{cls(p)}">{p:.0f}%</td>'
kgs = lambda r: "0 (본체 분리)" if r["kg"] == 0 else f"{r['kg']:.2f}"


def a_rows(rows):
    h = ""
    for r in rows:
        d = r["dyn"]; w2, w3 = r["box"]; h2, h3 = r["hold_box"]
        h += f"<tr><td>{kgs(r)}</td>" + "".join(cell(pct(w2, d['k2'], t)) + cell(pct(w3, d['ku'], t)) for t in (0.6, 1.0))
        h += cell(100 * w2 * MG / LIM) + cell(100 * w3 * MG / LIM) + cell(100 * h3 * MG / LIM) + f"<td>{d['k2']:.2f} / {d['ku']:.2f}</td></tr>"
    return h


def b_rows(rows):
    h = ""
    for r in rows:
        dk = r["dynk"]; w2, w3 = r["box"]; h2, h3 = r["hold_box"]
        h += f"<tr><td>{kgs(r)}</td>"
        for t in (0.6, 1.0):
            v2 = (w2 + dk[0] / t) * MG
            h += f'<td class="{cls(100*v2/LIM)}">{v2:.1f} ({100*v2/LIM:.0f}%)</td>' + cell(pct(w3, dk[1], t))
        h += f'<td class="{cls(100*h2*MG/LIM)}">{h2*MG:.1f}</td><td class="{cls(100*h3*MG/LIM)}">{h3*MG:.1f}</td><td>{dk[0]:.2f} / {dk[1]:.2f}</td></tr>'
    return h


A = [r for r in M["rows"] if r["kg"] > 0]; A0 = [r for r in M0["rows"] if r["kg"] > 0]
Bm = [r for r in S["rows"] if r["kg"] > 0]
wA = lambda rows: max(max(pct(r["box"][0], r["dyn"]["k2"], 0.6), pct(r["box"][1], r["dyn"]["ku"], 0.6)) for r in rows)
hA = lambda rows: max(r["hold_box"][1] for r in rows) * MG / LIM * 100
b06 = max((r["box"][0] + r["dynk"][0] / 0.6) * MG for r in Bm)
b10 = max((r["box"][0] + r["dynk"][0] / 1.0) * MG for r in Bm)
bh2 = max(r["hold_box"][0] for r in Bm) * MG
bh3 = max(r["hold_box"][1] for r in Bm) * MG
b3 = max(pct(r["box"][1], r["dynk"][1], 0.6) for r in Bm)
z0 = [r for r in M["rows"] if r["kg"] == 0][0]
rpm = lambda w, n: w * n * 60 / (2 * math.pi)
w2 = S["omega"][0]
ple = [("PLE60 2단 i=20", 20, 44, 0.87), ("PLE60 2단 i=32", 32, 44, 0.87), ("PLE60 2단 i=40", 40, 40, 0.87), ("PLE60 3단 i=80", 80, 44, 0.51), ("PLE60 3단 i=100", 100, 44, 0.51)]
ple_rows = "".join(f"<tr><td>{nm}</td><td>{tn}</td><td class='{cls(100*b06/(0.7*tn))}'>{100*b06/(0.7*tn):.0f}%</td><td>{rpm(w2, n):.0f}</td>"
                   f"<td>{b06/(0.7*n*eta):.2f}</td><td class='{cls(100*bh2/(0.7*min(2*n*eta, tn)))}'>{100*bh2/(0.7*min(2*n*eta, tn)):.0f}%</td></tr>" for nm, n, tn, eta in ple)
A2 = max((r["box"][0] + r["dyn"]["k2"] / 0.6) * MG for r in A); A3 = max((r["box"][1] + r["dyn"]["ku"] / 0.6) * MG for r in A)
dense = open("check_wrist_dense.txt").read().strip().replace("\n", "<br>")
window = open("gas_window.txt", encoding="utf8").read().strip().replace("<", "&lt;")
v = dict(A_ROWS=a_rows(M["rows"]), B_ROWS=b_rows(S["rows"]), WA=f"{wA(A):.0f}", HA=f"{hA(A):.1f}", WA0=f"{wA(A0):.0f}", HA0=f"{hA(A0):.1f}",
         F1=f"{GG['F1']:.0f}", F10=f"{M0['gas_geo']['F1']:.0f}", B06=f"{b06:.1f}", B10=f"{b10:.1f}", B06N=f"{b06/0.7:.1f}", B10N=f"{b10/0.7:.1f}",
         BH2=f"{bh2:.1f}", BH3=f"{bh3:.1f}", BI=f"{bh2/(0.7*2*0.87):.1f}", B3=f"{b3:.0f}", PLE=ple_rows,
         A2=f"{A2:.1f}", A3=f"{A3:.1f}", A2T=f"{A2/(0.7*20*0.94):.2f}", A3T=f"{A3/(0.7*20*0.94):.2f}",
         A2R=f"{rpm(A[-1]['dyn']['w2'], 20):.0f}", A3R=f"{rpm(A[-1]['dyn']['wu'], 20):.0f}",
         Z0J2=f"{100*z0['box'][0]*MG/LIM:.0f}", Z0J3=f"{100*z0['box'][1]*MG/LIM:.0f}", Z0H=f"{100*z0['hold_box'][1]*MG/LIM:.0f}", Z0HN=f"{z0['hold_box'][1]*MG:.1f}",
         ZA=f"{Z['a']*1e3:.1f}", ZPHI=f"{math.degrees(Z['phi']):.1f}", ZB=f"{Z['b']*1e3:.1f}", ZC0=f"{Z['c0']*1e3:.1f}", ZRES=f"{Z['res']:.2f}",
         ZDP=f"{Z['d_path'][1]*1e3:.1f}", ZDB=f"{Z['d_box'][1]*1e3:.1f}", ZAB=f"{Z['AB_min']*1e3:.2f}", ZF=f"{Z['F_max']:.0f}", ZF121=f"{Z['F_max']*1.21:.0f}",
         GA=f"{G['p'][0]*1e3:.1f}", GPHI=f"{math.degrees(G['p'][1]):.1f}", GB=f"{G['p'][2]*1e3:.1f}",
         GL=f"{GG['L'][0]*1e3:.0f}~{GG['L'][1]*1e3:.0f}", GX=f"{GG['x'][0]*1e3:.1f}~{GG['x'][1]*1e3:.1f}", GGAM=f"{GG['gamma_deg'][0]:.1f}~{GG['gamma_deg'][1]:.1f}",
         GFM=f"{GG['F_max_X14_nom']:.0f}", GFM121=f"{GG['F_max_X14_nom']*1.21:.0f}", GBR=f"{GG['bracket_angle_span_deg']:.1f}", GFR=f"{GG['forearm_angle_span_deg']:.1f}",
         GLAT=f"{GG['pinA_lateral_mm'][0]:.1f}~{GG['pinA_lateral_mm'][1]:.1f}", DENSE=dense, WINDOW=window)
html = open("report_template.html", encoding="utf8").read()
for k, x in v.items():
    html = html.replace("{{" + k + "}}", x)
assert "{{" not in html, "치환 안 된 자리"
open("report.html", "w", encoding="utf8").write(html)
print({k: x for k, x in v.items() if len(x) < 40})

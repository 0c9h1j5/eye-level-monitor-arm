"""results.json → report.html (한국어 한 장). 실행: uv run --frozen python make_report.py"""
import json, math
R = json.load(open("results.json"))
QS = json.load(open("results_qs19.json"))
M, S = R["mixed"], R["serial"]
d = M["dyn"]; dk = S["dynk"]; Z = M["zfl"]; G = M["gas"]
MG, LIM = 1.35, 21.0
pct = lambda st, dy, t: 100 * (st + dy / t) * MG / LIM
cls = lambda p: "ok" if p <= 90 else ("warn" if p <= 100 else "bad")
cell = lambda p: f'<td class="{cls(p)}">{p:.0f}%</td>'


def a_rows(rows, stack):
    h = ""
    for r in rows:
        w2, w3 = r[stack]
        kg = "0 (본체 분리)" if r["kg"] == 0 else f"{r['kg']:.2f}"
        h += f"<tr><td>{kg}</td>" + "".join(cell(pct(w2, d['k2'], t)) + cell(pct(w3, d['ku'], t)) for t in (0.6, 1.0))
        h += cell(100 * w2 * MG / LIM) + cell(100 * w3 * MG / LIM) + cell(100 * r["wrist_J3"] * MG / LIM) + "</tr>"
    return h


def b_rows(rows, stack):
    h = ""
    for r in rows:
        w2, w3 = r[stack]
        kg = "0 (본체 분리)" if r["kg"] == 0 else f"{r['kg']:.2f}"
        h += f"<tr><td>{kg}</td>"
        for t in (0.6, 1.0):
            v2 = (w2 + dk[0] / t) * MG
            h += f'<td class="{cls(100*v2/LIM)}">{v2:.1f} ({100*v2/LIM:.0f}%)</td>' + cell(pct(w3, dk[1], t))
        h += f'<td class="{cls(100*r["wrist"][0]*MG/LIM)}">{r["wrist"][0]*MG:.1f}</td><td class="{cls(100*r["wrist"][1]*MG/LIM)}">{r["wrist"][1]*MG:.1f}</td></tr>'
    return h


rowsA = [r for r in M["rows"] if r["kg"] > 0]
worstA = max(max(pct(r["k+set"][0], d["k2"], 0.6), pct(r["k+set"][1], d["ku"], 0.6)) for r in rowsA)
worstAb = max(max(r["k+set"][0], r["k+set"][1], r["wrist_J3"]) * MG / LIM * 100 for r in rowsA)
rowsB = [r for r in S["rows"] if r["kg"] > 0]
b06 = max((r["k+set"][0] + dk[0] / 0.6) * MG for r in rowsB)
b10 = max((r["k+set"][0] + dk[0] / 1.0) * MG for r in rowsB)
bbr2 = max(r["wrist"][0] * MG for r in rowsB)
bbr3 = max(r["wrist"][1] * MG for r in rowsB)
b3_06 = max(pct(r["k+set"][1], dk[1], 0.6) for r in rowsB)
w2 = S["omega"][0]
A2 = max((r["k+set"][0] + d["k2"] / 0.6) * MG for r in rowsA)
A3 = max((r["k+set"][1] + d["ku"] / 0.6) * MG for r in rowsA)
rpm = lambda w, n: w * n * 60 / (2 * math.pi)
# B안 감속비별 필요 모터 토크(정지 0.6 s, 70% 규칙): Tm ≥ 설계/(0.7·N·η)
ple = [("PLE60 2단 i=20", 20, 44, 70, 88, 0.87), ("PLE60 2단 i=32", 32, 44, 70, 88, 0.87), ("PLE60 2단 i=40", 40, 40, 64, 80, 0.87),
       ("PLE60 3단 i=80", 80, 44, 70, 88, 0.51), ("PLE60 3단 i=100", 100, 44, 70, 88, 0.51)]
ple_rows = ""
for nm, n, tn, tm, ts, eta in ple:
    tmot = b06 / (0.7 * n * eta)
    hold = min(2.0 * n * eta, tm)
    ple_rows += (f"<tr><td>{nm}</td><td>{tn} / {tm} / {ts}</td><td class='{cls(100*b06/(0.7*tn))}'>{100*b06/(0.7*tn):.0f}%</td>"
                 f"<td class='{cls(100*b06/(0.7*tm))}'>{100*b06/(0.7*tm):.0f}%</td><td>{rpm(w2, n):.0f}</td><td>{tmot:.2f} (η {eta:.2f} 최저값)</td>"
                 f"<td class='{cls(100*bbr2/(0.7*hold))}'>{100*bbr2/(0.7*hold):.0f}%</td></tr>")

html = open("report_template.html", encoding="utf8").read()
for k, v in dict(A_K=a_rows(M["rows"], "k"), A_KS=a_rows(M["rows"], "k+set"), B_K=b_rows(S["rows"], "k"), B_KS=b_rows(S["rows"], "k+set"),
                 WORST_A=f"{worstA:.0f}", WORST_AB=f"{worstAb:.0f}", B06=f"{b06:.1f}", B10=f"{b10:.1f}", B06N=f"{b06/0.7:.1f}", B10N=f"{b10/0.7:.1f}",
                 BBR2=f"{bbr2:.1f}", BBR2N=f"{bbr2/0.7:.1f}", BBR3=f"{bbr3:.1f}", B3_06=f"{b3_06:.0f}", PLE=ple_rows,
                 A2=f"{A2:.1f}", A3=f"{A3:.1f}", A2T=f"{A2/(0.7*20*0.94):.2f}", A3T=f"{A3/(0.7*20*0.94):.2f}",
                 A2R=f"{rpm(d['w2'], 20):.0f}", A3R=f"{rpm(d['wu'], 20):.0f}",
                 ZA=f"{Z['a']*1e3:.1f}", ZPHI=f"{math.degrees(Z['phi']):.1f}", ZB=f"{Z['b']*1e3:.1f}", ZC0=f"{Z['c0']*1e3:.1f}",
                 ZDP=f"{Z['d_path'][0]*1e3:.1f}~{Z['d_path'][1]*1e3:.1f}", ZDPP=f"{100*Z['d_path'][1]/Z['dmax']:.0f}",
                 ZDB=f"{Z['d_box'][1]*1e3:.1f}", ZDBP=f"{100*Z['d_box'][1]/Z['dmax']:.0f}", ZAB=f"{Z['AB_min']*1e3:.1f}", ZF=f"{Z['F_max']:.0f}", ZRES=f"{Z['res']:.2f}",
                 GA=f"{G['p'][0]*1e3:.1f}", GPHI=f"{math.degrees(G['p'][1]):.1f}", GB=f"{G['p'][2]*1e3:.1f}", GF1=f"{G['p'][3]:.0f}", GRES=f"{G['res']:.2f}",
                 DK2=f"{d['k2']:.2f}", DKU=f"{d['ku']:.2f}", I2=f"{d['I2']:.2f}", IU=f"{d['Iu']:.2f}",
                 QSW=f"{max(pct(r['k+set'][1], QS['mixed']['dyn']['ku'], 0.6) for r in QS['mixed']['rows'] if r['kg']>0):.0f}",
                 QSWB=f"{max(r['wrist_J3'] for r in QS['mixed']['rows'] if r['kg']>0)*MG/LIM*100:.0f}",
                 ).items():
    html = html.replace("{{" + k + "}}", v)
open("report.html", "w", encoding="utf8").write(html)
print("report.html", len(html), "A worst", worstA, worstAb, "B", b06, b10, bbr2, bbr3, b3_06, "A2/A3", A2, A3)

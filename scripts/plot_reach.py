"""닿는지 확인 그림(옆에서 본 y–z). 작성 최현준.

v1(빨간 점선)·v2(청록 실선): 화면 가운데가 닿는 범위의 바깥 둘레. x = 0 면(사람 앞 가운데)의 y–z 격자점(40 mm 간격)마다 화면이 사람 쪽을 똑바로 보는 자세(위쪽 +z)로 역기구학을 풀어,
모니터 아래 40 mm(R-08)·뒷벽 30 mm·책상·팔-모니터 겹침 조건(check_reach와 같은 조건)을 지키며 닿는 점들의 볼록 껍질이다.
노란 X = 목표 5곳, 빨간 별 = v1에서 눈–화면 0.60 m에 못 닿은 곳(check_reach 결과), 청록 X 겹침 표시 = v2에서도 못 닿은 곳.
사용: uv run python scripts/plot_reach.py models/monitor_arm_v1.xml models/monitor_arm_v2.xml docs/img/reach_v1_v2.png
"""
import sys
from pathlib import Path

import mujoco
import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_reach as cr  # noqa: E402

SC = 560          # px per m
Y0, Z0 = -0.95, 0.55   # 그림 왼쪽 아래 모서리(m)
W, H = 1420, 760
FONT = "/System/Library/Fonts/AppleSDGothicNeo.ttc"


def hull(pts):
    pts = sorted(set(map(tuple, np.round(pts, 4))))
    if len(pts) < 3:
        return pts
    cross = lambda o, a, b: (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lo, up = [], []
    for p in pts:
        while len(lo) >= 2 and cross(lo[-2], lo[-1], p) <= 0:
            lo.pop()
        lo.append(p)
    for p in reversed(pts):
        while len(up) >= 2 and cross(up[-2], up[-1], p) <= 0:
            up.pop()
        up.append(p)
    return lo[:-1] + up[:-1]


def region(model_path, seed=0):
    """x = 0 면의 격자점마다 역기구학(화면이 사람 쪽을 똑바로 봄)을 풀어, 간격 조건(R-09·책상·겹침)을 지키며 닿는 점들의 볼록 껍질."""
    r = cr.Reach(model_path)
    r.set_person("sit")
    rng = np.random.default_rng(seed)
    q_last = r.m.key_qpos[r.key["sit"]][:6].copy()
    pts = []
    for y in np.arange(-0.90, 0.51, 0.04):
        for z in np.arange(0.70, 1.91, 0.04):
            tg = np.array([0.0, y, z])
            Rt = r.target_rot(tg - np.array([0, 1.0, 0]), tg)
            starts = [q_last] + [rng.uniform(r.lim[:, 0], r.lim[:, 1]) for _ in range(6)]
            for s in starts:
                q, ep, ang = r.solve(s, tg, Rt, iters=200)
                if ep < cr.POS_TOL and ang < cr.ROT_TOL:
                    c = r.clearances(q)
                    if not r.violation({k: c[k] for k in ("R-08", "R-09", "책상", "겹침")}):
                        pts.append((y, z))
                        q_last = q
                        break
    return hull(np.array(pts)), len(pts)


def main(v1, v2, out):
    h1, n1 = region(v1)
    h2, n2 = region(v2)
    print("범위 점 수", n1, n2)
    res1 = [cr.Reach(v1).check(k) for k in cr.KEYS]
    res2 = [cr.Reach(v2).check(k) for k in cr.KEYS]
    img = Image.new("RGB", (W, H), (250, 250, 250))
    dr = ImageDraw.Draw(img)
    f, fs, fb = ImageFont.truetype(FONT, 20), ImageFont.truetype(FONT, 16), ImageFont.truetype(FONT, 24)
    P = lambda y, z: (int((y - Y0) * SC) + 40, int(H - 60 - (z - Z0) * SC))
    # 눈금
    for z in np.arange(0.6, 1.79, 0.2):
        dr.line([P(Y0, z), P(Y0 + 1.9, z)], fill=(230, 230, 230))
        dr.text((6, P(Y0, z)[1] - 9), f"{z:.1f}", font=fs, fill=(120, 120, 120))
    for y in np.arange(-0.8, 0.61, 0.2):
        dr.line([P(y, Z0), P(y, 1.85)], fill=(230, 230, 230))
        dr.text((P(y, Z0)[0] - 14, H - 52), f"{y:+.1f}".replace("-0.0", "0.0").replace("+0.0", "0.0"), font=fs, fill=(120, 120, 120))
    dr.text((W // 2 - 60, H - 28), "y (m)  → 벽 쪽", font=fs, fill=(80, 80, 80))
    dr.text((6, 24), "z (m)", font=fs, fill=(80, 80, 80))
    # 뒷벽, 30 mm 선, 책상, 물건
    dr.rectangle([P(0.40, 1.85), P(0.47, Z0)], fill=(215, 210, 200))
    dr.line([P(0.40, Z0), P(0.40, 1.85)], fill=(120, 110, 100), width=3)
    dr.line([P(0.37, Z0), P(0.37, 1.85)], fill=(220, 120, 60), width=2)
    dr.text((P(0.40, 1.80)[0] + 4, P(0.4, 1.8)[1]), "뒷벽", font=f, fill=(90, 80, 70))
    dr.text((P(0.37, 1.70)[0] - 150, P(0.37, 1.7)[1]), "벽 30 mm 선", font=fs, fill=(200, 100, 40))
    dr.rectangle([P(-0.35, 0.72), P(0.35, 0.69)], fill=(184, 140, 92))
    dr.text((P(-0.33, 0.70)[0], P(-0.33, 0.69)[1] + 4), "책상", font=fs, fill=(120, 90, 60))
    for name, (y0, y1, z1) in {"머그": (0.06, 0.14, 0.84), "노트북": (-0.06, 0.16, 0.74), "스피커": (0.16, 0.24, 0.87), "키보드": (-0.215, -0.085, 0.75)}.items():
        dr.rectangle([P(y0, z1), P(y1, 0.72)], fill=(130, 130, 140), outline=(70, 70, 80))
        if name in ("머그", "스피커"):
            dr.text((P(y0, z1)[0] - 4, P(y0, z1)[1] - 20), name, font=fs, fill=(70, 70, 80))
    dr.text((P(-0.215, 0.75)[0], P(-0.215, 0.75)[1] - 20), "키보드", font=fs, fill=(70, 70, 80))
    # 닿는 범위
    def poly(h, col, dashed):
        pts = [P(y, z) for y, z in h] + [P(*h[0])]
        for a, b in zip(pts[:-1], pts[1:]):
            if not dashed:
                dr.line([a, b], fill=col, width=3)
                continue
            L = max(1.0, np.hypot(b[0] - a[0], b[1] - a[1]))
            for t in np.arange(0, L, 14):
                s, e = t / L, min(t + 8, L) / L
                dr.line([(a[0] + (b[0] - a[0]) * s, a[1] + (b[1] - a[1]) * s), (a[0] + (b[0] - a[0]) * e, a[1] + (b[1] - a[1]) * e)], fill=col, width=3)
    poly(h2, (0, 150, 150), False)
    poly(h1, (210, 40, 40), True)
    # 눈 위치(작은 점)와 목표
    r = cr.Reach(v1)
    for k, a, b in zip(cr.KEYS, res1, res2):
        eye, tg = a["eye"], a["target"]
        x, y = P(eye[1], eye[2])
        dr.ellipse([x - 4, y - 4, x + 4, y + 4], fill=(90, 90, 90))
        dr.line([P(eye[1], eye[2]), P(tg[1], tg[2])], fill=(200, 200, 200))
        cx, cy = P(tg[1], tg[2])
        dr.line([cx - 9, cy - 9, cx + 9, cy + 9], fill=(235, 190, 0), width=4)
        dr.line([cx - 9, cy + 9, cx + 9, cy - 9], fill=(235, 190, 0), width=4)
        ox, oy = {"sit": (-185, -34), "head_forward": (-30, -96), "lean": (24, 14), "recline": (-215, -22), "stand": (-70, -34)}[k]
        txt = k if b["status"] == "닿음" else f"{k}\nv1 최대 {a['dist'] - a['short']:.3f} m\nv2 최대 {b['dist'] - b['short']:.3f} m"
        if a["status"] == "닿음" and b["status"] == "닿음":
            txt = f"{k} (v1·v2 닿음)"
        bb = dr.multiline_textbbox((cx + ox, cy + oy), txt, font=fs)
        dr.rectangle([bb[0] - 3, bb[1] - 2, bb[2] + 3, bb[3] + 2], fill=(250, 250, 250), outline=(215, 215, 215))
        dr.multiline_text((cx + ox, cy + oy), txt, font=fs, fill=(60, 60, 60))
        if a["status"] != "닿음":     # v1에서 못 닿음 → 빨간 별
            pts = []
            for i in range(10):
                ang = -np.pi / 2 + i * np.pi / 5
                rad = 15 if i % 2 == 0 else 6
                pts.append((cx + rad * np.cos(ang), cy + rad * np.sin(ang)))
            dr.polygon(pts, outline=(210, 40, 40), fill=(235, 70, 60))
        if b["status"] != "닿음":     # v2에서도 못 닿음 → 청록 원 테두리
            dr.ellipse([cx - 20, cy - 20, cx + 20, cy + 20], outline=(0, 150, 150), width=3)
    # 범례
    lx, ly = 1000, 60
    dr.rectangle([lx - 6, ly - 8, lx + 400, ly + 150], fill=(255, 255, 255), outline=(200, 200, 200))
    dr.text((lx, ly), "화면 가운데 닿는 범위(옆에서)", font=f, fill=(30, 30, 30))
    dr.line([lx, ly + 40, lx + 40, ly + 40], fill=(210, 40, 40), width=3); dr.text((lx + 50, ly + 28), "v1", font=f, fill=(210, 40, 40))
    dr.line([lx + 100, ly + 40, lx + 140, ly + 40], fill=(0, 150, 150), width=3); dr.text((lx + 150, ly + 28), "v2", font=f, fill=(0, 150, 150))
    dr.line([lx, ly + 76, lx + 14, ly + 90], fill=(235, 190, 0), width=4); dr.line([lx, ly + 90, lx + 14, ly + 76], fill=(235, 190, 0), width=4)
    dr.text((lx + 24, ly + 66), "목표 5곳(눈 + 0.60 m)", font=f, fill=(60, 60, 60))
    dr.text((lx, ly + 100), "★ v1이 못 닿은 곳  ○ v2도 못 닿은 곳", font=fs, fill=(60, 60, 60))
    dr.text((lx, ly + 124), f"MuJoCo {mujoco.__version__} · 점=눈 회색선=눈→목표", font=fs, fill=(110, 110, 110))
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    img.save(out)
    print("저장", out)


if __name__ == "__main__":
    main(*sys.argv[1:4])

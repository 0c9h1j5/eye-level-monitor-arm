"""J2 혼합 보상 연구용 공통 모델(저장소 Study 재사용, 저장소 파일은 읽기만).

1안(벨트 내장) 가정: J2·J3 구동 모듈(23HS30-2804D-B200 + EG23-G20)을 J1 링크에 두고, J3는 위팔 안 1:1 벨트로
아래팔 절대각 u = q2 + q3를 돌린다. 그러면 J2 구동기 일반화 힘 = τ2 − τ3 = g(q2), J3 구동기 = τ3 = f(u).
질량 재배치(가정, 모델값 아님):
  j2_link(위팔) 2.5 kg → 2.6 kg, 무게중심 0.3549 → 0.200 m (구조 0.9@0.19 + 벨트 0.25@0.19 + 평행 막대·크랭크 0.3@0.19
      + 코일·케이지·줄·도르래 0.8@0.12 + 팔꿈치 축·베어링 0.35@0.385 = 2.6 kg@0.200 m)
  j3_link(아래팔) +0.55 kg(가스 쇼바 0.30 + 팔꿈치 평행 브래킷 0.25) @ 아래팔 0.09 m
  j1_link +3.36 kg(J3 모듈 2.06 + 브레이크 차 0.70 + 브래킷 0.60) — J2·J3 토크에는 영향 없음
"""
import sys
from pathlib import Path

import mujoco
import numpy as np

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "scripts"))
import check_torque_paths as ctp  # noqa: E402

KGS = tuple(np.round(np.arange(2.0, 7.0001, 0.25), 2))
ctp.KG = (2.0, 7.0)
MARGIN = 1.35
LIMIT = 21.0          # 0.7 × EG23-G20 허용 30 N·m (브레이크 2.0×20×0.94=37.6 → 감속기 30으로 상한)
REAL = ("zero>sit", "sit>recline", "sit>stand", "recline>stand", "recline>retreat", "retreat>sit", "retreat>stand")


def build(reloc=True):
    s = ctp.Study()
    m = s.m
    if reloc:
        b = m.body("j2_link").id
        m.body_mass[b] = 2.6
        m.body_ipos[b] = [0, 0, 0.200]
        m.body_inertia[b] = [0.045, 0.045, 0.004]
        b = m.body("j3_link").id
        m0, p0 = m.body_mass[b], m.body_ipos[b].copy()
        add, padd = 0.55, np.array([-0.026, 0, 0.09])
        m.body_mass[b] = m0 + add
        m.body_ipos[b] = (m0 * p0 + add * padd) / (m0 + add)
        m.body_inertia[b] = m.body_inertia[b] + add * np.array([(padd[2] - m.body_ipos[b][2]) ** 2] * 2 + [0.0])
        m.body_mass[m.body("j1_link").id] += 3.36
    # 모니터 몸체는 컴파일 때 sameframe=1(관성 프레임 = 몸체 프레임)이라 body_ipos만 바꾸면 무게중심 이동이 계산에 반영되지 않는다.
    # 무게중심 공차를 넣으려면 sameframe=0으로 둔다(공칭 ipos=0, iquat=1이라 공칭 결과는 같다). 2026-12-16 재검토 지적으로 고침.
    m.body_sameframe[m.body("monitor").id] = 0
    s.reloc = reloc
    return s


def samples(s, keys=REAL):
    return np.concatenate([s.samples[k] for k in keys])


def gravity(s, Q, kg, com=(0, 0, 0)):
    """구동 좌표 (q2, u) 정적 중력 토크. com = 모니터 무게중심 이동(m, 모니터 몸체 좌표)."""
    m = s.m
    b = m.body("monitor").id
    old = m.body_ipos[b].copy()
    m.body_ipos[b] = old + np.array(com)
    G = s.gravity(Q, kg)
    m.body_ipos[b] = old
    return G[:, 1] - G[:, 2], G[:, 2], G


CORNERS = [tuple(0.03 * np.array(c)) for c in np.array(np.meshgrid([-1, 1], [-1, 1], [-1, 1])).T.reshape(-1, 3)]


def basis(s, W):
    """정적 중력 토크의 선형 기저. 고정 자세에서 중력 토크는 모니터 질량 m과 m·c(무게중심 이동 c)에 선형이다.
    τ(m, c) = A + m·(U + Σ c_i·D_i).  A: 모니터 질량 거의 0, U: 1 kg 공칭, D_i: 1 kg에서 c_i=30 mm 이동의 변화/0.03."""
    eps = 1e-6
    A = arm_gravity(s, W, eps)
    G1 = arm_gravity(s, W, 1.0)
    U = (G1 - A) / (1 - eps)
    D = [(arm_gravity(s, W, 1.0, tuple(0.03 * np.eye(3)[i])) - G1) / 0.03 for i in range(3)]
    return A, U, D


def arm_gravity(s, W, kg, com=(0, 0, 0)):
    return gravity(s, W, kg, com)[2]


def static_from_basis(B, kg, com):
    A, U, D = B
    return A + kg * (U + sum(c * d for c, d in zip(com, D)))


def coords_inertia(s, Q, kg=7.0, com=(0, 0, 0)):
    """(q2, u) 좌표 관성 대각 최대: J2' = M22 − 2M23 + M33, Ju = M33 (+ 결합항 M'2u 최대)."""
    s.ct.set_payload(s.m, max(kg, 1e-6))
    mb = s.m.body("monitor").id
    old = s.m.body_ipos[mb].copy()
    s.m.body_ipos[mb] = old + np.array(com)
    M = np.zeros((s.m.nv, s.m.nv))
    a = b = c = 0.0
    for q in Q:
        s.d.qpos[:6] = q
        mujoco.mj_forward(s.m, s.d)
        mujoco.mj_fullM(s.m, s.d, M)
        a = max(a, M[1, 1] - 2 * M[1, 2] + M[2, 2])
        b = max(b, M[2, 2])
        c = max(c, abs(M[1, 2] - M[2, 2]))
    s.m.body_ipos[mb] = old
    return a, b, c


def omega_qu(s, key):
    pts = s.paths[key]
    seg = np.array([q1 - q0 for q0, q1 in zip(pts, pts[1:])])
    frac = np.abs(seg).max(1) / np.abs(seg).max(1).sum()
    T = s.t_move(key)
    return ((np.abs(seg[:, 1]) / frac).max() * 2 / T, (np.abs(seg[:, 1] + seg[:, 2]) / frac).max() * 2 / T)


def dynamic(s, keys=REAL, kg=7.0, coms=((0, 0, 0),)):
    """정지 동적 토크 계수(N·m·s): 관성 × 최고 각속도. t_stop로 나눠 쓴다. 결합항은 절댓값으로 더한 보수값.
    관성은 그 무게(kg)로 계산하고, coms를 주면 무게중심 위치별 최댓값(관성은 c에 대해 볼록이라 상자 모서리가 최대)."""
    Q = samples(s, keys)
    I2, Iu, C = np.max([coords_inertia(s, Q, kg, c) for c in coms], axis=0)
    w2, wu = np.max([omega_qu(s, k) for k in keys], axis=0)
    return {"I2": I2, "Iu": Iu, "C": C, "w2": w2, "wu": wu,
            "k2": I2 * w2 + C * wu, "ku": Iu * wu + C * w2}

"""보상기 기하 모델: (1) 위팔 영길이 코일(실제 도르래 반지름 r, 줄 감김 포함) (2) 아래팔 절대각 가스 쇼바(평행 링크 브래킷).
모두 평면 2차원. 각도는 rad, 길이는 m, 힘은 N.
"""
import numpy as np


def rot(v, t):
    c, s = np.cos(t), np.sin(t)
    return np.array([c * v[0] - s * v[1], s * v[0] + c * v[1]])


def zfl_pulley(q, a, phiA, b, r, k, c0, side=1.0):
    """위팔 영길이 코일. 위팔 좌표: O=(0,0), 위팔 축 +y. 도르래 중심 B=(0,b), 반지름 r.
    코일(다이 스프링 + 당김 케이지)은 위팔 안 y>b 쪽, 줄은 x=side·r 선으로 들어와 도르래를 감고 접점 T에서 핀 A로 나간다.
    핀 A는 J1 링크(어깨 고정)에 있고 절대 좌표 (a, 방향 phiA). 위팔이 q만큼 돌면 위팔 좌표에서 A = rot(A_abs, -q).
    반환: 위팔에 걸리는 보상 토크(+는 q를 늘리는 방향), 스프링 처짐 δ, |TA|(핀–도르래 간섭 확인용 |AB|)."""
    q = np.atleast_1d(q)
    tau, dl, AB = [], [], []
    A_abs = a * np.array([-np.sin(phiA), np.cos(phiA)])
    for qq in q:
        A = rot(A_abs, -qq)
        d = A - np.array([0.0, b])
        D = np.hypot(*d)
        AB.append(D)
        if D <= r:
            tau.append(np.nan); dl.append(np.nan); continue
        # 접점: 원 위 각 θ에서 접선이 A를 지나는 두 점
        base = np.arctan2(d[1], d[0]); off = np.arccos(r / D)
        best = None
        th_in = 0.0 if side > 0 else np.pi
        for th in (base + off, base - off):
            T = np.array([r * np.cos(th), b + r * np.sin(th)])
            # 들어오는 줄은 +y에서 -y 방향으로 x=side·r. side>0이면 시계 방향(θ 감소)으로 감긴다
            tdir = np.array([np.sin(th), -np.cos(th)]) * side
            u = (A - T) / np.hypot(*(A - T))
            if np.dot(tdir, u) > 0.999:
                wrap = ((th_in - th) * side) % (2 * np.pi)
                best = (T, u, wrap)
        T, u, wrap = best
        delta = np.hypot(*(A - T)) + r * wrap + c0
        F = k * max(delta, 0.0)
        tz = T[0] * u[1] - T[1] * u[0]          # (T × u)_z, 위팔 좌표 = 절대 좌표(회전 불변)
        tau.append(F * tz); dl.append(delta)
    return np.array(tau), np.array(dl), np.array(AB)


def gas(u, a, phiA, b, F1, X, S, Lext):
    """아래팔 절대각 가스 쇼바. 팔꿈치 축 O. 평행 링크로 절대 방향이 고정된 브래킷 핀 A=(a, 방향 phiA),
    아래팔 핀 B는 아래팔 축(+y가 u=0) 위 b. 압축형: 힘이 A–B를 벌린다. F = F1(1+(X−1)·x/S), x = Lext − L(압축량).
    반환: 아래팔 토크(+는 u를 늘리는 방향), 길이 L, 압축량 x, γ(축에서 두 핀 사이 각, rad)."""
    u = np.atleast_1d(u)
    A = a * np.array([-np.sin(phiA), np.cos(phiA)])
    Bx, By = -b * np.sin(u), b * np.cos(u)
    dx, dy = Bx - A[0], By - A[1]
    L = np.hypot(dx, dy)
    x = Lext - L
    F = F1 * (1 + (X - 1) * x / S)
    tau = F * (Bx * dy - By * dx) / L        # B × (F·dir(A→B))
    gam = np.abs((np.arctan2(By, Bx) - np.arctan2(A[1], A[0]) + np.pi) % (2 * np.pi) - np.pi)
    return tau, L, x, gam

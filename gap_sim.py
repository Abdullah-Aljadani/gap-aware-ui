import json
import numpy as np

RNG = np.random.default_rng(2026)
N = 20000
T_HO = 0.050
T_REEST = 0.050 + 2 * 0.100 + 0.160 + 0.010 + 0.029
T_RESUME = T_REEST
T_SETUP = 0.800
T311 = 3.0
RETENTION = 600.0
V_MEAN, V_SD = 120.0, 10.0
SPEED_JITTER = 0.05
P_STOP = 0.03
STOP_MIN, STOP_MAX = 30.0, 300.0
P_MAP = 0.90
P_ADM = 0.95
DELTA = 0.15
MARGIN = 10.0
MEASURABLE_KM = 0.3
P_PREP_SHORT = 0.8
R_VIDEO, R_LINK, B0 = 5.0, 50.0, 15.0
GUARD, MIN_START = 4.0, 10.0


def crossing(L, n=N, p_map=P_MAP, margin=MARGIN, t311=T311, p_stop=P_STOP, delta=DELTA, v_mean=V_MEAN):
    v_est = np.clip(RNG.normal(v_mean, V_SD, n), v_mean * 2 / 3, v_mean * 4 / 3)
    v_act = v_est * (1 + RNG.normal(0, SPEED_JITTER, n))
    t_gap = L / v_act * 3600.0
    stop = RNG.random(n) < p_stop
    t_gap = t_gap + stop * RNG.uniform(STOP_MIN, STOP_MAX, n)
    a_ok = t_gap <= t311
    a_rec = np.where(a_ok, T_REEST, T_SETUP)
    a_drop = ~a_ok
    prepared = (L <= MEASURABLE_KM) & (RNG.random(n) < P_PREP_SHORT)
    b_rec = np.where(a_ok & prepared, T_HO, np.where(a_ok, T_REEST, T_SETUP))
    c_ok = t_gap <= RETENTION
    c_rec = np.where(c_ok, T_RESUME, T_SETUP)
    t_res = L / (v_est * (1 - delta)) * 3600.0 + margin
    map_ok = RNG.random(n) < p_map
    adm_ok = RNG.random(n) < P_ADM
    fast = map_ok & adm_ok & (t_gap <= t_res)
    d_rec = np.where(fast, T_HO, np.where(c_ok, T_RESUME, T_SETUP))
    held = np.where(adm_ok, np.where(fast, np.minimum(t_gap, t_res), t_res), 0.0)
    b_pro = np.maximum(B0, t_res + T_HO)
    fill_time = (b_pro - B0) * R_VIDEO / (R_LINK - R_VIDEO)
    start_time = np.maximum(fill_time + GUARD, MIN_START)
    stall_a = np.maximum(0, t_gap + a_rec - B0)
    stall_c = np.maximum(0, t_gap + c_rec - B0)
    stall_d = np.maximum(0, t_gap + d_rec - b_pro)
    return dict(
        rec_A=a_rec.mean(), rec_B=b_rec.mean(), rec_C=c_rec.mean(), rec_D=d_rec.mean(),
        drop_A=a_drop.mean(), drop_C=(~c_ok).mean(), drop_D=(~c_ok).mean(),
        fast_D=fast.mean(), held_D=held.mean(),
        stallp_A=(stall_a > 1).mean(), stallp_C=(stall_c > 1).mean(), stallp_D=(stall_d > 1).mean(),
        med_t_gap=float(np.median(t_gap)),
        prebuf_MB=((b_pro - B0) * R_VIDEO / 8).mean(), fill_s=fill_time.mean(),
        start_s=start_time.mean(), start_m=(start_time * v_est / 3.6).mean(),
    )


if __name__ == "__main__":
    out = {"sweep_L": [], "sweep_map": [], "sweep_margin": [], "sweep_delta": []}
    for L in [0.1, 0.2, 0.3, 0.5, 0.75, 1.0, 1.5, 2.0, 3.0, 4.0, 5.0]:
        r = crossing(L)
        r["L"] = L
        r["drop_A_t311_30"] = crossing(L, t311=30.0)["drop_A"]
        out["sweep_L"].append(r)
    for p in [0.5, 0.6, 0.7, 0.8, 0.9, 0.95, 1.0]:
        out["sweep_map"].append(dict(p_map=p, fast_D=crossing(1.0, p_map=p)["fast_D"]))
    for m in [0, 5, 10, 20, 30, 60, 120]:
        r = crossing(1.0, margin=m)
        out["sweep_margin"].append(dict(margin=m, fast_D=r["fast_D"], held_D=r["held_D"]))
    for d in [0.0, 0.05, 0.10, 0.15, 0.20, 0.30]:
        out["sweep_delta"].append(dict(delta=d, fast_D=crossing(1.0, margin=0.0, delta=d)["fast_D"]))
    with open("results.json", "w") as f:
        json.dump(out, f, indent=1)

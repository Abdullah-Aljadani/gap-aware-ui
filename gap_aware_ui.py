"""Gap-Aware Handover: user interface for the simulation code.

Every number in the UI comes from crossing() in gap_sim.py (Appendix C of the paper).

Two ways to use it:
  1. On your computer (VS Code):   pip install numpy
                                   python gap_aware_ui.py
     A local server starts and the UI opens in your browser. Each slider move calls the
     functions below on your own Python, and the terminal prints every run.
  2. In the online simulator, the page loads this file and gap_sim.py into Python in the
     browser (Pyodide) and calls the same functions.
"""
import json

import numpy as np

import gap_sim as g

SEED = 2026
GAPS = [round(0.1 + 0.2 * i, 1) for i in range(25)] + [5.0]   # 0.1 ... 4.9, 5.0 km


def _fresh(seed=SEED):
    """Restart the random generator, so the same settings always give the same numbers."""
    g.RNG = np.random.default_rng(seed)


def _pick(r):
    """Keep the three schemes shown in the UI: A today (3GPP), C retention only, D Gap-Aware."""
    return {
        "loss": [float(r["drop_A"]), float(r["drop_C"]), float(r["drop_D"])],
        "delay": [float(r["rec_A"]), float(r["rec_C"]), float(r["rec_D"])],
        "stall": [float(r["stallp_A"]), float(r["stallp_C"]), float(r["stallp_D"])],
        "fast": float(r["fast_D"]),
        "held": float(r["held_D"]),
        "prebuf_MB": float(r["prebuf_MB"]),
        "fill_s": float(r["fill_s"]),
        "med_t_gap": float(r["med_t_gap"]),
    }


def run(L, v=120.0, t311=3.0, p_map=0.9):
    """One setting: gap length L (km), speed v (km/h), timer T311 (s), map accuracy p_map."""
    _fresh()
    return _pick(g.crossing(L, p_map=p_map, t311=t311, v_mean=v))


def curve(v=120.0, t311=3.0, p_map=0.9):
    """The same run for every gap length from 0.1 to 5 km (the chart in the UI)."""
    out = []
    for L in GAPS:
        _fresh()
        out.append(dict(L=L, **_pick(g.crossing(L, p_map=p_map, t311=t311, v_mean=v))))
    return out


def table1():
    """Table 1 of the paper, exactly: same seed and same call order as gap_sim.py's main."""
    _fresh()
    for L in [0.1, 0.2, 0.3, 0.5, 0.75]:
        g.crossing(L)
        g.crossing(L, t311=30.0)
    r = g.crossing(1.0)
    return {k: float(v) for k, v in r.items()}


def equations(L, v=120.0, t311=3.0, p_map=0.9, d_ab=10.0, r_a=4.5, r_b=4.5, gap_start=85.0, position=84.7):
    """The seven equations of the paper with these settings, at the average speed (no randomness).

    (0) GapLength   = d_AB - R_A - R_B                         Section 3.1 (course chapter)
    (1) GapTime     = GapLength / Speed
    (2) ReturnDelay = HandoverTime | ReconnectTime | ResumeTime | SetupTime
    (3) ReserveTime = GapLength / (Speed * (1 - SpeedMargin)) + ExtraMargin
    (4) FastChance  = MapAccuracy * AcceptChance * P(GapTime <= ReserveTime)
    (5) VideoBuffer = VideoRate * ReserveTime
        FillTime    = (VideoBuffer - NormalBuffer) / (LinkRate - VideoRate)
    (6) start when TimeToGap <= StartTime
        TimeToGap   = (GapStart - Position) / Speed
        StartTime   = max(FillTime + GuardTime, 10 s)
    """
    gap_length = max(0.0, d_ab - r_a - r_b)                                 # (0)
    gap_time = L / v * 3600.0                                               # (1) seconds
    delay_today = g.T_REEST if gap_time <= t311 else g.T_SETUP              # (2)
    reserve = L / (v * (1 - g.DELTA)) * 3600.0 + g.MARGIN                    # (3) seconds
    spare = reserve - gap_time            # a stop longer than this arrives too late
    late = min(1.0, max(0.0, (g.STOP_MAX - max(spare, g.STOP_MIN)) / (g.STOP_MAX - g.STOP_MIN)))
    in_time = 1.0 - g.P_STOP * late
    fast = p_map * g.P_ADM * in_time                                        # (4)
    buffer_mb = g.R_VIDEO * reserve                                         # (5) megabits
    normal_mb = g.R_VIDEO * g.B0
    fill = max(0.0, buffer_mb - normal_mb) / (g.R_LINK - g.R_VIDEO)
    start = max(fill + g.GUARD, g.MIN_START)                                # (6) right side
    time_to_gap = (gap_start - position) / v * 3600.0                      # (6) left side
    return {
        "d_ab": d_ab, "r_a": r_a, "r_b": r_b, "gap_length": gap_length,
        "L": L, "v": v, "t311": t311, "gap_time": gap_time,
        "handover": g.T_HO, "reconnect": g.T_REEST, "resume": g.T_RESUME, "setup": g.T_SETUP,
        "session_today": gap_time <= t311, "delay_today": delay_today,
        "speed_margin": g.DELTA, "extra_margin": g.MARGIN, "reserve": reserve,
        "p_map": p_map, "p_adm": g.P_ADM, "in_time": in_time, "fast": fast,
        "video_rate": g.R_VIDEO, "link_rate": g.R_LINK, "normal_s": g.B0,
        "buffer_mb": buffer_mb, "buffer_MB": buffer_mb / 8, "normal_mb": normal_mb, "fill": fill,
        "guard": g.GUARD, "min_start": g.MIN_START, "start": start, "start_m": start * v / 3.6,
        "gap_start": gap_start, "position": position, "time_to_gap": time_to_gap,
        "starts_now": 0 <= time_to_gap <= start,
        "stall_today": gap_time + delay_today > g.B0,
        "stall_gap_aware": gap_time + g.T_HO > reserve,
    }


# ---------------------------------------------------------------- local server
def _serve(port=8000):
    import http.server
    import pathlib
    import urllib.parse
    import webbrowser

    import sys
    import threading

    here = pathlib.Path(__file__).resolve().parent
    lock = threading.Lock()
    calc = threading.Lock()   # one simulation at a time: they share gap_sim.RNG

    def log(line):
        with lock:
            sys.stdout.write(line + "\n")
            sys.stdout.flush()

    def num(q, k, d):
        return float(q[k][0]) if k in q else d

    class Handler(http.server.BaseHTTPRequestHandler):
        def send(self, body, ctype):
            data = body.encode("utf-8") if isinstance(body, str) else body
            self.send_response(200)
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Length", str(len(data)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(data)

        def do_GET(self):
            u = urllib.parse.urlparse(self.path)
            q = urllib.parse.parse_qs(u.query)
            L, v = num(q, "L", 1.0), num(q, "v", 120.0)
            t311, p_map = num(q, "t311", 3.0), num(q, "p_map", 0.9)
            if u.path in ("/", "/index.html"):
                return self.send((here / "index.html").read_bytes(), "text/html; charset=utf-8")
            if u.path == "/api/run":
                with calc:
                    r = run(L, v, t311, p_map)
                log(f"  run    L={L:.1f} km  v={v:.0f} km/h  T311={t311:g} s  map={p_map:.0%}"
                      f"  ->  lost: today {r['loss'][0]:.0%}, Gap-Aware {r['loss'][2]:.0%}"
                      f" | delay: {r['delay'][0]:.2f} s -> {r['delay'][2]:.2f} s"
                      f" | stalls: {r['stall'][0]:.0%} -> {r['stall'][2]:.1%}")
                return self.send(json.dumps(r), "application/json")
            if u.path == "/api/eq":
                e = equations(L, v, t311, p_map, num(q, "d_ab", 10.0), num(q, "r_a", 4.5), num(q, "r_b", 4.5),
                              num(q, "gap_start", 85.0), num(q, "position", 84.7))
                log(f"  eq     L={L:.1f} km  v={v:.0f} km/h  ->  GapTime {e['gap_time']:.1f} s,"
                    f" ReserveTime {e['reserve']:.1f} s, FastChance {e['fast']:.1%},"
                    f" VideoBuffer {e['buffer_MB']:.1f} MB filled in {e['fill']:.1f} s,"
                    f" StartTime {e['start']:.1f} s ({e['start_m']:.0f} m before the gap)")
                return self.send(json.dumps(e), "application/json")
            if u.path == "/api/curve":
                log(f"  curve  v={v:.0f} km/h  T311={t311:g} s  map={p_map:.0%}  ({len(GAPS)} gap lengths)")
                with calc:
                    c = curve(v, t311, p_map)
                return self.send(json.dumps(c), "application/json")
            if u.path == "/api/table1":
                log("  table1 (paper, seed 2026)")
                with calc:
                    t = table1()
                return self.send(json.dumps(t), "application/json")
            if u.path == "/api/source":
                f = q.get("f", ["gap_sim.py"])[0]
                if f in ("gap_sim.py", "gap_aware_ui.py"):
                    return self.send((here / f).read_text(encoding="utf-8"), "text/plain; charset=utf-8")
            self.send_error(404)

        def log_message(self, *args):
            pass

    for p in range(port, port + 20):
        try:
            server = http.server.ThreadingHTTPServer(("127.0.0.1", p), Handler)
            break
        except OSError:
            continue
    else:
        raise SystemExit("No free port between 8000 and 8019.")
    url = f"http://127.0.0.1:{server.server_address[1]}/"
    print(f"Gap-Aware Handover UI running at {url}")
    print("Every number in the page is computed below by gap_sim.py. Press Ctrl+C to stop.\n")
    webbrowser.open(url)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopped.")


if __name__ == "__main__":
    _serve()

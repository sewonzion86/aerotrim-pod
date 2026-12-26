import argparse

import numpy as np

from vanes import torque_per_degree

INERTIA, MAX_ANGLE, MAX_RATE = 0.25, 30.0, 3.0


def simulate(per_degree=0.11e-6, start=12.0, speed=0.004, damping=0.8, duration=3600.0, dt=0.25, inertia=INERTIA, torque=None, disturbance=0.0):
    kp, kd = inertia * speed ** 2, 2 * damping * inertia * speed
    n = int(round(duration / dt)) + 1
    t = np.arange(n) * dt
    angle, rate, vane, moment = (np.zeros(n) for _ in range(4))
    angle[0] = np.radians(start)
    torque = torque or (lambda v: per_degree * v)
    for k in range(n):
        moment[k] = torque(vane[k])
        if k == n - 1:
            break
        wanted = np.clip((-kp * angle[k] - kd * rate[k]) / per_degree, -MAX_ANGLE, MAX_ANGLE)
        vane[k + 1] = vane[k] + np.clip(wanted - vane[k], -MAX_RATE * dt, MAX_RATE * dt)
        rate[k + 1] = rate[k] + (moment[k] + disturbance) / inertia * dt
        angle[k + 1] = angle[k] + rate[k + 1] * dt
    return {"time": t, "angle": np.degrees(angle), "rate": np.degrees(rate), "vane": vane, "torque": moment}


def settling_time(r, band=0.5, slow=0.02):
    outside = np.where((abs(r["angle"]) > band) | (abs(r["rate"]) > slow))[0]
    return 0.0 if len(outside) == 0 else r["time"][outside[-1] + 1] if outside[-1] + 1 < len(r["time"]) else float("nan")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--start", type=float, default=12.0)
    args = parser.parse_args()
    print("case                           per degree      settled after    largest vane angle")
    for name, k in [("first model", 0.11e-6)] + [(f"{h} km, calculated", torque_per_degree(h)) for h in (200, 250, 300, 350, 400)]:
        r = simulate(k, args.start, duration=6 * 3600.0)
        print(f"{name:26s}{1e6 * k:9.4f} uN m{settling_time(r) / 60:14.0f} min{abs(r['vane']).max():16.1f} deg")

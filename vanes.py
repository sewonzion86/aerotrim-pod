import math

import numpy as np

TABLE = np.array([
    [150, 2.076e-9, 634.4, 24.10],
    [200, 2.541e-10, 854.6, 21.30],
    [250, 6.073e-11, 941.3, 19.19],
    [300, 1.916e-11, 976.0, 17.73],
    [350, 7.014e-12, 990.1, 16.64],
    [400, 2.803e-12, 995.8, 15.98],
    [450, 1.184e-12, 998.2, 15.25],
    [500, 5.215e-13, 999.2, 14.33],
])
EARTH, MU = 6371.0, 3.986004e14
VANE_AREA = 0.070 * 0.090
ARM = 0.093


def air(altitude):
    h = TABLE[:, 0]
    return math.exp(np.interp(altitude, h, np.log(TABLE[:, 1]))), float(np.interp(altitude, h, TABLE[:, 2])), float(np.interp(altitude, h, TABLE[:, 3]))


def orbit_speed(altitude):
    return math.sqrt(MU / ((EARTH + altitude) * 1000))


def side(towards, along, s, wall_ratio, accommodation):
    x = s * towards
    gauss, back = math.exp(-x * x), 1 + math.erf(x)
    a = accommodation
    normal = (((2 - a) / math.sqrt(math.pi) * x + a / 2 * math.sqrt(wall_ratio)) * gauss + ((2 - a) * (0.5 + x * x) + a / 2 * math.sqrt(math.pi * wall_ratio) * x) * back) / s ** 2
    shear = a * along / (s * math.sqrt(math.pi)) * (gauss + math.sqrt(math.pi) * x * back)
    return normal, shear


def plate(angle, altitude=300.0, wall=300.0, accommodation=1.0):
    _, temperature, molar = air(altitude)
    s = orbit_speed(altitude) / math.sqrt(2 * 8314.46 / molar * temperature)
    up, flat = math.sin(math.radians(angle)), math.cos(math.radians(angle))
    front, back = (side(k * up, flat, s, wall / temperature, accommodation) for k in (1, -1))
    normal, shear = front[0] - back[0], front[1] + back[1]
    return normal * up + shear * flat, normal * flat - shear * up


def yaw_torque(angle, altitude=300.0, area=VANE_AREA, arm=ARM, **surface):
    density = air(altitude)[0]
    pressure = density * orbit_speed(altitude) ** 2 / 2
    change = plate(abs(angle), altitude, **surface)[0] - plate(0.0, altitude, **surface)[0]
    return math.copysign(pressure * area * arm * change, angle)


def torque_per_degree(altitude=300.0, angle=15.0, **vane):
    return yaw_torque(angle, altitude, **vane) / angle


def altitude_for(torque, low=150.0, high=500.0):
    for _ in range(60):
        middle = (low + high) / 2
        low, high = (middle, high) if torque_per_degree(middle) > torque else (low, middle)
    return middle


def height_lost_per_day(altitude=300.0, mass=10.0, frontal_area=0.02, drag=2.2):
    speed, radius = orbit_speed(altitude), (EARTH + altitude) * 1000
    return air(altitude)[0] * speed * radius * drag * frontal_area / mass * 86400


if __name__ == "__main__":
    print("altitude   torque of one vane at 15 deg   per degree    height lost per day (10 kg, 0.02 m2)")
    for h in (200, 250, 300, 350, 400, 500):
        print(f"{h:5d} km{1e6 * yaw_torque(15.0, h):18.3f} uN m{1e6 * torque_per_degree(h):19.4f}{height_lost_per_day(h):20,.0f} m")
    print(f"0.11 uN m per degree belongs to an altitude of {altitude_for(0.11e-6):.0f} km")

# AeroTrim pod: steering a small satellite with thin air

[![tests](https://github.com/sewonzion86/aerotrim-pod/actions/workflows/tests.yml/badge.svg)](https://github.com/sewonzion86/aerotrim-pod/actions/workflows/tests.yml) [![matlab](https://github.com/sewonzion86/aerotrim-pod/actions/workflows/matlab.yml/badge.svg)](https://github.com/sewonzion86/aerotrim-pod/actions/workflows/matlab.yml)

A satellite in a low orbit still meets a little air. The AeroTrim pod uses it like a ship uses its rudder: four small vanes on a plate turn into the thin wind, and the push turns the satellite. No gas is used up and no wheel has to spin. This is a concept study with a CAD model, a controller and a check of the idea against the physics of thin air.

![The pod with four vanes, actuators and electronics](images/pod.png)

## What came out

| Question | Answer |
|---|---|
| Size of each vane | 70 × 90 mm |
| Torque of one vane per degree at 300 km | 0.009 µN m |
| Torque assumed in my first model | 0.11 µN m per degree, 13 times more |
| Altitude at which the first model would be right | 204 km, where a 10 kg satellite falls 4.4 km per day |
| Time to turn by 12° and hold within half a degree, at 300 km | 16 minutes |
| The same at 400 km | 60 minutes, with the vanes at their limit most of the time |

The pod works best between about 250 and 300 km. Lower down the satellite falls too fast, higher up the air is too thin.

![Torque per degree and height lost per day against altitude](images/altitude.png)

![Pointing error and vane angle at three altitudes](images/response.png)

## What has to change in the CAD

1. **The hinge pins point the wrong way.** They stand upright, so a vane would turn flat in its own plane and never catch the wind. The pins of the left and right vanes must point sideways, away from the satellite.
2. **Two actuators cut through their vanes.** The boxes on the left and right share 1,320 mm³ with the vanes. `check_cad.py` finds such overlaps in any STEP file.
3. **The front and rear vanes add nothing to this turn.** They sit on the centre line. They can only tilt the satellite up and down, and only weakly, because such thin air gives almost no lift.

## Run it

```
pip install -r requirements.txt
python vanes.py
python control.py --start 12
python make_charts.py
python -m pytest
```

`check_cad.py` also needs `pip install gmsh`.

## Files

| File | What it does |
|---|---|
| `vanes.py` | Drag and lift of a flat vane in very thin air, torque, and height lost per day |
| `control.py` | Turns the satellite with a simple controller, with limits on vane angle and speed |
| `check_cad.py` | Lists the parts of a STEP file that cut into each other |
| `matlab/aerotrim_response.m` | My first model in MATLAB, with the assumed torque |
| `test_pod.py` | 8 tests against exact formulas, and Python against MATLAB |
| `cad/aerotrim-pod.step` | The assembly with 22 named parts |

GitHub runs the MATLAB file and checks that the Python version gives the same flight.

## Limits

- The air is the U.S. Standard Atmosphere of 1976. The real density changes several times over with the activity of the Sun.
- Air molecules are assumed to leave the vane in all directions, at the temperature of the vane (300 K).
- At 300 km one vane gives at most 0.3 µN m. A weak magnet in the satellite's own electronics (0.01 A m²) can push just as hard, so a real satellite needs magnetic coils as well.
- The mass of 10 kg and the moment of inertia of 0.25 kg m² are assumptions. Nothing has been built or tested.

Sewon Zion S, B.E. Aeronautical Engineering. More projects: [github.com/sewonzion86](https://github.com/sewonzion86)

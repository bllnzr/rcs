<div align="center">

# Regenerative Clutch System (RCS)

**Keeps the engine in its optimum efficiency zone under all driving loads, while minimising powertrain parasitic drag in a compact design. Simulink models, simulation results and an interactive 3D demonstrator, published by one of its named inventors.**

[![Patent](https://img.shields.io/badge/Indian%20Patent-No.%20602752-FF9933)](#patent)
[![MATLAB](https://img.shields.io/badge/MATLAB%20%2F%20Simulink-R2018a%2B-0076A8)](#simulink-models)
[![3D demo](https://img.shields.io/badge/3D%20demo-Unity%20%C2%B7%20Windows-000000?logo=unity)](demo/README.md)

<img src="docs/media/rcs-3d-demo.gif" width="100%" alt="Interactive 3D demonstrator of the regenerative clutch cycling through engine, EV, coast and regenerative-braking modes">

<sub>Interactive 3D demonstrator at 7× speed: power flow through the regenerative clutch in each driving mode. <a href="docs/media/rcs-3d-demo.mp4">Full-length video</a> (2 min 20 s).</sub>

</div>

---

## The idea

An engine is efficient only in a narrow band of speed and load, but driving demands constantly change: pulling away, cruising, climbing, coasting, braking. In a conventional drivetrain the engine is forced to follow those changes, so it spends much of its time **outside its efficiency zone**. The clutch, gearbox and their losses add **parasitic drag** on top.

The RCS was invented to break that link, with three design goals:

| Goal | How the RCS meets it |
|---|---|
| **Engine always in its optimum efficiency zone** | The clutch absorbs the difference between what the engine delivers and what the wheels need, so the engine can hold its best operating point under any driving load. Surplus power is stored as electricity; shortfalls are made up electrically. |
| **Minimal parasitic drag** | Torque is transmitted electromagnetically instead of through friction, and the engine is decoupled and stopped when it isn't needed (coasting, regenerative braking, EV mode). |
| **Compact design** | One electromagnetic unit in the clutch position does the job of clutch, generator, regenerative brake and traction motor. |

### How it does it

In a conventional car, every time the clutch slips (moving off, changing gear, creeping in traffic) the speed difference between engine and gearbox is ground away as **heat** in the friction plates. Braking wastes even more energy, in the brake discs.

The **Regenerative Clutch System** replaces friction with an **electromagnetic coupling**. A winding turns with the engine's crankshaft; a casing turns with the transmission. Drawing current from the winding creates an opposing field, and that field transmits torque to the casing. So the clutch still couples engine to wheels, but **the slip power becomes electrical energy** that charges a battery. The same hardware also provides regenerative braking and an electric drive mode for an otherwise conventional powertrain.

```mermaid
flowchart LR
    ENG[Engine<br/>crankshaft] --- W((Winding))
    W <-. electromagnetic<br/>torque T .-> C((Casing))
    C --- GB[Transmission] --- WH[Wheels]
    W <== current ==> B[(Battery)]
```

| Mode | What the RCS does |
|---|---|
| **Engage / pull away** | Current is drawn from the winding; the opposing field applies torque *T* on the casing. Whatever torque can't yet overcome vehicle inertia and resistive forces is sent to the **battery** rather than lost as heat. |
| **Coast** | A very small current is drawn, so the casing exerts just enough torque on the winding to keep the crank turning at idle. |
| **Regenerative braking** | The winding is mechanically locked and current is drawn, creating a resistive torque on the casing that slows the car and charges the battery. The engine is stopped. |
| **EV mode** | The engine switches off; crankshaft and winding are locked, and current flows back from the battery to **drive** the wheels electrically. |

See [docs/how-it-works.md](docs/how-it-works.md) for the power flow in each mode.

---

## What's in this repository

| | |
|---|---|
| [`models/`](models/) | Simulink vehicle models: the MathWorks baseline plus two RCS variants |
| [`results/`](results/) | Charts from the RCS simulations (PNG and the original PDFs) |
| [`demo/`](demo/README.md) | The interactive 3D demonstrator: download, controls, modes |
| [`tools/slx_inspect.py`](tools/slx_inspect.py) | Read the models' logic and wiring **without MATLAB** |
| [`tests/`](tests/) | CI checks that the models are intact and the documented logic matches |

---

## Simulink models

The RCS is modelled on top of the conventional-vehicle model from MathWorks' *Vehicle Modeling* series (glider dynamics, engine, driveline). The upstream release is committed **unchanged** first, so every RCS modification is visible as a diff.

| Model (`models/VehicleModeling4p0/1_Simulink/Conventional/`) | Purpose |
|---|---|
| `ConventionalVehicle.slx` | Unmodified MathWorks baseline: driver follows a drive cycle |
| **`ConventionalVehicle_RCS.slx`** | **RCS v2, closed loop.** The drive-cycle driver is replaced by a hysteresis controller that alternates full acceleration with a regenerative phase |
| `ConventionalVehicle_RCS_v1.slx` | RCS v1, constant-load study: fixed 30 % accelerator and a constant brake load, extra driveline loss path, controller prototype not yet connected |

### The RCS controller (v2)

A MATLAB Function block with memory feedback, driven by vehicle speed:

```matlab
function [y0, y1] = fcn(u, y2, y3)   % u = vehicle speed [mph]
y0 = y2;  y1 = y3;                   % hold previous command (memory)
if (u < 1)                           % stopped: pull away
    y0 = 100;  y1 = 0;               %   accelerator 100 %, no braking
end
if (u > 60)                          % reached 60 mph: regenerate
    y0 = 0;    y1 = -50;             %   accelerator 0 %, brake force -50 N
end
```

`y0` drives the engine's accelerator-pedal input and `y1` the driveline's brake-force input. The vehicle therefore cycles 0 → 60 mph under full power, then decelerates under regenerative load, which repeatedly exercises both the energy-recovering engagement and the regenerative-braking phases. Two smaller changes support it: an extra engine output for logging, and a `tanh` lookup in the engine torque limiter for smooth saturation.

### Running the models

Requires MATLAB, Simulink and Stateflow, **R2018a or later**. (The Powertrain Blockset models in `2_PowertrainBlockset/` also need Powertrain Blockset and Aerospace Blockset.)

```matlab
cd models/VehicleModeling4p0/1_Simulink/Conventional
open_system('ConventionalVehicle_RCS')
sim('ConventionalVehicle_RCS')
```

Open models from their own folder. Each model's `PostLoadFcn` adds `ImagesConventional/` and the parent `1_Simulink/` folder (which holds the glider library) to the path, using a Windows-style relative path. On macOS or Linux, run `addpath('..')` first if the glider library isn't found.

### Inspecting without MATLAB

```bash
python tools/slx_inspect.py functions models/.../ConventionalVehicle_RCS.slx    # controller code
python tools/slx_inspect.py wiring    models/.../ConventionalVehicle_RCS.slx    # signal connections
python tools/slx_inspect.py diff      models/.../ConventionalVehicle.slx \
                                      models/.../ConventionalVehicle_RCS.slx    # what RCS added
```

---

## Results

Charts summarising the RCS simulation runs ([`results/`](results/)). Values below are as labelled on the charts.

**Over a clutch cycle.** The clutch is released and re-engaged over about 13 s. Engine load stays at 93 % and fuel flow stays constant throughout: the engine holds its operating point while the clutch absorbs the variation, which is the core design goal.

| | |
|:---:|:---:|
| <img src="results/figures/fuel-saved-vs-time.png" alt="Clutch released and equivalent fuel saved over time"> | <img src="results/figures/power-saved-vs-time.png" alt="Clutch released and power saved over time"> |
| Equivalent fuel saved swings between about **1.1 and 2.1 L/h**, peaking when the clutch is fully engaged | Power saved swings between **4.5k and 9.0k** (labelled W/hr), in phase with fuel saved |
| <img src="results/figures/fuel-flow-vs-time.png" alt="Clutch released and fuel flow rate over time"> | <img src="results/figures/load-vs-time.png" alt="Clutch released and engine load over time"> |
| Fuel flow rate stays constant through the cycle | Engine load held at 93 % |

**Against clutch engagement:**

| | |
|:---:|:---:|
| <img src="results/figures/torque-rpm-vs-engagement.png" alt="Output torque and output RPM vs clutch engaged"> | <img src="results/figures/fuel-flow-vs-engagement.png" alt="Fuel flow rate and load vs clutch engaged"> |
| Output torque peaks at **2142 Nm at 25 % engagement**, falling to 476 Nm at 100 %, while output RPM rises 20 → 100 | Fuel flow rises from 1.8 to 3.0 L/h and load from 0.47 to 1.0 by 25 % engagement, then stays flat |
| <img src="results/figures/energy-saved-vs-engagement.png" alt="Fuel flow rate and energy saved vs clutch engaged"> | |
| Energy saved rises from about 4000 to **4514** by 25 % engagement and holds there | |

> The underlying time-series data are not yet in the repository; the charts are exports from the analysis dashboard. Re-running `ConventionalVehicle_RCS.slx` reproduces the simulated signals.

---

## Interactive 3D demonstrator

A Unity application, built on the Simulink results, that lets you drive the RCS-equipped powertrain and watch power flow through the winding, casing, crankshaft and transmission. Switch between **EV** and **Engine** operation; choose **Accelerate, Cruise, Overdrive, Coast, Brake or E-Brake**; pick **Eco, Sport or Regen**; and click any component for an explanation.

**Download** the Windows build from the [Releases page](../../releases) and see [`demo/README.md`](demo/README.md) for controls.

---

## Patent

| | |
|---|---|
| Title | **Regenerative Clutch in Light Motor Vehicles** |
| Indian Patent No. | **602752** |
| Application No. | 201911027399 |
| Filed | 9 July 2019 |
| Granted | 16 September 2026 |
| Patentee | Amity University |
| Named inventor | Bilal Nazeer (author of this repository) |
| Term | 20 years from 9 July 2019 |

Records are searchable on the [Indian Patent Office public search](https://iprsearch.ipindia.gov.in/PublicSearch/).

> **Patent notice.** Publishing these simulations does not grant any licence under Indian Patent No. 602752. Making, using or selling the patented invention requires permission from the patent holder. See [NOTICE.md](NOTICE.md).

---

## License

- **Simulink models** (`models/`) are derived from MathWorks' Vehicle Modeling files and stay under the [MathWorks license](models/license.txt): BSD-3-Clause, with the condition that the software and derivatives are used only with MathWorks products.
- **Tools and tests** are MIT.
- **Documentation, result charts and demo media** are © Bilal Nazeer, CC BY 4.0.

Details in [LICENSE](LICENSE) and [NOTICE.md](NOTICE.md).

## Acknowledgements

Vehicle models build on MathWorks' *Vehicle Modeling* series (© 2018 The MathWorks, Inc.).

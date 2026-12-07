# Interactive 3D demonstrator

A Unity application, driven by the Simulink results, that shows power flowing through an RCS-equipped powertrain: engine crankshaft, winding, casing, transmission and wheels.

<p align="center"><img src="../docs/media/rcs-3d-demo.gif" width="90%" alt="RCS 3D demonstrator"></p>

## Download and run

1. Download `Technology_Demo.zip` from this repository's [Releases page](../../../releases).
2. Unzip it anywhere.
3. Run **`Technology Demo.exe`** (Windows 10/11, 64-bit). Windows SmartScreen may warn about an unsigned app; choose *More info → Run anyway*.

The build isn't committed to git because it is about 190 MB unpacked; it's attached to each release instead.

## Controls

| Control | Action |
|---|---|
| **W A S D** | Move the camera |
| **EV / Engine** | Run electrically, or on the engine |
| **Accelerate · Cruise · Over Drive · Coast** | Driving phases |
| **Brake · E-Brake** | Friction braking / electrical (regenerative) braking |
| **Eco · Sports · Regen** | Drive mode |
| **Click here for info** | Explanation of the current power flow |

Colour shows which parts carry torque and current in each phase. See [docs/how-it-works.md](../docs/how-it-works.md) for what happens in each mode.

## Video

[Full-length recording](../docs/media/rcs-3d-demo.mp4) (2 min 20 s, no audio).

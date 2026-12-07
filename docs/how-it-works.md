# How the Regenerative Clutch System works

The RCS is designed to keep the engine in its **optimum efficiency zone under all driving loads**, to **minimise powertrain parasitic drag**, and to do both in a **compact** package. The clutch is where it achieves this: it absorbs the mismatch between engine output and road demand, storing the surplus and supplying the shortfall electrically.

The RCS replaces a friction clutch with an electromagnetic coupling between two rotating parts:

- the **winding**, connected to the engine **crankshaft**;
- the **casing**, connected to the **transmission** and wheels.

Current drawn from the winding creates a magnetic field that opposes the relative motion, which applies a torque **T** on the casing. Torque reaches the wheels just as through a clutch, but the slip power becomes electrical energy in the **battery** instead of heat in friction plates. The same coupling can also be driven as a motor or a brake.

The mode descriptions below are the ones built into the [3D demonstrator](../demo/README.md).

## Engage / pull away

```mermaid
flowchart LR
    ENG[Engine] -->|torque| W((Winding))
    W -->|"torque T (opposing field)"| C((Casing)) --> WH[Wheels]
    W ==>|slip power| B[(Battery)]
```

Current is drawn from the winding, and the opposing field in the rotor winding applies torque *T* on the casing. If that torque can't yet overcome the vehicle's inertia and resistive forces, **all of the power goes to the battery**. As the vehicle picks up speed, more of it goes to the wheels. A friction clutch would turn that slip energy into heat.

## Coast

```mermaid
flowchart LR
    WH[Wheels] --> C((Casing)) -->|small torque| W((Winding)) --> ENG[Engine at idle]
    W -.->|very small current| B[(Battery)]
```

A very small current is drawn. The casing exerts just enough torque on the winding to keep the crank turning at idle.

## Regenerative braking

```mermaid
flowchart LR
    WH[Wheels] --> C((Casing)) -->|resistive torque| W((Winding locked))
    W ==>|current| B[(Battery)]
    ENG[Engine stopped]
```

The winding is mechanically locked and current is drawn. This produces a resistive torque on the casing that slows the vehicle while charging the battery. The engine is always stopped during regenerative braking.

## EV mode

```mermaid
flowchart LR
    B[(Battery)] ==>|current| W((Winding locked to crank))
    W -->|drive torque| C((Casing)) --> WH[Wheels]
    ENG[Engine off]
```

The engine turns off, and the crankshaft and winding are mechanically locked. Current flows back from the battery so the coupling acts as a motor and drives the wheels electrically.

## In the Simulink model

`ConventionalVehicle_RCS.slx` exercises these phases repeatedly. A hysteresis controller on vehicle speed commands full accelerator from rest (pull-away and engagement) until 60 mph, then zero accelerator with a −50 N brake force (regenerative phase) until the car is almost stopped, then repeats. See the [README](../README.md#the-rcs-controller-v2) for the code.

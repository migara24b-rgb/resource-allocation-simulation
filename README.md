# Resource Allocation & Social Dynamics — Python Simulations

Two agent-based simulations exploring how finite resources, human behaviour, and social norms interact in a closed system.

---

## What is this?

These models ask a simple question: **what happens to a group when one person breaks the rules?**

The system has:
- A finite pool of resources
- Persons with different need levels
- A natural norm — those who need more receive more, those who receive less get more social support
- One defector who consumes beyond their fair share

The two simulations model two very different outcomes.

---

## The Two Models

### 1. `resource_simulation.py` — Disruption & Protest

The defector overconumes and **the system breaks**. Resources are redistributed unfairly, the social support network weakens, and frustration builds across the group.

The model predicts what type of protest each person shows based on three variables:
- How much they lost relative to what they expected
- How much social support they still have
- Their frustration level

**Protest types predicted:**

| Type | Trigger |
|---|---|
| Collective Organising | High frustration + strong social bonds |
| Vocal / Expressive | High frustration + social isolation |
| Passive Resistance | Moderate frustration, surviving |
| Withdrawal | Moderate frustration, resource-starved |
| Resignation | Low frustration, high support |

---

### 2. `stable_inequality.py` — Overconsumption Without Protest

The defector overconumes and **the system stays stable**. Others are aware but do not protest because the disruption never crosses their personal action threshold.

Five mechanisms keep the system stable:

| Mechanism | Description |
|---|---|
| Surplus absorption | Defector draws from the system's buffer, not directly from others |
| Compensated extraction | Defector returns value in another form |
| Hidden extraction | Part of the overconsumption is not visible to others |
| Threshold tolerance | Each person's loss stays below their protest floor |
| Normalisation | Over time, reduced allocation becomes the new expected baseline |

This models how **stable inequality** works in real systems — extraction happens, everyone knows, nothing changes.

---

## How to Run

Make sure you have Python 3 installed, then:

```bash
python resource_simulation.py
python stable_inequality.py
```

No external libraries required. Both files run with the Python standard library only.

---

## Key Parameters to Experiment With

In `resource_simulation.py`:
- `DEFECTOR_GRAB` — increase this to trigger more active protest types

In `stable_inequality.py`:
- `DEFECTOR_OVERCONSUME` — push this above `SURPLUS_BUFFER` to break stability
- `hidden_fraction` — lower this so others see more of what the defector is doing
- `action_threshold` per person — lower these to make people easier to mobilise

---

## Concepts Behind the Models

- **Agent-based modelling** — each person is an independent agent with their own state
- **Threshold models of collective action** — from Mark Granovetter's 1978 paper on riot behaviour
- **Normalisation of inequality** — how repeated exposure shifts baseline expectations
- **Compensated extraction** — value returned to mask net extraction

---

## Project Background

Built as a learning project exploring Python simulation and social dynamics modelling. The models are intentionally simple — the goal is legibility over accuracy.

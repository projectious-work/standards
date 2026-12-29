---
status: proposed
date: 2026-12-29
architecture:
  catalogue: unreleased-a5ed21efcdf3
  reviewed: 2026-12-29
  budget:
    team: low
    operations: low
    horizon: high
    scale: low
    risk: regulated
  characteristics: [fault tolerance, interoperability, evolvability]
  style: service-based
  add_ons: []
---

# 1. Split the lab results system into four services

Decision: Service-based: four separately installed programs, with intake and matching running separately for each device.

## Status

Proposed on 2026-12-29. It takes effect when the head of the lab accepts it.

Two answers are needed from the head of the lab:

1. **Do you accept four programs to install instead of one?** This is more than our company standard
   advises for a team of four that installs by hand. The reason is the first quality goal: a fault in
   one device must not stop the others.
2. **What should the ward receive if matching fails for all devices at once,** for example because
   the patient data cannot be reached? This record assumes that results are kept and sent
   later, and that no result reaches the ward without a confirmed patient. In that case the
   one-minute goal is not met. If the ward must see results even then, another way to show them
   safely has to be designed.

## Context

From `docs/architecture.md` and `docs/team.md`:

- Nineteen kinds of devices from eleven makers each send their own format. About 6,000 results
  arrive per day, evenly spread, so speed and load do not drive this decision.
- The most important goal is that a fault stays small. If one device's connection or the matching
  stops, results of all other devices still reach the ward within a minute. In the old system one
  broken device stopped everything for four hours.
- Next come connecting a new device format without a change for the others, and changing a check in
  one place.
- Four people build the system in Java. Versions are installed by hand after a sign-off on paper.
  The system is a supervised medical product and will be used for at least ten years.

## Decision

The system consists of four programs:

| Program | Task | How it runs |
|---|---|---|
| Intake | Connects to a device and translates its format | One process per device |
| Checking and matching | Checks the values and finds the patient | One process per device |
| Patient file delivery | Passes results to the patient file | One process |
| Ward delivery | Passes results to the program of the ward | One process |

Three rules make the split work:

- **Each program stores a result before it confirms receipt,** and sends it again until the next
  program confirms. Results wait during a fault and are not lost. Receiving one twice has no effect.
- **The programs may share one database server, but each reads and writes only its own tables.**
  There is no message broker, because it would be one more system to install and run.
- **Each device format is a separate module in intake, and each check exists once** in checking and
  matching.

The separate processes per device matter as much as the four programs. With a single matching process
for everyone, a stop in matching would still stop every device.

## Reasons

The company standard (`.standards/architecture-style-decisions.md`) rates each style from 1 to 5
per characteristic and compares its cost in points with what the team can carry. Both are estimates
that advise; they do not bind.

**What the team can carry: 6 points.** (Team 3 + operations 0 + lifetime 5 + load 0) × 0.75 for a
regulated product = 6.

**How well each style fits.** Fit = 3 × fault tolerance + 2 × interoperability + 1 × evolvability,
in the order of the quality goals. The highest possible fit is 30.

| Style | Ratings | Fit | Cost | Fit per point | Against 6 points |
|---|---|---|---|---|---|
| Layered | 1, 2, 1 | 8 | 2 | 4.0 | 4 under |
| Modular monolith | 1, 2, 4 | 11 | 3 | 3.7 | 3 under |
| Pipeline | 1, 2, 3 | 10 | 3 | 3.3 | 3 under |
| Microkernel | 1, 3, 3 | 12 | 5 | 2.4 | 1 under |
| Simulation core | 2, 2, 3 | 13 | 5 | 2.6 | 1 under |
| **Service-based** | **4, 3, 4** | **22** | **8** | **2.8** | **2 over** |
| Event-driven | 4, 3, 4 | 22 | 13 | 1.7 | 7 over |
| Microservices | 4, 4, 5 | 25 | 21 | 1.2 | 15 over |
| Service-oriented | 3, 5, 1 | 20 | 21 | 1.0 | 15 over |
| Space-based | 3, 2, 3 | 16 | 21 | 0.8 | 15 over |

**Why go 2 points over.** Every style within 6 points rates only 1 or 2 for fault tolerance, the
most important goal. In a single program, a crash or exhausted memory caused by one device can stop
all devices, as in the old system. Service-based is the cheapest style rated 4 for this goal.

**Why not the closest alternatives:**

- **Microkernel** (one program with a plug-in per device) is the best real candidate within the
  6 points. It handles new formats well, but all plug-ins and the matching share one program and can
  fail together.
- **Simulation core** has the highest fit within the 6 points, but it is meant for games and
  simulations.
- **Event-driven** fits equally well for 5 more points.
- **Microservices** fits slightly better, but costs 21 points and is meant for many teams.

**Assumptions in the numbers.** "At least ten years" counts as the longest lifetime and "evenly
spread" as low load. Several processes of the same installed program count as one unit.

## Consequences

Better:

- A fault in one device's intake or matching affects only that device.
- A new device format adds a module and a process; running processes for other devices stay
  untouched.

Harder:

- Four programs need installation, sign-off and monitoring, with one or two processes per device on
  top. A scripted installation would help most: with automated installation and a shared platform,
  the team could carry 9.75 points and the choice would be within the limit.
- The team has to handle results that wait, repeat, or arrive late, and has to test these cases.

Remaining risks:

- A stopped database server, server machine, or delivery program still affects all devices. The
  quality goal does not cover these cases, so restart and backup need their own plan.
- A stopped process helps nobody if it goes unnoticed. Automatic restart and an alert are needed
  before the first clinic goes live.

## Governance

Nothing is built yet, so none of these checks exists today. The team adds each one with the first
code it applies to, and it runs before every merge:

- **Fault test:** stop intake, then matching, for one device. Results of all other devices reach the
  ward within a minute, and the waiting results arrive after restart, once each.
- **Table ownership:** a check fails if a program accesses another program's tables.
- **Module boundaries:** a check, for example with ArchUnit, fails if one device format module uses
  another or if modules depend on each other in a circle.
- **Call chain:** a review step confirms that no program waits for more than the next program to
  confirm receipt.

Review this decision by 2027-12-29, or earlier if the team grows beyond one team, the top three
quality goals change, or a major incident is traced to the split.

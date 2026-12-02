# Search and Planning: Test Scheduling with MiniZinc

Project for the **Search and Planning** course at Instituto Superior Técnico, 2024/2025.

A solver for a **test scheduling problem**: given a set of tests, the machines they can run on and the shared resources they need, find a schedule that finishes all of them as early as possible. The problem is modelled as a **constraint satisfaction problem in MiniZinc** and driven from **Python**, which searches for the shortest feasible schedule.

<p align="center">
  <img src="docs/schedule.png" alt="Gantt chart of a schedule found by the solver" width="820">
</p>
<p align="center"><em>A schedule found by our solver for one of the course instances. Tests that need the same resources can never overlap, even on different machines.</em></p>

## Course Objectives

- Go deeper into searching for solutions to complex problems and planning actions
- Recognise the different types of problems, and choose the right search methodology and strategy for each
- Solve reasonably complex search problems
- Understand why planning actions needs its own approach, and solve planning problems

## The Problem

Each instance has a number of **tests**, **machines** and **resources**. Every test has:

- a **duration**
- the **machines** it may run on (or any machine, if none are listed)
- the **resources** it needs. A resource can only be used by one test at a time.

The goal is to give every test a machine and a start time so that no machine runs two tests at once, no resource is used by two tests at once, and the **makespan** (the time when the last test finishes) is as small as possible.

## How It Works

**The model (`solver.mzn`):** each test gets a start time and a machine, with constraints so that:

- tests on the same machine, or sharing a resource, don't overlap
- each test runs on one of its allowed machines
- the makespan is the latest finishing time

**Searching for the best makespan (`proj.py`):** instead of asking MiniZinc to minimise the makespan directly, which was too slow, we ask it whether a schedule exists **within a window** of makespans:

1. Estimate a **lower bound** (the tests that need most of the resources have to run one after another) and an **upper bound** (spreading the unconstrained tests over all machines) for the makespan.
2. Start with a window around the middle of that range.
3. If a schedule fits, save it and move the window down; if not, move it up. The step halves each time, as in a **binary search**, so the search closes in on the shortest makespan it can find.

**Speeding up the search:**

- Tests are **sorted** by how many resources they need, how many machines they're limited to, and their duration, so the hardest tests are placed first.
- **Symmetry breaking:** tests in the same group are forced to start in order, so the solver doesn't waste time on schedules that are just reorderings of each other.

The model is solved with **HiGHS**, through MiniZinc's Python API.

## Test Instances

`tests/` holds the course's 840 instances: 20 for each combination of size, from **20 tests on 10 machines** up to **500 tests on 100 machines**, with 3, 5 or 10 resources. Each file is named after its size, so `t100m10r5-3.pl` is the 3rd instance with 100 tests, 10 machines and 5 resources.

## Running

Requires [MiniZinc](https://www.minizinc.org/) (its bundle includes HiGHS) and the Python package `minizinc`:

```bash
pip install minizinc
python proj.py tests/t20m10r3-1.pl schedule.txt
```

The output lists the makespan, then each machine's tests with their start times and resources:

```
% Makespan : 1876
machine( 'm1', 1, [('t11', 1478, [])])
machine( 'm2', 3, [('t6', 555, ['r1', 'r2', 'r3']), ('t8', 982, ['r2', 'r3']), ('t17', 1404, ['r3'])])
...
```

## Repository Structure

```
proj.py      # Parsing, bounds, test ordering, makespan search and output
solver.mzn   # MiniZinc model of the scheduling problem
tests/       # 840 instances provided by the course
```

## Authors

- João Fidalgo
- Tomás Cruz

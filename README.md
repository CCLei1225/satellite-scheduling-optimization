# Satellite Scheduling Optimization

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=flat&logo=python&logoColor=white)
![IBM CPLEX](https://img.shields.io/badge/Solver-IBM%20ILOG%20CPLEX-052FAD?style=flat)
![DOcplex](https://img.shields.io/badge/Modeling-DOcplex-4B8BBE?style=flat)
![MILP](https://img.shields.io/badge/Optimization-MILP-2E7D32?style=flat)
![Operations Research](https://img.shields.io/badge/Field-Operations%20Research-6A1B9A?style=flat)

A Mixed-Integer Linear Programming (MILP) optimizer for highly constrained satellite task scheduling. The model maximizes executable mission activities, subject to strict temporal, logical, contact-window, and onboard memory-capacity constraints.

This project demonstrates how an exact optimization model can be strengthened with a domain-aware greedy warm start. A Greedy MIP Start is generated before invoking IBM ILOG CPLEX, providing the solver with an initial feasible incumbent and improving practical solve performance on dense scheduling instances.

## Background

The main function of remote sensing satellites is to capture images of the Earth and undertake various missions based on different needs. Each mission has different resource requirements, and there is a high degree of interdependence between missions. In a resource-limited environment, effectively allocating the limited resources while considering the priority of each mission becomes a challenge. Missions may be interdependent or subject to various constraints, so when allocating resources, it is crucial to ensure these conditions are not violated, while maximizing the total number of missions that can be executed.

## Types of Missions

Each observation or operation request involves specific mission types:
- `Track`: Monitor Satellite Status.
- `Turn`: Rotate the satellite to the desired imaging angle.
- `Shoot`: Capture Images. Each shoot captures a different number of images, and the number of Download tasks will depend on how many images are captured.
- `Download`: Download Images.
- `Remove`: Remove Images. Each shoot corresponds to a remove.

## Assumptions
- Only the scheduling of tasks for a `single satellite` is considered.
- Except for `Download` and `Remove` tasks, all other tasks have predefined execution times. The scheduler only needs to determine whether these tasks can be executed. It is assumed that the execution times of these predefined tasks will not change during scheduling.
- The contact times between the satellite and each ground station are known and fixed throughout the scheduling period. Ground stations are categorized into two types: `T-type` and `D-type`, and the required type is specified based on the mission's needs.
- The satellite has a `memory capacity of 500`.

## Mathematical Model

The implementation uses DOcplex to build a MILP model solved by IBM ILOG CPLEX.

> **📖 Detailed Formulation:**
> For the complete and rigorous mathematical formulation, including all exact equations, sets, parameters, decision variables, and constraint logic, please refer to the detailed documentation in [docs/mathematical_model.md](docs/mathematical_model.md).

### Sets

* $I$: Set of all task IDs.
* $A$: Set of task-type pairs $(i, j)$, where $i \in I$ and $j$ is the task type (e.g., `Shoot`, `Download`, `Remove`, `Track`, `Turn`).
* $G$: Set of activity groups.
* $B_g$: Set of task-type pairs belonging to group $g$, where $g \in G$ and $B_g \subseteq A$.
* $TW$: Set of track window contact IDs.
* $DW$: Set of download window contact IDs.

### Parameters

* $S_i$: Earliest start time or fixed start time for task $i \in I$.
* $E_i$: Latest end time or deadline for task $i \in I$.
* $D_i$: Duration of task $i \in I$.
* $C_i$: Memory consumption/generation parameter (positive for `Shoot`, negative for `Remove`).
* $TS_w, TE_w$: Start and end times of track window $w \in TW$.
* $DS_w, DE_w$: Start and end times of download window $w \in DW$.
* $M$: Big-M constant (sufficiently large positive number derived from maximum time horizons).
* $N$: Total number of tasks ($|I|$).
* $\epsilon$: Small objective weight penalty parameter.

### Decision Variables

* $x_{i,j} \in \{0, 1\}$: Binary variable indicating whether task $(i, j) \in A$ is executed ($1$) or not ($0$).
* $y_{i,j} \in [S_i, E_i - D_i]$: Continuous variable representing the start time of task $i$ for flexible task types ($j \in \{$ `Download`, `Remove`$\}$).
* $z_i \in [0, 500]$: Continuous variable representing the memory state at task $i$ (for `Shoot` tasks).
* $v_{i,w} \in \{0, 1\}$: Binary variable indicating whether `download` task $i$ ($(i, \text{Download}) \in A$) is assigned to download window $w \in DW$.
* $p_{i,i'} \in \{0, 1\}$: Binary sequencing variable between task $i$ and task $i'$ ($i \neq i'$), equal to $1$ if task $i$ finishes before or at the start of task $i'$.

### Objective Function

Maximize the total number of successfully executed tasks, penalized slightly by the start times of flexible tasks to eliminate unnecessary schedule delays:

$$\max \sum_{(i,j) \in A} x_{i,j} - \epsilon \sum_{(i,j) \in A:j =\text{Download or Remove} } y_{i,j}$$

### Constraints
- Task execution times cannot overlap.
- The execution period of `Track` must fully fall within the contact time of a `T-type` ground station (from rise to fade).
- The execution period of `Download` must fully fall within the contact time of a `D-type` ground station (from rise to fade).
- The task prior to a `Shoot` must be a `Turn`, and both `Shoot` and `Turn` must either be executed or not executed.
- Whether a `Shoot` can be scheduled is subject to memory capacity limitations.
- A `Download` can only be executed if a `Shoot` in the same group has been executed.
- If a `Shoot` in the same group as `Remove` has been executed, `Remove` must also be executed.
- `Remove` can only be executed after the corresponding `Shoot` and any executed `Downloads` in the same group are completed.
- `Remove` must be executed at least 6 seconds after all executed `Downloads` in the same group.

## Greedy MIP Start

The warm-start procedure constructs an initial feasible solution before solving the MILP:

1. Group activities by mission request.
2. Identify each group's `Shoot` task and memory requirement.
3. Sort groups by shoot start time.
4. Accept groups greedily when fixed `Turn` and `Shoot` activities do not conflict with already accepted activities.
5. Simulate cumulative memory events:
   - add memory at `Shoot`;
   - release memory at the earliest feasible `Remove`;
   - reject the group if cumulative memory exceeds capacity.
6. Populate CPLEX's MIP start values for selected `x` variables.

This approach does not replace exact optimization. Instead, it accelerates it by providing a feasible incumbent that helps CPLEX prune inferior branches earlier.

## Tech Stack

- Python 3.10+
- IBM ILOG CPLEX Optimization Studio
- DOcplex (`docplex.mp.model`)
- CSV-based input and output pipeline
- PowerPoint-based model and result documentation

## Dependencies

Install the package in editable mode from the repository root:

```bash
pip install -e .
```

CPLEX must also be installed and licensed separately. DOcplex provides the Python modeling interface, but it requires access to a working CPLEX runtime to solve MILP instances locally. The runtime dependency is managed via `pyproject.toml`(`docplex>=2.25`)

## Repository Structure

```text
satellite-scheduling-optimization/
|-- README.md
|-- pyproject.toml
|-- Satellite_Scheduling.py
|-- src/
|   `-- satellite_scheduling/
|       |-- __init__.py
|       |-- data_io.py
|       |-- preprocessing.py
|       |-- model.py
|       |-- mip_start.py
|       |-- solver.py
|       `-- cli.py
|-- data/
|   |-- raw/
|   |   |-- activity_input0.csv
|   |   `-- contact_input0.csv
|-- results/
|   |-- cplex_result_0.csv
|-- docs/
|   |-- Intro.pptx
|   |-- mathematical_model.md
`-- tests/
    |-- test_preprocessing.py
    |-- test_mip_start.py
    `-- test_model_feasibility.py
```

The implementation is organized under `src/satellite_scheduling/`. The root `Satellite_Scheduling.py` file is a thin compatibility wrapper, while the package modules handle data loading, preprocessing, model construction, warm-start generation, solver orchestration, and command-line execution.

## Input Data Schema

### Activity Input

Expected filename pattern:

```text
activity_input{case_id}.csv
```

Required columns:

| Column | Description |
| --- | --- |
| `id` | Unique activity identifier |
| `duration` | Activity duration in seconds |
| `starttime` | Earliest feasible start timestamp |
| `endtime` | Latest feasible end timestamp |
| `group` | Mission group identifier linking related operations |
| `type` | Activity type: `Track`, `Turn`, `Shoot`, `Download`, or `Remove` |
| `memory` | Memory contribution; positive for imagery capture |

### Contact Input

Expected filename pattern:

```text
contact_input{case_id}.csv
```

Required columns:

| Column | Description |
| --- | --- |
| `id` | Unique contact-window identifier |
| `rise` | Contact start timestamp |
| `fade` | Contact end timestamp |
| `type` | Contact type: `T-type` for tracking or `D-type` for downlink |

## Output Data Schema

The solver exports one result file per case:

```text
cplex_result_{case_id}.csv
```

The first row records solve metadata:

```text
Time,{solve_seconds},ObjValue,{executed_activity_count}
```

Schedule rows use the following schema:

| Column | Description |
| --- | --- |
| `id` | Activity identifier |
| `executed` | Binary execution result from the optimized schedule |
| `group` | Mission group identifier |
| `type` | Activity type |
| `starttime` | Optimized or fixed execution start time |
| `endtime` | Optimized or fixed execution end time |
| `memory` | Memory contribution |

## Quick Start

### 1. Clone the Repository

```bash
git clone https://github.com/CCLei1225/satellite-scheduling-optimization.git
cd satellite-scheduling-optimization
```

### 2. Create an Environment

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -e .
```

On macOS or Linux:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e .
```

### 3. Verify CPLEX Availability

```bash
python -c "import docplex.mp.model; print('DOcplex import successful')"
```

If model solving fails, confirm that IBM ILOG CPLEX Optimization Studio is installed and available to the Python environment.

### 4. Run the Solver CLI

The refactored package runs benchmark cases through an explicit command-line interface:

```bash
python -m satellite_scheduling.cli --input-dir data/raw --case-id 0 --output-dir results
```

Arguments:

- `--input-dir`: directory containing `activity_input{case_id}.csv` and `contact_input{case_id}.csv`.
- `--case-id`: numeric suffix selecting the benchmark case.
- `--output-dir`: directory where `cplex_result_{case_id}.csv` is written; it is created automatically when missing.

The root `Satellite_Scheduling.py` file is now only a compatibility wrapper. Running it without arguments still executes case `0` from `data/raw/` and writes to `results/`, while all optimization logic lives in `src/satellite_scheduling/`.

### 5. Optional Console Script

After installation, the same CLI is also available as:

```bash
satellite-scheduling --input-dir data/raw --case-id 0 --output-dir results
```

This separates solver configuration from source code and makes experiments reproducible across benchmark cases.


## Testing Strategy
A production-ready version should include focused tests for both optimization logic and data handling:

- CSV parsing and timestamp normalization.
- Filtering of invalid `Track` activities against `T-type` windows.
- Removal of dominated or overlapping downlink windows when appropriate.
- Greedy MIP Start feasibility under temporal conflicts and memory capacity.
- Small deterministic MILP instance with a known optimal activity count.

To run these tests, ensure you install the optional test dependencies via `pip install -e .[test]` and run `pytest`.

## Engineering Notes

- The current solver uses normalized seconds relative to the earliest timestamp in the input data.
- `Download` and `Remove` activities have continuous start-time variables, while fixed-time activities use their preprocessed start times.
- The memory model treats `Shoot` as a positive memory event and `Remove` as the corresponding negative release event.
- The objective value reported in the CSV is the executed activity count, while the internal MILP objective also includes the small delay penalty.
- The warm start initializes the execution variables and lets CPLEX complete the remaining continuous and auxiliary variables during solve.

## Roadmap

- Keep extending the modular `src/satellite_scheduling/` package with optional solver parameters.
- Add visualization generation for Gantt, memory, and convergence figures.
- Expand automated test coverage around larger benchmark fixtures.
- Add benchmark documentation comparing runtime with and without Greedy MIP Start.


## License
This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

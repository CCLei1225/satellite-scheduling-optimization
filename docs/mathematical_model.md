# Satellite Scheduling MILP Model Formulation

## Sets

* $I$: Set of all task IDs.
* $A$: Set of task-type pairs $(i, j)$, where $i \in I$ and $j$ is the task type (e.g., `Shoot`, `Download`, `Remove`, `Track`, `Turn`).
* $G$: Set of activity groups.
* $B_g$: Set of task-type pairs belonging to group $g$, where $g \in G$ and $B_g \subseteq A$.
* $TW$: Set of track window contact IDs.
* $DW$: Set of download window contact IDs.

## Parameters

* $S_i$: Earliest start time or fixed start time for task $i \in I$.
* $E_i$: Latest end time or deadline for task $i \in I$.
* $D_i$: Duration of task $i \in I$.
* $C_i$: Memory consumption/generation parameter (positive for `Shoot`, negative for `Remove`).
* $TS_w, TE_w$: Start and end times of track window $w \in TW$.
* $DS_w, DE_w$: Start and end times of download window $w \in DW$.
* $M$: Big-M constant (sufficiently large positive number derived from maximum time horizons).
* $N$: Total number of tasks ($|I|$).
* $\epsilon$: Small objective weight penalty parameter.

## Decision Variables

* $x_{i,j} \in \{0, 1\}$: Binary variable indicating whether task $(i, j) \in A$ is executed ($1$) or not ($0$).
* $y_{i,j} \in [S_i, E_i - D_i]$: Continuous variable representing the start time of task $i$ for flexible task types ($j \in \{$ `Download`, `Remove`$\}$).
* $z_i \in [0, 500]$: Continuous variable representing the memory state at task $i$ (for `Shoot` tasks).
* $v_{i,w} \in \{0, 1\}$: Binary variable indicating whether `download` task $i$ ($(i, \text{Download}) \in A$) is assigned to download window $w \in DW$.
* $p_{i,i'} \in \{0, 1\}$: Binary sequencing variable between task $i$ and task $i'$ ($i \neq i'$), equal to $1$ if task $i$ finishes before or at the start of task $i'$.

## Objective Function

Maximize the total number of successfully executed tasks, penalized slightly by the start times of flexible tasks to eliminate unnecessary schedule delays:

$$\max \sum_{(i,j) \in A} x_{i,j} - \epsilon \sum_{(i,j) \in A:j =\text{Download or Remove} } y_{i,j}$$

## Constraints

### A. Disjunctive Scheduling & Task Sequencing
For any pair of distinct tasks $(i, j)$ and $(i', j')$ in $A$ ($i \neq i'$):

1. **Mutual Exclusion:** If both tasks are executed, one must precede the other:
   $$p_{i,i'} + p_{i',i} \ge x_{i,j} + x_{i',j'} - 1 \quad \forall (i,j), (i',j') \in A:i \neq i' $$

2. **Time-Window Precedence Relations:** Depending on whether tasks have fixed or flexible start times:
   * If task $i$ is flexible and task $i'$ is fixed:
     $$y_{i,j} + M p_{i,i'} \le M - D_i + S_{i'} \quad \forall (i,j), (i',j') \in A : i \neq i', \; j \in \{\text{Remove}, \text{Download}\}, \; j' \notin \{\text{Remove}, \text{Download}\}$$
   * If task $i$ is fixed and task $i'$ is flexible:
     $$-y_{i',j'} + M p_{i,i'} \le M - D_i - S_i \quad \forall (i,j), (i',j') \in A : i \neq i', \; j \notin \{\text{Remove}, \text{Download}\}, \; j' \in \{\text{Remove}, \text{Download}\}$$
   * If both tasks are flexible:
     $$y_{i,j} - y_{i',j'} + M p_{i,i'} \le M - D_i \quad \forall (i,j), (i',j') \in A : i \neq i', \; j \in \{\text{Remove}, \text{Download}\}, \; j' \in \{\text{Remove}, \text{Download}\}$$
   * If both tasks are fixed:
     $$M p_{i,i'} \le M - D_i - S_i + S_{i'} \quad \forall (i,j), (i',j') \in A : i \neq i', \; j \notin \{\text{Remove}, \text{Download}\}, \; j' \notin \{\text{Remove}, \text{Download}\}$$
   * Additionally, if $S_i > E_{i'}$, force $p_{i,i'} = 0$.

### B. Memory Management Constraints
For each task $i$ where $j = \text{Shoot}$, memory consumption and cumulative usage across preceding tasks are tracked via continuous variables $z_i$:

$$z_i - C_i x_{i,j} - \sum_{i'\in I:i' \neq i} C_{i'} p_{i',i} = 0 \quad \forall (i,j) \in A:j=\text{Shoot}$$

subject to memory capacity bounds $0 \le z_i \le 500$.

### C. Download Window Assignment Constraints

1. **Window Bounds Validation:**
   $$y_{i,j} - M v_{i,w} \ge DS_w - M \quad \forall (i,j) \in A:j=\text{Download}, w\in DW$$
   $$y_{i,j} + M v_{i,w} \le DE_w + M - D_i \quad \forall (i,j) \in A:j=\text{Download}, w\in DW$$

2. **Single Window Allocation:** Each executed download task must map to exactly one valid download window:
   $$x_{i,j} - \sum_{w \in DW} v_{i,w} = 0 \quad \forall (i,j) \in A:j=\text{Download}  $$

### D. Group-Specific Logic & Intra-Group Constraints

1. **Shoot and Turn Coupling:**
   $$x_{i,\text{Shoot}} - x_{i',\text{Turn}} = 0 \quad \forall g \in G, (i,\text{Shoot}), (i',\text{Turn}) \in B_g$$

2. **Group Sequencing Consistency:**
   $$\sum_{i'' \in I:i'' \neq i'} p_{i', i''} - \sum_{i'' \in I:i'' \neq i} p_{i, i''} + 2N x_{i,\text{Shoot}} \le 2N + 1 \quad \forall g \in G, (i,\text{Shoot}), (i',\text{Turn}) \in B_g$$
   $$\sum_{i'' \in I:i'' \neq i'} p_{i', i''} - \sum_{i'' \in I:i'' \neq i} p_{i, i''} - 2N x_{i,\text{Shoot}} \ge -2N + 1 \quad \forall g \in G, (i,\text{Shoot}), (i',\text{Turn}) \in B_g$$

3. **Remove and Shoot Ordering:**
   $$y_{i,\text{Remove}} \ge S_{i',\text{Shoot}} \quad \forall g \in G, (i, \text{Remove}), (i', \text{Shoot}) \in B_g$$
   $$x_{i,\text{Remove}} - x_{i',\text{Shoot}} = 0 \quad \forall g \in G, (i, \text{Remove}), (i', \text{Shoot}) \in B_g$$

4. **Download and Shoot Coupling:**
   $$x_{i,\text{Download}} - x_{i',\text{Shoot}} \le 0 \quad \forall g \in G, (i, \text{Download}), (i', \text{Shoot}) \in B_g$$

5. **Remove and Download Buffer:**
   $$y_{i,\text{Remove}} - y_{i',\text{Download}} - (D_{i'} + 6) x_{i',\text{Download}} \ge 0$$
   $$y_{i,\text{Remove}} - y_{i',\text{Download}} - (D_{i'} + 6) x_{i',\text{Download}} \ge 0 \quad \forall g \in G, (i, \text{Remove}), (i', \text{Download}) \in B_g$$
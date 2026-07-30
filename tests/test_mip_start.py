from satellite_scheduling.mip_start import generate_greedy_mip_start


class FakeSolution:
    def __init__(self):
        self.values = {}

    def add_var_value(self, var, val):
        self.values[var] = val


class FakeModel:
    def __init__(self):
        self.solution = FakeSolution()
        self.mip_starts = []

    def new_solution(self):
        return self.solution

    def add_mip_start(self, solution):
        self.mip_starts.append(solution)


def _run(params):
    mdl = FakeModel()
    x = {task: f"var_{task[0]}_{task[1]}" for tasks in params["B"].values() for task in tasks}
    accepted = generate_greedy_mip_start(mdl, {"x": x}, params)
    return accepted, mdl.solution.values


def test_greedy_mip_start_accepts_non_conflicting_group():
    params = {
        "G": {"g1"},
        "B": {"g1": {(1, "Turn"), (2, "Shoot"), (3, "Remove")}},
        "S": {1: 1, 2: 20, 3: 40},
        "E": {1: 10, 2: 30, 3: 50},
        "D": {1: 9, 2: 10, 3: 10},
        "C": {1: 0, 2: 100, 3: -100},
    }

    accepted, values = _run(params)

    assert accepted == {(1, "Turn"), (2, "Shoot"), (3, "Remove")}
    assert all(val == 1.0 for val in values.values())


def test_greedy_mip_start_rejects_fixed_turn_shoot_conflict():
    params = {
        "G": {"g1", "g2"},
        "B": {
            "g1": {(1, "Turn"), (2, "Shoot"), (3, "Remove")},
            "g2": {(4, "Turn"), (5, "Shoot"), (6, "Remove")},
        },
        "S": {1: 1, 2: 20, 3: 60, 4: 5, 5: 25, 6: 80},
        "E": {1: 10, 2: 40, 3: 70, 4: 15, 5: 35, 6: 90},
        "D": {1: 9, 2: 20, 3: 10, 4: 10, 5: 10, 6: 10},
        "C": {1: 0, 2: 100, 3: -100, 4: 0, 5: 100, 6: -100},
    }

    accepted, _ = _run(params)

    assert {(1, "Turn"), (2, "Shoot"), (3, "Remove")} <= accepted
    assert (5, "Shoot") not in accepted


def test_greedy_mip_start_rejects_memory_overflow():
    params = {
        "G": {"g1", "g2"},
        "B": {
            "g1": {(1, "Shoot"), (2, "Remove")},
            "g2": {(3, "Shoot"), (4, "Remove")},
        },
        "S": {1: 10, 2: 100, 3: 20, 4: 110},
        "E": {1: 15, 2: 120, 3: 25, 4: 130},
        "D": {1: 5, 2: 10, 3: 5, 4: 10},
        "C": {1: 300, 2: -300, 3: 250, 4: -250},
    }

    accepted, _ = _run(params)

    assert {(1, "Shoot"), (2, "Remove")} <= accepted
    assert (3, "Shoot") not in accepted

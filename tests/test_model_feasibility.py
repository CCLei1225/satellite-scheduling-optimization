import pytest

pytest.importorskip("docplex.mp.model")

from satellite_scheduling.model import build_cplex_model


def test_build_cplex_model_for_tiny_instance():
    params = {
        "A": {(1, "Track")},
        "G": set(),
        "B": {},
        "S": {1: 1},
        "E": {1: 11},
        "D": {1: 10},
        "C": {1: 0},
        "DW": set(),
        "DS": {},
        "DE": {},
        "IG": {1: ""},
        "N": 1,
        "M": 12,
        "e": 1e-9,
        "to_remove_A": [],
        "min_start_time": None,
    }

    mdl, vars_dict = build_cplex_model(params)

    assert mdl.number_of_variables == 1
    assert "x" in vars_dict

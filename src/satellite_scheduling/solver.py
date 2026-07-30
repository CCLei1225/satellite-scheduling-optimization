import time

from satellite_scheduling.data_io import export_results, read_data
from satellite_scheduling.mip_start import generate_greedy_mip_start
from satellite_scheduling.model import build_cplex_model
from satellite_scheduling.preprocessing import preprocess_data


def run_case(input_dir, case_id, output_dir):
    time_start = time.time()

    print(f"\n[Step 1/5] Loading input files for case {case_id} from {input_dir}...")
    activity_data, contact_data, min_start_time = read_data(input_dir, case_id)

    print("\n[Step 2/5] Preprocessing data constraints and sets...")
    model_params = preprocess_data(activity_data, contact_data, min_start_time)

    print("\n[Step 3/5] Building CPLEX model variables and constraints...")
    cplex_mdl, variables = build_cplex_model(model_params)

    print("\n[Step 4/5] Generating greedy initial solution (MIP Start)...")
    generate_greedy_mip_start(cplex_mdl, variables, model_params)

    print("\n[Step 5/5] Solving CPLEX model (this may take a while)...")
    solve_start = time.time()
    solution = cplex_mdl.solve(log_output=True)
    solve_end = time.time()

    if solution:
        output_file, x_sum = export_results(
            solution,
            variables,
            model_params,
            solve_end - solve_start,
            output_dir,
            case_id,
        )
        print("\n[Result] Solution successful!")
        print(f"  -> Optimal objective value: {x_sum}")
        print(f"  -> Results exported to {output_file}")
    else:
        print(f"\n[Result] Solution failed => CPLEX status: {cplex_mdl.get_solve_status()}")

    time_end = time.time()
    print(f"\n[Process Completed] Total execution time: {time_end - time_start:.2f} seconds")
    return solution

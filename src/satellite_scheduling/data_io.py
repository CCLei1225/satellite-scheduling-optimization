import csv
from datetime import datetime, timedelta
from pathlib import Path


DATE_FORMAT = "%Y/%m/%d %H:%M:%S"


def read_data(input_dir, case_id):
    input_path = Path(input_dir)
    activity_file_path = input_path / f"activity_input{case_id}.csv"
    contact_file_path = input_path / f"contact_input{case_id}.csv"

    activity_data = []
    contact_data = []

    with activity_file_path.open("r", encoding="utf-8") as f:
        reader = csv.reader(f)
        next(reader)
        for cols in reader:
            if not cols or not cols[0].strip():
                continue
            st = datetime.strptime(cols[2], DATE_FORMAT)
            et = datetime.strptime(cols[3], DATE_FORMAT)
            activity_data.append((int(cols[0]), int(cols[1]), st, et, cols[4], cols[5], int(cols[6])))

    with contact_file_path.open("r", encoding="utf-8") as f:
        reader = csv.reader(f)
        next(reader)
        for cols in reader:
            if not cols or not cols[0].strip():
                continue
            st = datetime.strptime(cols[1], DATE_FORMAT)
            et = datetime.strptime(cols[2], DATE_FORMAT)
            contact_data.append((int(cols[0]), st, et, cols[3]))

    min_st_act = min((r[2] for r in activity_data), default=datetime.max)
    min_st_con = min((r[1] for r in contact_data), default=datetime.max)
    min_start_time = min(min_st_act, min_st_con)

    return activity_data, contact_data, min_start_time


def export_results(solution, vars_dict, params, solve_seconds, output_dir, case_id):
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)
    output_file = output_path / f"cplex_result_{case_id}.csv"

    x, y = vars_dict["x"], vars_dict["y"]
    S, D, C, IG = params["S"], params["D"], params["C"], params["IG"]
    min_start_time = params["min_start_time"]
    to_remove_A = params["to_remove_A"]

    x_sum = sum(solution.get_value(var) for var in x.values())

    lines = []
    lines.append(f"Time,{solve_seconds},ObjValue,{x_sum}")
    lines.append("id,executed,group,type,starttime,endtime,memory")

    for (i, j), var in x.items():
        val = solution.get_value(var)
        if val > 0.5:
            if j in ("Remove", "Download"):
                st = solution.get_value(y[i, j])
                et = st + D[i]
            else:
                st = S[i]
                et = st + D[i]

            orig_start = min_start_time + timedelta(seconds=st - 1)
            orig_end = min_start_time + timedelta(seconds=et - 1)
            lines.append(
                f"{i},{val},{IG[i]},{j},{orig_start.strftime(DATE_FORMAT)},"
                f"{orig_end.strftime(DATE_FORMAT)},{C[i]}"
            )
        else:
            lines.append(f"{i},{val},{IG[i]},{j},,,")

    for i, j in to_remove_A:
        lines.append(f"{i},0,{IG[i]},{j},,,")

    output_file.write_text("\n".join(lines), encoding="utf-8")
    return output_file, x_sum

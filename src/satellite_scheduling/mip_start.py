def generate_greedy_mip_start(mdl, vars_dict, params):
    G, B, S, C, D, E = params["G"], params["B"], params["S"], params["C"], params["D"], params["E"]
    x = vars_dict["x"]

    group_info = []
    for g in G:
        shoot_task = None
        shoot_mem = 0
        for i, j in B[g]:
            if j == "Shoot":
                shoot_task = i
                shoot_mem = C[i]
                break

        if shoot_task is not None:
            group_info.append(
                {
                    "group": g,
                    "shoot_start": S[shoot_task],
                    "shoot_mem": shoot_mem,
                    "tasks": B[g],
                }
            )

    group_info.sort(key=lambda item: item["shoot_start"])
    accepted_tasks = set()
    events = []

    for info in group_info:
        g = info["group"]
        g_tasks = info["tasks"]
        g_shoot_mem = info["shoot_mem"]

        s_shoot = s_down = s_rem = d_down = 0
        for i, j in g_tasks:
            if j == "Shoot":
                s_shoot = S[i]
            elif j == "Download":
                s_down = S[i]
                d_down = D[i]
            elif j == "Remove":
                s_rem = S[i]

        earliest_rem_start = max(s_rem, s_shoot)
        if s_down > 0:
            earliest_rem_start = max(earliest_rem_start, s_down + d_down + 6)

        conflict = False
        for i, j in g_tasks:
            if j in ("Turn", "Shoot") and not conflict:
                for acc_i, acc_j in accepted_tasks:
                    if acc_j in ("Turn", "Shoot"):
                        if max(S[i], S[acc_i]) < min(E[i], E[acc_i]):
                            conflict = True
                            break

        if not conflict:
            temp_events = list(events)
            temp_events.append((s_shoot, "add", g_shoot_mem, g))
            temp_events.append((earliest_rem_start, "free", -g_shoot_mem, g))
            temp_events.sort(key=lambda item: item[0])

            cur_mem = 0
            for time_pt, ev_type, mem_change, grp in temp_events:
                cur_mem += mem_change
                if cur_mem > 500:
                    conflict = True
                    break

        if not conflict:
            for i, j in g_tasks:
                accepted_tasks.add((i, j))
            events = temp_events

    mip_start_greedy = mdl.new_solution()
    for (i, j), var in x.items():
        val = 1.0 if (i, j) in accepted_tasks else 0.0
        mip_start_greedy.add_var_value(var, val)

    mdl.add_mip_start(mip_start_greedy)
    print(f"  -> Successfully provided Greedy MIP Start (Accepted {len(accepted_tasks)} tasks)")
    return accepted_tasks


generate_initial_solution = generate_greedy_mip_start

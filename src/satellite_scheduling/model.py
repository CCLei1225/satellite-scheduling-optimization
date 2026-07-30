import itertools

import docplex.mp.model as cpx


def build_cplex_model(params):
    mdl = cpx.Model(name="SatelliteScheduling")

    A, G, B = params["A"], params["G"], params["B"]
    S, E, D, C = params["S"], params["E"], params["D"], params["C"]
    DW, DS, DE = params["DW"], params["DS"], params["DE"]
    M, N, e = params["M"], params["N"], params["e"]

    x = mdl.binary_var_dict(A, name=lambda k: f"x_{k[0]}_{k[1]}")

    y_keys = [k for k in A if k[1] in ("Remove", "Download")]
    y = mdl.continuous_var_dict(
        y_keys,
        lb=lambda k: S[k[0]],
        ub=lambda k: E[k[0]] - D[k[0]],
        name=lambda k: f"y_{k[0]}_{k[1]}",
    )

    z_keys = [k[0] for k in A if k[1] == "Shoot"]
    z = mdl.continuous_var_dict(z_keys, lb=0, ub=500, name=lambda k: f"z_{k}")

    v_keys = [(i, w) for i, j in A if j == "Download" for w in DW]
    v = mdl.binary_var_dict(v_keys, name=lambda k: f"v_{k[0]}_{k[1]}")

    A_ids = list(set(k[0] for k in A))
    p_keys = [(i, ii) for i in A_ids for ii in A_ids if i != ii]
    p = mdl.binary_var_dict(p_keys, name=lambda k: f"p_{k[0]}_{k[1]}")

    mdl.add_constraints((p[i, ii] == 0 for (i, ii) in p_keys if S[i] > E[ii]))

    c6_list, c6_names = [], []
    for (i, j), (ii, jj) in itertools.permutations(A, 2):
        c6_names.append(f"c6_{i}_{j}_{ii}_{jj}")
        if j in ("Remove", "Download") and jj not in ("Remove", "Download"):
            c6_list.append(y[i, j] + M * p[i, ii] <= M - D[i] + S[ii])
        elif jj in ("Remove", "Download") and j not in ("Remove", "Download"):
            c6_list.append(-y[ii, jj] + M * p[i, ii] <= M - D[i] - S[i])
        elif j in ("Remove", "Download") and jj in ("Remove", "Download"):
            c6_list.append(y[i, j] - y[ii, jj] + M * p[i, ii] <= M - D[i])
        else:
            c6_list.append(M * p[i, ii] <= M - D[i] - S[i] + S[ii])
    mdl.add_constraints(c6_list, names=c6_names)

    mdl.add_constraints(
        (
            p[i, ii] + p[ii, i] >= x[i, j] + x[ii, jj] - 1
            for (i, j), (ii, jj) in itertools.permutations(A, 2)
        ),
        names=[f"c2_{i}_{j}_{ii}_{jj}" for (i, j), (ii, jj) in itertools.permutations(A, 2)],
    )

    c17_list = []
    for i, j in A:
        if j == "Shoot":
            expr = z[i] - C[i] * x[i, j] - mdl.sum(C[ii] * p[ii, i] for ii, jj in A if ii != i)
            c17_list.append(expr == 0)
    mdl.add_constraints(c17_list)

    c_eq, c9_list, c10_list = [], [], []
    for g in G:
        for i, j in B[g]:
            if j == "Shoot":
                for ii, jj in B[g]:
                    if jj == "Turn":
                        c_eq.append(x[i, j] - x[ii, jj] == 0)
                        expr_p_ii = mdl.sum(p[ii, iii] for iii, jjj in A if iii != ii)
                        expr_p_i = mdl.sum(p[i, iii] for iii, jjj in A if iii != i)
                        c9_list.append(expr_p_ii - expr_p_i + 2 * N * x[i, j] <= 2 * N + 1)
                        c10_list.append(expr_p_ii - expr_p_i - 2 * N * x[i, j] >= -2 * N + 1)
    mdl.add_constraints(c_eq)
    mdl.add_constraints(c9_list)
    mdl.add_constraints(c10_list)

    dl_c26, dl_c27, dl_c28 = [], [], []
    for i, j in A:
        if j == "Download":
            for w in DW:
                dl_c26.append(y[i, j] - M * v[i, w] >= DS[w] - M)
                dl_c27.append(y[i, j] + M * v[i, w] <= DE[w] + M - D[i])
            dl_c28.append(x[i, j] - mdl.sum(v[i, w] for w in DW) == 0)
    mdl.add_constraints(dl_c26)
    mdl.add_constraints(dl_c27)
    mdl.add_constraints(dl_c28)

    g_c19, g_c20, g_c21, g_c22 = [], [], [], []
    for g in G:
        for i, j in B[g]:
            for ii, jj in B[g]:
                if j == "Remove" and jj == "Shoot":
                    g_c19.append(y[i, j] >= S[ii])
                    g_c20.append(x[i, j] - x[ii, jj] == 0)
                if j == "Download" and jj == "Shoot":
                    g_c21.append(x[i, j] - x[ii, jj] <= 0)
                elif j == "Remove" and jj == "Download":
                    g_c22.append(y[i, j] - y[ii, jj] - (D[ii] + 6) * x[ii, jj] >= 0)
    mdl.add_constraints(g_c19)
    mdl.add_constraints(g_c20)
    mdl.add_constraints(g_c21)
    mdl.add_constraints(g_c22)

    obj_expr = mdl.sum(x[i, j] for i, j in A) - e * mdl.sum(y[i, j] for (i, j) in y_keys)
    mdl.maximize(obj_expr)

    print(f"  -> Number of variables: {mdl.number_of_variables}")
    print(f"  -> Number of constraints: {mdl.number_of_constraints}")

    return mdl, {"x": x, "y": y, "z": z, "v": v, "p": p}

def preprocess_data(activity_data, contact_data, min_start_time):
    I, A, G = set(), set(), set()
    D, C, S, E, B, T, IG = {}, {}, {}, {}, {}, {}, {}
    TW, DW = set(), set()
    TS, TE, DS, DE = {}, {}, {}, {}

    for _id, duration, st, et, group, _type, memory in activity_data:
        I.add(_id)
        A.add((_id, _type))
        IG[_id] = group
        if group:
            G.add(group)

        D[_id] = duration
        C[_id] = memory
        T[_id] = _type

        S[_id] = int((st - min_start_time).total_seconds()) + 1
        E[_id] = int((et - min_start_time).total_seconds()) + 1
        if _type in ("Remove", "Download"):
            E[_id] += duration

        if group not in B:
            B[group] = set()
        if _type != "Track":
            B[group].add((_id, _type))

    for g in G:
        shoot_mem = next((C[_id] for _id, _type in B[g] if _type == "Shoot"), None)
        if shoot_mem is not None:
            for _id, _type in B[g]:
                if _type == "Remove":
                    C[_id] = -shoot_mem

    for _id, st, et, _type in contact_data:
        s_sec = int((st - min_start_time).total_seconds()) + 1
        e_sec = int((et - min_start_time).total_seconds()) + 1
        if _type == "T-type":
            TW.add(_id)
            TS[_id], TE[_id] = s_sec, e_sec
        else:
            DW.add(_id)
            DS[_id], DE[_id] = s_sec, e_sec

    to_remove_A = [
        (i, j)
        for i, j in A
        if j == "Track" and not any(S[i] >= TS[tw] and E[i] <= TE[tw] for tw in TW)
    ]
    A.difference_update(to_remove_A)

    to_remove_dtype = set()
    dw_list = list(DW)
    for idx, id_i in enumerate(dw_list):
        for id_j in dw_list[idx + 1:]:
            if DS[id_i] <= DS[id_j] and DE[id_i] >= DE[id_j]:
                to_remove_dtype.add(id_j)
            elif DS[id_j] <= DS[id_i] and DE[id_j] >= DE[id_i]:
                to_remove_dtype.add(id_i)
    DW.difference_update(to_remove_dtype)

    maxE = max(E.values()) if E else 0
    maxTE = max(TE.values()) if TE else 0
    maxDE = max(DE.values()) if DE else 0

    N = len(I)
    M = max([maxE, maxTE, maxDE, 0]) + 1
    e = 1e-9

    return {
        "A": A,
        "G": G,
        "B": B,
        "S": S,
        "E": E,
        "D": D,
        "C": C,
        "DW": DW,
        "DS": DS,
        "DE": DE,
        "IG": IG,
        "N": N,
        "M": M,
        "e": e,
        "to_remove_A": to_remove_A,
        "min_start_time": min_start_time,
    }

def analyze_trends(comparison):

    trends = {}

    for param, values in comparison.items():

        vals = [v["value"] for v in values if v["value"] is not None]

        if len(vals) < 2:
            continue

        if vals[-1] > vals[0]:
            trends[param] = "increasing"
        elif vals[-1] < vals[0]:
            trends[param] = "decreasing"
        else:
            trends[param] = "stable"

    return trends
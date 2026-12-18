"""Estimate restore times and the longest dependency chain."""

import math


def analyze(data):
    records = data["services"]
    services = {r["name"]: r for r in records}
    if len(services) != len(records):
        raise ValueError("Duplicate service")
    finish, starts, blockers, visiting = {}, {}, {}, set()

    def calculate(name):
        if name in finish:
            return finish[name]
        if name in visiting:
            raise ValueError("Dependency cycle")
        if name not in services:
            raise ValueError(f"Unknown dependency {name}")
        visiting.add(name)
        r = services[name]
        fields = ("backup_age_hours", "size_gb", "restore_gb_per_hour", "validation_hours", "rpo", "rto", "mtd")
        if (any(type(r[k]) not in (int, float) or not math.isfinite(r[k]) or r[k] < 0 for k in fields)
                or r["restore_gb_per_hour"] <= 0 or r["mtd"] < r["rto"]):
            raise ValueError("Invalid recovery parameters")
        dependencies = [(calculate(dep), dep) for dep in r.get("depends_on", [])]
        # Prefer the first listed dependency when times tie.
        dependency = max(dependencies, key=lambda pair: pair[0], default=(0, None))
        starts[name], blockers[name] = dependency
        finish[name] = starts[name] + r["size_gb"] / r["restore_gb_per_hour"] + r["validation_hours"]
        visiting.remove(name)
        return finish[name]

    for name in services:
        calculate(name)
    critical_path = []
    tail = max(finish, key=finish.get, default=None)
    overall_finish = finish[tail] if tail is not None else 0
    while tail is not None:
        critical_path.append(tail)
        tail = blockers[tail]
    critical_path.reverse()
    critical_services = set(critical_path)
    rows = []
    for name, r in services.items():
        duration, age = finish[name], r["backup_age_hours"]
        violations = [label for label, exceeded in (
            ("RPO", age > r["rpo"]), ("RTO", duration > r["rto"]), ("MTD", duration > r["mtd"]),
        ) if exceeded]
        rows.append({
            "service": name, "finish_hours": round(duration, 2), "data_loss_hours": age,
            "rpo_gap": round(max(0, age - r["rpo"]), 2), "rto_gap": round(max(0, duration - r["rto"]), 2),
            "status": ", ".join(violations) or "PASS",
            "severity": "critical" if "MTD" in violations else "warning" if violations else "ok",
            "start_hours": round(starts[name], 2), "waiting_on": blockers[name] or "",
            "mtd_gap": round(max(0, duration - r["mtd"]), 2), "on_critical_path": name in critical_services,
        })
    gaps = sum(row["status"] != "PASS" for row in rows)
    metrics = {"services": len(rows), "breaches": gaps, "overall_finish_hours": round(overall_finish, 2),
               "critical_path": " -> ".join(critical_path) or "None"}
    return {
        "summary": "Estimated recovery with dependency ordering. Independent services may recover concurrently.",
        "rows": rows, "metrics": metrics, "actionable": gaps, "critical_path": critical_path,
    }

import math
def analyze(data):
    records=data["services"];services={r["name"]:r for r in records}
    if len(services)!=len(records):raise ValueError("Duplicate service")
    finish={};visiting=set()
    def calculate(name):
        if name in finish:return finish[name]
        if name in visiting:raise ValueError("Dependency cycle")
        if name not in services:raise ValueError(f"Unknown dependency {name}")
        visiting.add(name);r=services[name]
        fields=["backup_age_hours","size_gb","restore_gb_per_hour","validation_hours","rpo","rto","mtd"]
        if any(not isinstance(r[k],(int,float)) or not math.isfinite(r[k]) or r[k]<0 for k in fields) or r["restore_gb_per_hour"]<=0 or r["mtd"]<r["rto"]:raise ValueError("Invalid recovery parameters")
        start=max((calculate(dep) for dep in r.get("depends_on",[])),default=0)
        finish[name]=start+r["size_gb"]/r["restore_gb_per_hour"]+r["validation_hours"]
        visiting.remove(name);return finish[name]
    rows=[]
    for name,r in services.items():
        duration=calculate(name);age=r["backup_age_hours"];violations=[]
        if age>r["rpo"]:violations.append("RPO")
        if duration>r["rto"]:violations.append("RTO")
        if duration>r["mtd"]:violations.append("MTD")
        rows.append({"service":name,"finish_hours":round(duration,2),"data_loss_hours":age,"rpo_gap":round(max(0,age-r["rpo"]),2),"rto_gap":round(max(0,duration-r["rto"]),2),"status":", ".join(violations) or "PASS","severity":"critical" if "MTD" in violations else "warning" if violations else "ok"})
    gaps=sum(r["status"]!="PASS" for r in rows)
    return {"summary":"Estimated recovery with dependency ordering; independent services may recover concurrently.","rows":rows,"metrics":{"services":len(rows),"breaches":gaps,"overall_finish_hours":round(max(finish.values(),default=0),2)},"actionable":gaps}

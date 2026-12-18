# Backup Recovery Planner

Scenario-based recovery readiness and critical-path estimation.

**Python 3.10+ · No runtime dependencies · Offline-first · JSON / CSV / Markdown / HTML**

## Why use it?

Evaluate RPO, RTO and MTD per service; account for dependency ordering and restore bandwidth; report recovery finish time, data loss window, and priority gaps.

## Quick start

```bash
git clone https://github.com/Madi007234/backup-recovery-planner.git
cd backup-recovery-planner
python app.py examples/sample.json
python app.py examples/sample.json --format html --output report.html
```

Open `report.html` in any browser. The report includes summary metrics and a searchable table; it requires no server or JavaScript libraries.

## Example input

```json
{
  "services": [
    {
      "name": "database",
      "backup_age_hours": 2,
      "size_gb": 40,
      "restore_gb_per_hour": 20,
      "validation_hours": 0.5,
      "rpo": 1,
      "rto": 3,
      "mtd": 8,
      "depends_on": []
    },
    {
      "name": "api",
      "backup_age_hours": 0.5,
      "size_gb": 10,
      "restore_gb_per_hour": 10,
      "validation_hours": 0.25,
      "rpo": 1,
      "rto": 3,
      "mtd": 6,
      "depends_on": [
        "database"
      ]
    }
  ]
}
```

## CLI reference

| Option | Purpose |
| --- | --- |
| `FILE` | JSON input with the structure shown above |
| `--format json\|csv\|markdown\|html` | Select format (default JSON) |
| `--output PATH` | Write locally instead of printing |
| `--strict` | Exit 2 when actionable findings exist; invalid input exits 1 |

## Architecture

```mermaid
flowchart LR
    A[JSON input] --> B[Domain validation]
    B --> C[Analysis engine]
    C --> D[Structured result]
    D --> E[JSON / CSV / Markdown / HTML]
```

`app.py` handles arguments, `backup_recovery_planner/engine.py` owns domain rules, `reporting.py` renders results, and `tests/` exercises correctness and failure cases.

## Example report

[Open the generated demonstration report](examples/demo.html) (download and open locally). All example data is synthetic.

## Development

```bash
python -m unittest discover -s tests -v
```

## Assumptions and limitations

A scenario estimate, not a guarantee. Shared bottlenecks and parallel resource contention are not modeled. Recovery time must be validated in real restore drills.

## Contributing

Open an issue describing a reproducible example, expected result, and actual result. Add a test for domain changes; never include credentials or private data.

## Project status

Version 0.2.0 is an educational, AI-assisted portfolio prototype. It is not a certified or production-grade product. Test on representative inputs before use.

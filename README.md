# Backup Recovery Planner

Estimate when services can return after an outage, using restore throughput, validation time and service dependencies. The report compares each service with its RPO, RTO and MTD.

Python 3.10 or newer. No `pip install` step or external services are needed.

## Run it

Clone the repository or select **Code > Download ZIP** on GitHub and extract it. Open the directory containing `app.py`. If using Git, run:

```text
git clone https://github.com/Madi007234/backup-recovery-planner.git
cd backup-recovery-planner
```

**Windows, PowerShell**

```powershell
py -3 --version
py -3 app.py examples/sample.json
py -3 app.py examples/sample.json --format html --output report.html
py -3 -m unittest discover -s tests -v
```

If `py` is unavailable but `python --version` shows Python 3.10 or newer, use `python` in place of `py -3`.

**Linux and macOS, Terminal**

```bash
python3 --version
python3 app.py examples/sample.json
python3 app.py examples/sample.json --format html --output report.html
python3 -m unittest discover -s tests -v
```

Open `report.html` directly in a browser. For the other exports, use `--format csv` or `--format markdown`. Without `--output`, the program prints the report. With `--strict`, it exits 2 for actionable findings. Invalid input exits 1.

## Try the sample

The example's longest recovery chain is `database -> api -> portal`, with an estimated finish at 5 hours. The report shows start time, the dependency each service waits on, and hours over MTD. JSON includes a `critical_path` list. If dependencies finish at the same time, the first dependency listed is shown. RPO means the accepted age of the data, RTO the target time to restore service, and MTD the maximum tolerable downtime.

See [sample input](examples/sample.json) and [example HTML output](examples/demo.html). To use your own data, copy the sample JSON and edit the copy.

## Limits

Independent restores are assumed to run in parallel. Shared restore infrastructure, bandwidth contention and operational delays are not modeled. Compare estimates with a real restore drill.

## Запуск на русском

Оценивает время восстановления сервисов по скорости переноса данных, времени проверок и зависимостям. Отчёт сравнивает результат с RPO, RTO и MTD.

1. Установи Python 3.10 или новее. Скачай репозиторий через **Code > Download ZIP**, распакуй его и открой терминал в папке с `app.py`.
2. В Windows выполни `py -3 app.py examples/sample.json`. В Linux и macOS выполни `python3 app.py examples/sample.json`.
3. Для отчёта в браузере допиши `--format html --output report.html` и открой файл `report.html`. Интернет и отдельный сервер не нужны.
4. Для тестов в Windows выполни `py -3 -m unittest discover -s tests -v`. В Linux и macOS выполни `python3 -m unittest discover -s tests -v`.

В примере самая длинная цепочка `database -> api -> portal` занимает 5 часов. Для каждого сервиса видно время начала, какую зависимость он ждёт и на сколько часов превышает MTD. При одинаковом времени завершения отображается первая указанная зависимость.

Независимые сервисы восстанавливаются параллельно. Общие ограничения оборудования или канала связи не моделируются. Проверь оценки на практическом восстановлении.

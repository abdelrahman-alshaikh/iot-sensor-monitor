# IoT Sensor Monitor

A small Python and SQL project that cleans real temperature readings from an industrial machine, stores them in SQLite, and flags unusual hours. It then compares the flags with four known failure windows.

![Hourly temperature with known failure windows and flagged hours](output/temperature.png)

## Result

With a limit of 3 standard deviations, the method found **2 of the 4 known failures** and also raised **8 false alerts**. It is a learning project, not a finished alarm system.

| Limit | Failures found | Alerts | False alerts |
|------:|---------------:|-------:|-------------:|
| 2.0 | 4 of 4 | 18 | 13 |
| 2.5 | 4 of 4 | 17 | 12 |
| **3.0** | **2 of 4** | **10** | **8** |
| 3.5 | 0 of 4 | 5 | 5 |
| 4.0 | 0 of 4 | 3 | 3 |

I kept 3.0 because it is a common starting value. Choosing 2.5 after seeing this table would be tuning on the same data used to judge the method.

### Why it missed the largest drop

On 8 February 2014 the hourly average fell to about 27, but the hour was not flagged. The method compares each hour with the previous seven days. Those days already contained large swings, and the slow fall itself became part of the history. The standard deviation rose from about 12 to 16, so even 41 degrees was only 2.8 standard deviations from normal.

## How it works

1. **Clean** (`pipeline.py`): check times and values, sort the rows, and average readings that share the same time. The file has 12 repeated times, all from 02:00 to 02:55 on 7 January 2014.
2. **Load** (`sql/01_schema.sql`): store 22,683 readings in SQLite.
3. **Summarise** (`sql/02_hourly.sql`): turn 5-minute readings into hourly averages.
4. **Flag** (`sql/03_flagged_hours.sql`): use a window function to compare each hour with the previous 168 hours.
5. **Group and check** (`sql/04_alerts.sql`, `sql/05_failures_found.sql`): join nearby flagged hours into alerts and compare them with the known failures.

## Run it

```bash
python -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python pipeline.py
python -m pytest
```

The results are written to `output/`.

## Limits

- One machine, about 11 weeks of data, and only four known failures.
- An alert counts as correct if it overlaps a failure window at all, even late in the window.
- The data source does not state the temperature unit.

## Next steps

- Compare with the median, which is less affected by earlier failures.
- Leave flagged hours out of the history used for later hours.
- Test on a second sensor without changing the limit.

## Data and credits

The readings and failure windows come from the [Numenta Anomaly Benchmark](https://github.com/numenta/NAB) (`machine_temperature_system_failure.csv`), used under the MIT License. See `data/NAB_LICENSE.txt`.

Built with help from Claude, an AI assistant.

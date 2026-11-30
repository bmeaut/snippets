# Task: Machine log cleaner and summary

Our machines write their measurements to a CSV log. The log is messy, and every week someone
cleans it by hand in a spreadsheet before writing a short summary for the production meeting.
Build a small Python tool that does this automatically.

## Input

A CSV file such as `data/sample_log.csv` with these columns:

| Column | Meaning |
|---|---|
| `timestamp` | Time of the measurement, normally `YYYY-MM-DD HH:MM:SS` |
| `machine_id` | Machine name, e.g. `M1` |
| `temperature` | Measured temperature |
| `temp_unit` | `C` or `F` |
| `pressure_bar` | Measured pressure in bar |
| `status` | `OK`, `WARN` or `FAULT` |

Known problems in the logs:
- some values are missing or contain stray spaces
- some rows appear twice
- some machines report the temperature in Fahrenheit instead of Celsius
- some timestamps are malformed
- some values are physically impossible (sensor glitches), e.g. temperatures below -40 °C or
  above 200 °C, or negative pressures

## What the tool must do

1. Read the CSV file.
2. Clean it: trim spaces, convert all temperatures to Celsius, remove exact duplicate rows, and
   drop rows that cannot be used (missing or malformed required values, impossible values).
   Every dropped row must be counted with its reason.
3. Write the cleaned data to a new CSV file.
4. Write a short summary report in Markdown with:
   - how many rows were read, kept and dropped, and the drop count per reason
   - per machine: number of measurements, mean/min/max temperature (°C), mean/min/max pressure,
     and how many WARN and FAULT statuses occurred
5. Be usable from the command line, for example:
   `python -m logtool data/sample_log.csv --out output/cleaned.csv --report output/report.md`

## Constraints

- Python 3.9 or newer, standard library only (no pandas). pytest may be used for tests.
- The original input file must never be modified.

# Change request: logs exported from spreadsheets

Some colleagues open the machine logs in a spreadsheet program before passing them on. When the
spreadsheet is set to a Hungarian or German locale, it saves the CSV with **semicolons** as the
column separator and **decimal commas** instead of decimal points, for example:

```text
timestamp;machine_id;temperature;temp_unit;pressure_bar;status
2026-11-23 06:00:00;M1;61,5;C;4,38;OK
```

The tool must accept these files as well. It should detect the format automatically, so that the
same command works for both kinds of file, and the cleaned output must always use the original
format (commas as separators, decimal points). Everything else stays as it is.

An example file is in `data/sample_log_semicolon.csv`.

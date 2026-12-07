# Module 5: Robust Data Processing & ETL Pipeline

## Project Overview

This project processes a dirty sales CSV file using Python. It validates records, handles invalid data, logs errors, and generates clean CSV and JSON output files.

## Level 1: Robust Error Handling

- Created custom exceptions:
  - `BadRecordError`
  - `MissingFieldError`
  - `BadValueError`
  - `DuplicateOrderError`
- Used `try`, `except`, and `else` for error handling.
- Configured logging to file and console.
- Separated valid and rejected records.
- Generated a sales summary report.

## Level 2: Object-Oriented ETL Pipeline

Implemented an ETL pipeline using abstract base classes.

- `Extractor`: Base extraction class.
- `Transformer`: Base transformation class.
- `Loader`: Base loading class.
- `CsvExtractor`: Reads CSV records.
- `WeekTransformer`: Validates and transforms records.
- `CsvLoader`: Saves clean records to CSV.
- `RejectLoader`: Saves rejected records to CSV.
- `Pipeline`: Connects extraction, transformation, and loading.

## Level 3: Retry Mechanism

Implemented `FlakyCsvExtractor` to simulate temporary extraction failures.

Implemented `RetryingExtractor` with exponential backoff.

- First attempt: 0.1 seconds delay.
- Second attempt: 0.2 seconds delay.
- Third attempt: Successful extraction.

RetryingExtractor uses both inheritance and composition. It inherits from Extractor and contains another Extractor object. This allows it to wrap different extractors, such as CsvExtractor or a future ApiExtractor, without changing the Pipeline.

Also implemented `JsonLoader` to save clean records in JSON format.

## Final Results

| Metric | Result |
|---|---:|
| Total Records | 30 |
| Accepted Records | 22 |
| Cancelled Records | 2 |
| Rejected Records | 8 |
| Sales Amount | Tk 19,564.25 |
| Failure Rate | 26.7% |
| Extraction Attempts | 3 |

## Output Files

Generated files are stored in `output/`:

- `orders_week3_clean.csv`
- `orders_week3_clean.json`
- `rejected.csv`
- `pipeline.log`

The output directory is excluded from Git tracking using `.gitignore`.

## How to Run

From the project root directory:

```bash
python3 week-05/robust_report.py
python3 week-05/etl_classes.py
```

## Technologies Used

- Python
- CSV
- JSON
- Logging
- Object-Oriented Programming
- Exception Handling
- Abstract Base Classes
- ETL Pipeline


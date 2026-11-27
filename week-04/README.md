
# Week 04 Assignment

## Completed Levels

- [x] Level 1: Item Report
- [x] Level 2: CSV Export
- [ ] Level 3: JSON Export (Optional)

## What I Learned

- Reading raw text files in Python.
- Parsing raw data into dictionaries.
- Importing functions from another Python module.
- Grouping sales by item name.
- Calculating total sales and order counts.
- Writing CSV files using csv.DictWriter.
- Reading CSV files using csv.DictReader.
- Converting string amounts into float values.

## Challenges and Solutions

I faced difficulties understanding how to reuse functions from another Python file.

I solved this by importing read_lines(), parse_record(), and totals_by() from sales_dict.py.

I also learned how to exclude cancelled orders while keeping returned orders.

## CSV vs JSON

CSV stores data in rows and columns, like a spreadsheet.
It is useful for tabular data and can easily be opened in Excel.

JSON stores data using objects and arrays.
It is useful for structured and nested data and is commonly used in APIs.

## Final Result

- Total raw lines: 18
- Cancelled orders: 2
- Processed records: 16
- Total sales: ৳8785.00
- Top selling item: Miniket Chal 5kg
- Top item sales: ৳4341.75
- CSV verification: SUCCESS


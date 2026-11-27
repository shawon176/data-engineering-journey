
import os
import sys
import csv

sys.path.insert(0, os.path.expanduser(
    "~/de-bootcamp/ostad-de-bootcamp/module-04/solution"
))

import sales_tools
from sales_dict import read_lines, parse_record, totals_by

PATH = os.path.expanduser(
    "~/de-bootcamp/ostad-de-bootcamp/module-04/data/raw_sales_week2.txt"
)

OUTPUT_DIR = "week-04/output"


def main():

    # Step 1: Raw data থেকে records তৈরি
    lines = read_lines(PATH)

    records = []
    cancelled = 0

    for raw in lines:
        rec = parse_record(raw)

        if sales_tools.is_cancelled(rec["status"]):
            cancelled += 1
            continue

        records.append(rec)

    print(f"মোট লাইন: {len(lines)}")
    print(f"Cancelled: {cancelled}")
    print(f"হিসাবে নেওয়া হয়েছে: {len(records)}")

    # Step 2: Clean CSV তৈরি
    columns = [
        "order_id",
        "order_date",
        "customer_name",
        "item_name",
        "quantity",
        "amount",
        "payment",
        "status"
    ]

    clean_path = os.path.join(
        OUTPUT_DIR,
        "sales_week2_clean.csv"
    )

    with open(clean_path, "w", newline="", encoding="utf-8") as file:

        writer = csv.DictWriter(
            file,
            fieldnames=columns
        )

        writer.writeheader()
        writer.writerows(records)

    print(f"\nলেখা হলো: {clean_path}")

    # Step 3: Item Summary তৈরি
    totals, counts = totals_by(records, "item_name")

    summary_path = os.path.join(
        OUTPUT_DIR,
        "item_summary.csv"
    )

    with open(summary_path, "w", newline="", encoding="utf-8") as file:

        writer = csv.DictWriter(
            file,
            fieldnames=["item_name", "orders", "total_amount"]
        )

        writer.writeheader()

        for name in sorted(totals):

            writer.writerow({
                "item_name": name,
                "orders": counts[name],
                "total_amount": f"{totals[name]:.2f}"
            })

    print(f"লেখা হলো: {summary_path}")

    # Step 4: CSV থেকে আবার data পড়া
    with open(clean_path, "r", newline="", encoding="utf-8") as file:

        reader = csv.DictReader(file)

        csv_records = list(reader)

    # Step 5: Amount String থেকে Float-এ convert
    total_amount = sum(
        float(row["amount"]) for row in csv_records
    )

    print(f"\nCSV থেকে ফেরত পড়লাম: {len(csv_records)}টা record")
    print(f"সব মিলিয়ে: {sales_tools.taka(total_amount)}")

    # Step 6: Verification
    if len(csv_records) == 16 and total_amount == 8785.00:
        print("CSV verification: SUCCESS")
    else:
        print("CSV verification: FAILED")


if __name__ == "__main__":
    main()


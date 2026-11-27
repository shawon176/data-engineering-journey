
import os
import sys

sys.path.insert(
    0,
    os.path.expanduser(
        "~/de-bootcamp/ostad-de-bootcamp/module-04/solution"
    )
)

import sales_tools
from sales_dict import read_lines, parse_record, totals_by

PATH = os.path.expanduser(
    "~/de-bootcamp/ostad-de-bootcamp/module-04/data/raw_sales_week2.txt"
)


def main():
    lines = read_lines(PATH)

    records = []
    cancelled = 0

    # Raw lines থেকে Dictionary তৈরি
    for raw in lines:
        rec = parse_record(raw)

        if sales_tools.is_cancelled(rec["status"]):
            cancelled += 1
            continue

        records.append(rec)

    # মোট Record-এর হিসাব
    print(
        f"মোট লাইন: {len(lines)}টা  ·  "
        f"বাতিল: {cancelled}টা  ·  "
        f"হিসাবে: {len(records)}টা"
    )

    # পণ্য অনুযায়ী হিসাব
    totals, counts = totals_by(records, "item_name")

    print("\nপণ্য ধরে হিসাব")
    print("-" * 48)

    # Header
    print(f"{'পণ্যের নাম':<22} {'অর্ডার':>8} {'মোট টাকা':>12}")
    print("-" * 48)

    # প্রতিটি পণ্যের হিসাব
    for name in sorted(totals):
        print(
            f"{name:<22} "
            f"{counts[name]:>8} "
            f"{sales_tools.taka(totals[name]):>12}"
        )

    print("-" * 48)

    # Grand Total
    grand_total = sum(totals.values())

    print(
        f"{'সব মিলিয়ে':<22} "
        f"{len(records):>8} "
        f"{sales_tools.taka(grand_total):>12}"
    )

    print("-" * 48)

    # সবচেয়ে বেশি বিক্রি হওয়া পণ্য
    best_item = max(totals, key=totals.get)

    print(
        f"\nসবচেয়ে বেশি বিক্রি: {best_item} — "
        f"{sales_tools.taka(totals[best_item])} "
        f"({counts[best_item]}টা অর্ডার)"
    )


if __name__ == "__main__":
    main()


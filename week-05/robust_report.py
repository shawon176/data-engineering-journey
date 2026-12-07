
import csv
import logging
from datetime import date
from pathlib import Path


# ==========================================
# 1. Custom Exception Classes
# ==========================================

class BadRecordError(Exception):
    """Base exception for invalid records."""
    pass


class MissingFieldError(BadRecordError):
    pass


class BadValueError(BadRecordError):
    pass


class DuplicateOrderError(BadRecordError):
    pass


# ==========================================
# 2. File Paths
# ==========================================

BASE_DIR = Path(__file__).parent
OUTPUT_DIR = BASE_DIR / "output"

OUTPUT_DIR.mkdir(exist_ok=True)

INPUT_FILE = BASE_DIR / "sales_week3_dirty.csv"
REJECTED_FILE = OUTPUT_DIR / "rejected.csv"
LOG_FILE = OUTPUT_DIR / "pipeline.log"


# ==========================================
# 3. Logging Setup
# ==========================================

logger = logging.getLogger("sales_pipeline")
logger.setLevel(logging.DEBUG)

logger.handlers.clear()

formatter = logging.Formatter(
    "%(asctime)s - %(levelname)s - %(message)s"
)

# File Handler: DEBUG and above
file_handler = logging.FileHandler(
    LOG_FILE,
    encoding="utf-8"
)
file_handler.setLevel(logging.DEBUG)
file_handler.setFormatter(formatter)

# Console Handler: WARNING and above
console_handler = logging.StreamHandler()
console_handler.setLevel(logging.WARNING)
console_handler.setFormatter(formatter)

logger.addHandler(file_handler)
logger.addHandler(console_handler)


# ==========================================
# 4. Parse and Validate Row
# ==========================================

def parse_row(row, seen_ids):
    """Validate a CSV row and return a dictionary."""

    if len(row) != 8:
        raise MissingFieldError(
            f"Expected 8 columns, got {len(row)}"
        )

    order_id = row[0].strip()
    order_date = row[1].strip()
    customer_name = row[2].strip()
    item_name = row[3].strip()
    quantity = row[4].strip()
    amount = row[5].strip()
    payment = row[6].strip().lower()
    status = row[7].strip().lower()

    # Check required fields
    if not order_id:
        raise MissingFieldError("order_id is empty")

    if not customer_name:
        raise MissingFieldError("customer_name is empty")

    # Check duplicate order ID
    if order_id in seen_ids:
        raise DuplicateOrderError(
            f"Duplicate order_id: {order_id}"
        )

    # Validate date
    try:
        date.fromisoformat(order_date)
    except ValueError:
        raise BadValueError(
            f"Invalid order_date: {order_date}"
        )

    # Validate quantity
    try:
        quantity_value = int(quantity)
        if quantity_value <= 0:
            raise BadValueError(
                f"Quantity must be above 0: {quantity}"
            )
    except ValueError:
        raise BadValueError(
            f"Quantity must be a whole number: {quantity}"
        )

    # Validate amount
    try:
        amount_value = float(amount)
    except ValueError:
        raise BadValueError(
            f"Invalid amount: {amount}"
        )

    # Validate payment method
    valid_payments = {
        "bkash",
        "nagad",
        "rocket",
        "card",
        "cash on delivery"
    }

    if payment not in valid_payments:
        raise BadValueError(
            f"Invalid payment method: {payment}"
        )

    return {
        "order_id": order_id,
        "order_date": order_date,
        "customer_name": customer_name,
        "item_name": item_name,
        "quantity": quantity_value,
        "amount": amount_value,
        "payment": payment,
        "status": status
    }


# ==========================================
# 5. Main Pipeline
# ==========================================

def main():

    total_rows = 0
    good_rows = []
    rejected_rows = []
    cancelled_count = 0
    sales_amount = 0.0

    seen_ids = set()

    # Read CSV file
    with open(INPUT_FILE, "r", encoding="utf-8", newline="") as file:

        reader = csv.reader(file)

        # Skip header
        next(reader)

        for line_no, row in enumerate(reader, start=2):

            total_rows += 1

            try:
                record = parse_row(row, seen_ids)

            except BadRecordError as error:

                error_type = type(error).__name__

                logger.error(
                    "Line %s rejected: %s - %s",
                    line_no,
                    error_type,
                    error
                )

                rejected_rows.append({
                    "line_no": line_no,
                    "error_type": error_type,
                    "reason": str(error)
                })

            else:

                # Accept order ID only after validation
                seen_ids.add(record["order_id"])

                good_rows.append(record)

                if record["status"] == "cancelled":
                    cancelled_count += 1
                else:
                    sales_amount += record["amount"]


    # ======================================
    # 6. Write Rejected Rows to CSV
    # ======================================

    with open(
        REJECTED_FILE,
        "w",
        encoding="utf-8",
        newline=""
    ) as file:

        fieldnames = [
            "line_no",
            "error_type",
            "reason"
        ]

        writer = csv.DictWriter(
            file,
            fieldnames=fieldnames
        )

        writer.writeheader()
        writer.writerows(rejected_rows)


    # ======================================
    # 7. Summary Report
    # ======================================

    good_count = len(good_rows)
    rejected_count = len(rejected_rows)

    failure_rate = (
        rejected_count / total_rows * 100
        if total_rows > 0 else 0
    )

    print("\n========== SALES PIPELINE REPORT ==========\n")

    print(f"Total rows     : {total_rows}")
    print(
        f"Good rows      : {good_count} "
        f"(of which cancelled: {cancelled_count})"
    )
    print(f"Rejected rows  : {rejected_count}")
    print(f"Sales amount   : Tk {sales_amount:.2f}")
    print(f"Failure rate   : {failure_rate:.1f}% (limit 5%)")

    if failure_rate > 5:
        print(
            "-> ABOVE LIMIT - check before publishing"
        )
        logger.warning(
            "Failure rate %.1f%% is above 5%%",
            failure_rate
        )
    else:
        print("-> WITHIN LIMIT")

    print("\nRejected line numbers:")

    for item in rejected_rows:
        print(
            f"Line {item['line_no']}: "
            f"{item['error_type']} - {item['reason']}"
        )

    print("\nRejected CSV saved:", REJECTED_FILE)
    print("Log file saved:", LOG_FILE)


# ==========================================
# 8. Run Pipeline
# ==========================================

if __name__ == "__main__":
    main()


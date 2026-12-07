
import csv
import json
import time
from pathlib import Path
from abc import ABC, abstractmethod

from robust_report import parse_row, BadRecordError, logger


# ==========================================
# 1. ABSTRACT BASE CLASSES
# ==========================================

class Extractor(ABC):
    """Base class for extracting data."""

    @abstractmethod
    def extract(self):
        pass


class Transformer(ABC):
    """Base class for transforming data."""

    def __init__(self):
        self.rejected = []

    @abstractmethod
    def transform(self, rows):
        pass


class Loader(ABC):
    """Base class for loading data."""

    @abstractmethod
    def load(self, data):
        pass


# ==========================================
# 2. CSV EXTRACTOR
# ==========================================

class CsvExtractor(Extractor):
    """Extract rows from a CSV file."""

    def __init__(self, file_path):
        self.file_path = file_path
        self.rows_read = 0

    def extract(self):

        rows = []
        self.rows_read = 0

        with open(
            self.file_path,
            "r",
            encoding="utf-8",
            newline=""
        ) as file:

            reader = csv.reader(file)

            next(reader)

            for line_no, row in enumerate(reader, start=2):
                rows.append((line_no, row))
                self.rows_read += 1

        return rows


# ==========================================
# 3. WEEK TRANSFORMER
# ==========================================

class WeekTransformer(Transformer):
    """Validate and transform sales records."""

    def __init__(self):
        super().__init__()
        self.seen_ids = set()

    def transform(self, rows):

        good_rows = []

        self.rejected = []
        self.seen_ids = set()

        for line_no, row in rows:

            try:
                record = parse_row(row, self.seen_ids)

            except BadRecordError as error:

                error_type = type(error).__name__

                logger.error(
                    "Line %s rejected: %s - %s",
                    line_no,
                    error_type,
                    error
                )

                self.rejected.append({
                    "line_no": line_no,
                    "error_type": error_type,
                    "reason": str(error)
                })

            else:

                self.seen_ids.add(record["order_id"])
                good_rows.append(record)

        return good_rows


# ==========================================
# 4. CSV LOADER
# ==========================================

class CsvLoader(Loader):
    """Save clean records into CSV."""

    def __init__(self, file_path):
        self.file_path = file_path

    def load(self, data):

        fieldnames = [
            "order_id",
            "order_date",
            "customer_name",
            "item_name",
            "quantity",
            "amount",
            "payment",
            "status"
        ]

        with open(
            self.file_path,
            "w",
            encoding="utf-8",
            newline=""
        ) as file:

            writer = csv.DictWriter(
                file,
                fieldnames=fieldnames
            )

            writer.writeheader()
            writer.writerows(data)

        print(f"Clean CSV saved: {self.file_path}")


# ==========================================
# 5. REJECT LOADER
# ==========================================

class RejectLoader(Loader):
    """Save rejected records into CSV."""

    def __init__(self, file_path):
        self.file_path = file_path

    def load(self, data):

        fieldnames = [
            "line_no",
            "error_type",
            "reason"
        ]

        with open(
            self.file_path,
            "w",
            encoding="utf-8",
            newline=""
        ) as file:

            writer = csv.DictWriter(
                file,
                fieldnames=fieldnames
            )

            writer.writeheader()
            writer.writerows(data)

        print(f"Rejected CSV saved: {self.file_path}")


# ==========================================
# 6. PIPELINE
# ==========================================

class Pipeline:
    """Connect extractor, transformer and loaders."""

    def __init__(
        self,
        extractor,
        transformer,
        loaders,
        reject_loader
    ):

        self.extractor = extractor
        self.transformer = transformer
        self.loaders = loaders
        self.reject_loader = reject_loader

    def run(self):

        rows = self.extractor.extract()
        good_rows = self.transformer.transform(rows)

        for loader in self.loaders:
            loader.load(good_rows)

        self.reject_loader.load(self.transformer.rejected)
        self.print_summary(good_rows)

    def print_summary(self, good_rows):

        total_rows = self.extractor.rows_read
        good_count = len(good_rows)
        rejected_count = len(self.transformer.rejected)

        cancelled_count = sum(
            1 for row in good_rows
            if row["status"] == "cancelled"
        )

        sales_amount = sum(
            row["amount"]
            for row in good_rows
            if row["status"] != "cancelled"
        )

        failure_rate = (
            rejected_count / total_rows * 100
            if total_rows else 0
        )

        print("\n========== ETL PIPELINE REPORT ==========\n")

        print(f"Total rows     : {total_rows}")
        print(
            f"Good rows      : {good_count} "
            f"(of which cancelled: {cancelled_count})"
        )
        print(f"Rejected rows  : {rejected_count}")
        print(f"Sales amount   : Tk {sales_amount:.2f}")
        print(f"Failure rate   : {failure_rate:.1f}% (limit 5%)")

        if failure_rate > 5:
            print("-> ABOVE LIMIT - check before publishing")
            logger.warning(
                "Failure rate %.1f%% is above 5%%",
                failure_rate
            )
        else:
            print("-> WITHIN LIMIT")


# ==========================================
# 7. TRANSIENT ERROR
# ==========================================

class TransientError(Exception):
    """Temporary error that may succeed on retry."""
    pass


# ==========================================
# 8. FLAKY CSV EXTRACTOR
# ==========================================

class FlakyCsvExtractor(CsvExtractor):
    """Fail twice, then extract successfully."""

    def __init__(self, file_path):
        super().__init__(file_path)
        self.attempts = 0

    def extract(self):

        self.attempts += 1

        if self.attempts <= 2:
            raise TransientError(
                "network drive not available"
            )

        return super().extract()


# ==========================================
# 9. RETRYING EXTRACTOR
# ==========================================

class RetryingExtractor(Extractor):
    """Retry extraction with exponential backoff."""

    def __init__(self, inner, max_attempts=4):

        self.inner = inner
        self.max_attempts = max_attempts
        self.rows_read = 0

    def extract(self):

        for attempt in range(1, self.max_attempts + 1):

            try:

                rows = self.inner.extract()

                self.rows_read = self.inner.rows_read

                return rows

            except TransientError as error:

                if attempt == self.max_attempts:

                    logger.error(
                        "All %s attempts failed: %s",
                        self.max_attempts,
                        error
                    )

                    raise

                delay = 0.1 * (2 ** (attempt - 1))

                logger.warning(
                    "Attempt %s failed (%s) - retrying in %.1f s",
                    attempt,
                    error,
                    delay
                )

                time.sleep(delay)


# ==========================================
# 10. JSON LOADER
# ==========================================

class JsonLoader(Loader):
    """Save clean records into JSON."""

    def __init__(self, file_path):
        self.file_path = file_path

    def load(self, data):

        with open(
            self.file_path,
            "w",
            encoding="utf-8"
        ) as file:

            json.dump(
                data,
                file,
                indent=4,
                ensure_ascii=False
            )

        print(f"JSON saved: {self.file_path}")


# ==========================================
# 11. MAIN EXECUTION
# ==========================================

if __name__ == "__main__":

    BASE_DIR = Path(__file__).parent
    OUTPUT_DIR = BASE_DIR / "output"

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    input_file = BASE_DIR / "sales_week3_dirty.csv"

    clean_file = OUTPUT_DIR / "orders_week3_clean.csv"
    rejected_file = OUTPUT_DIR / "rejected.csv"
    json_file = OUTPUT_DIR / "orders_week3_clean.json"

    # Create Flaky Extractor
    flaky_extractor = FlakyCsvExtractor(input_file)

    # Wrap with Retrying Extractor
    extractor = RetryingExtractor(flaky_extractor)

    # Create Transformer
    transformer = WeekTransformer()

    # Create Loaders
    csv_loader = CsvLoader(clean_file)
    json_loader = JsonLoader(json_file)
    reject_loader = RejectLoader(rejected_file)

    # Create Pipeline
    pipeline = Pipeline(
        extractor=extractor,
        transformer=transformer,
        loaders=[csv_loader, json_loader],
        reject_loader=reject_loader
    )

    # Run Pipeline
    pipeline.run()

    # Level 3 Summary
    print(
        f"\nLevel 3: {extractor.rows_read} rows read "
        f"after {flaky_extractor.attempts} attempts, "
        f"{len(transformer.seen_ids)} good rows"
    )


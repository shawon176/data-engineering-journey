
import argparse
import csv
import logging
import os
import sys
from datetime import date

import yaml
from dotenv import load_dotenv


VERSION = "0.2.0"

DEFAULTS = {
    "source": "module-06/data/sales_week3.csv",
    "top": 5,
    "by": "revenue",
    "group": "item",
    "include_cancelled": False,
    "log_level": "WARNING",
}

COLUMNS = [
    "order_id",
    "order_date",
    "customer_name",
    "item_name",
    "quantity",
    "amount",
    "payment",
    "status",
]

GROUP_COLUMN = {
    "item": "item_name",
    "customer": "customer_name",
    "payment": "payment",
}

ENV_MAPPING = {
    "source": "REPORT_SOURCE",
    "top": "REPORT_TOP",
    "by": "REPORT_BY",
    "group": "REPORT_GROUP",
    "include_cancelled": "REPORT_INCLUDE_CANCELLED",
    "log_level": "REPORT_LOG_LEVEL",
}

log = logging.getLogger("report")


class BadRecordError(Exception):
    """This row cannot be used."""


def setup_logging(level_name):
    log.setLevel(logging.DEBUG)
    log.handlers.clear()

    handler = logging.StreamHandler()
    handler.setLevel(getattr(logging, level_name))
    handler.setFormatter(
        logging.Formatter("   %(levelname)-8s %(message)s")
    )

    log.addHandler(handler)


def parse_bool(value):
    if isinstance(value, bool):
        return value

    value = str(value).strip().lower()

    if value in ("true", "1", "yes", "on"):
        return True

    if value in ("false", "0", "no", "off"):
        return False

    raise ValueError(f"invalid boolean value: {value!r}")


def load_config(config_path):
    config_dir = os.path.dirname(os.path.abspath(config_path))
    env_path = os.path.join(config_dir, ".env")

    load_dotenv(env_path)

    if not os.path.exists(config_path):
        raise FileNotFoundError(
            f"config file not found: {config_path}"
        )

    with open(config_path, encoding="utf-8") as file:
        config = yaml.safe_load(file) or {}

    if not isinstance(config, dict):
        raise ValueError("config.yaml must contain a YAML mapping")

    allowed_keys = {
    "source",
    "top",
    "by",
    "group",
    "include_cancelled",
    "log_level",
    }
    unknown_keys = set(config) - allowed_keys

    if unknown_keys:
        raise ValueError(
            f"unknown config keys: {', '.join(sorted(unknown_keys))}"
        )

    return config


def resolve_settings(args):
    settings = dict(DEFAULTS)
    origins = {
        key: "default"
        for key in settings
    }

    # 1. Load YAML configuration
    yaml_config = load_config(args.config)

    for key, value in yaml_config.items():
        settings[key] = value
        origins[key] = "YAML"

    # 2. Environment variables override YAML
    for key, env_name in ENV_MAPPING.items():
        env_value = os.getenv(env_name)

        if env_value is not None:
            if key == "top":
                try:
                    env_value = int(env_value)
                except ValueError as err:
                    raise ValueError(
                        f"{env_name} must be an integer"
                    ) from err

            elif key == "include_cancelled":
                env_value = parse_bool(env_value)

            settings[key] = env_value
            origins[key] = "environment"

    # 3. CLI arguments override environment
    cli_values = {
        "source": args.source,
        "top": args.top,
        "by": args.by,
        "group": args.group,
        "include_cancelled": args.include_cancelled,
        "log_level": args.log_level,
    }

    for key, value in cli_values.items():
        if value is not None:
            settings[key] = value
            origins[key] = "CLI"

    validate_settings(settings)

    return settings, origins


def validate_settings(settings):
    if not isinstance(settings["source"], str) or not settings["source"].strip():
        raise ValueError("source must be a non-empty path")

    if isinstance(settings["top"], bool):
        raise ValueError("top must be a positive integer")

    try:
        settings["top"] = int(settings["top"])
    except (ValueError, TypeError) as err:
        raise ValueError("top must be an integer") from err

    if settings["top"] < 1:
        raise ValueError("top must be greater than zero")

    if settings["by"] not in ("revenue", "quantity"):
        raise ValueError("by must be revenue or quantity")

    if settings["group"] not in ("item", "customer", "payment"):
        raise ValueError("group must be item, customer or payment")

    settings["include_cancelled"] = parse_bool(
        settings["include_cancelled"]
    )

    if settings["log_level"] not in (
        "DEBUG", "INFO", "WARNING", "ERROR"
    ):
        raise ValueError("invalid log level")


def mask_api_key(api_key):
    if not api_key:
        return "not set"

    if len(api_key) <= 11:
        return "*" * len(api_key)

    return api_key[:7] + "..." + api_key[-4:]


def parse_row(row):
    if len(row) != len(COLUMNS):
        raise BadRecordError(
            f"expected {len(COLUMNS)} fields, got {len(row)}"
        )

    rec = {}

    for name, value in zip(COLUMNS, row):
        rec[name] = value.strip()

    if not rec["order_id"]:
        raise BadRecordError("order_id is empty")

    try:
        date.fromisoformat(rec["order_date"])
    except ValueError as err:
        raise BadRecordError(
            f"bad date: {rec['order_date']!r}"
        ) from err

    try:
        rec["quantity"] = int(rec["quantity"])
    except ValueError as err:
        raise BadRecordError(
            f"quantity is not a number: {rec['quantity']!r}"
        ) from err

    if rec["quantity"] <= 0:
        raise BadRecordError(
            f"quantity is zero or negative: {rec['quantity']}"
        )

    try:
        rec["amount"] = float(rec["amount"])
    except ValueError as err:
        raise BadRecordError(
            f"amount is not a number: {rec['amount']!r}"
        ) from err

    return rec


def read_rows(path, include_cancelled=False):
    with open(path, encoding="utf-8", newline="") as file:
        rows = list(csv.reader(file))

    kept = []
    dropped = 0
    cancelled = 0

    for offset, row in enumerate(rows[1:]):
        line_no = offset + 2

        try:
            rec = parse_row(row)

        except BadRecordError as err:
            dropped += 1
            log.error("line %d dropped — %s", line_no, err)
            continue

        if rec["status"].lower() != "delivered":
            cancelled += 1

            if not include_cancelled:
                continue

        kept.append(rec)

    return kept, dropped, cancelled


def rank(records, group, by, top):
    totals = {}
    column = GROUP_COLUMN[group]

    for rec in records:
        key = rec[column]

        if by == "revenue":
            value = rec["amount"]
        else:
            value = rec["quantity"]

        totals[key] = totals.get(key, 0) + value

    pairs = []

    for key, value in totals.items():
        if by == "revenue":
            value = round(value, 2)

        pairs.append((key, value))

    pairs.sort(key=lambda pair: (-pair[1], pair[0]))

    return pairs[:top]


def as_table(pairs, group, by):
    lines = [f"{'rank':>4}  {group:<22}{by:>9}"]

    for index, (name, value) in enumerate(pairs, start=1):
        if by == "revenue":
            cell = f"{value:>9.2f}"
        else:
            cell = f"{value:>9d}"

        lines.append(f"{index:>4}  {name:<22}{cell}")

    return "\n".join(lines)


def build_parser():
    parser = argparse.ArgumentParser(
        prog="report.py",
        description="Rank ThelaGari sales by revenue or quantity.",
    )

    parser.add_argument(
        "--config",
        default="week-06/config.yaml",
        help="YAML configuration file",
    )

    parser.add_argument("--source", help="CSV file path")

    parser.add_argument(
        "--top",
        type=int,
        help="How many results to show",
    )

    parser.add_argument(
        "--by",
        choices=["revenue", "quantity"],
        help="What to rank by",
    )

    parser.add_argument(
        "--group",
        choices=["item", "customer", "payment"],
        help="What to group by",
    )

    parser.add_argument(
        "--include-cancelled",
        action="store_true",
        default=None,
        help="Include cancelled orders",
    )

    parser.add_argument(
        "--log-level",
        choices=["DEBUG", "INFO", "WARNING", "ERROR"],
        help="Logging level",
    )

    parser.add_argument(
        "--version",
        action="version",
        version="ThelaGari report " + VERSION,
    )

    return parser


def main(argv=None):
    args = build_parser().parse_args(argv)

    try:
        settings, origins = resolve_settings(args)

        setup_logging(settings["log_level"])

        for key, value in settings.items():
            log.debug(
                "Setting %-18s = %-30s [from %s]",
                key,
                value,
                origins[key],
            )

        api_key = os.getenv("THELAGARI_API_KEY")
        print("API key:", mask_api_key(api_key))

        source = settings["source"]

        if not os.path.exists(source):
            print(
                "source file not found: " + source,
                file=sys.stderr,
            )
            return 2

        records, dropped, cancelled = read_rows(
            source,
            include_cancelled=settings["include_cancelled"],
        )

        pairs = rank(
            records,
            settings["group"],
            settings["by"],
            settings["top"],
        )

        table = as_table(
            pairs,
            settings["group"],
            settings["by"],
        )

        total = round(
            sum(rec["amount"] for rec in records),
            2,
        )

        print(table)

        print(
            f"\n{len(records)} rows counted · {dropped} dropped · "
            f"{cancelled} cancelled · total BDT {total:.2f}"
        )

        return 0

    except (ValueError, FileNotFoundError, yaml.YAMLError) as err:
        print(f"configuration error: {err}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())


def clean_amount(text):
    return float(text.strip().replace("৳", "").replace(",", ""))


def taka(amount):
    return f"৳{amount:.2f}"


def read_lines(path):
    with open(path, encoding="utf-8") as fh:
        return fh.read().strip().split("\n")

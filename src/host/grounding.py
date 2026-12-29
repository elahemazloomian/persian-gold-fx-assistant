"""Check that every number the model puts into a calculation really comes from the user's question."""
import re

DIGITS = str.maketrans("۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩٫", "01234567890123456789.")
UNITS = {"هزار": 10**3, "میلیون": 10**6, "میلیارد": 10**9}
NUMBER = re.compile(r"(\d+(?:\.\d+)?)\s*(هزار|میلیون|میلیارد)?")


def numbers_in(text):
    """'۳ میلیون و ۵۰۰ هزار' gives 3000000, 500000 and their sum 3500000."""
    text = re.sub(r"(?<=\d)[,٬](?=\d{3})", "", text.translate(DIGITS))
    found, previous = set(), None  # previous = (total, unit, end position)
    for match in NUMBER.finditer(text):
        unit = UNITS.get(match.group(2), 1)
        value = float(match.group(1)) * unit
        found.update({float(match.group(1)), value})
        if previous and unit < previous[1] and unit > 1 and text[previous[2]:match.start()].strip() == "و":
            value += previous[0]
            found.add(value)
        previous = (value, unit, match.end())
    return found


def ungrounded(inputs, question):
    allowed = numbers_in(question) | {0.0}
    return [name for name, value in inputs.items() if float(value) not in allowed]

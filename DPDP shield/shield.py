import re


# Patterns are stored here so we can use the same ones
# for both masking and counting.

PHONE_PATTERN = re.compile(
    r"(?<!\d)"
    r"(?:\+91[ -]?)?"
    r"(?:"
    r"[6-9][0-9]{4}[ -]?[0-9]{5}"
    r"|"
    r"[6-9][0-9][ -][0-9]{3}[ -][0-9]{5}"
    r"|"
    r"[6-9][0-9]{2}[ -][0-9]{3}[ -][0-9]{4}"
    r")"
    r"(?!\d)"
)

EMAIL_PATTERN = re.compile(
    r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}"
)

UPI_PATTERN = re.compile(
    r"(?<![A-Za-z0-9._%+@-])"
    r"[A-Za-z0-9][A-Za-z0-9._-]*"
    r"@[A-Za-z][A-Za-z0-9]*(?:\.[A-Za-z0-9]+)*"
    r"(?![A-Za-z0-9_@-])"
)

PAN_PATTERN = re.compile(
    r"(?<![A-Za-z0-9])[A-Z]{5}[0-9]{4}[A-Z](?![A-Za-z0-9])",
    flags=re.IGNORECASE
)

AADHAAR_PATTERN = re.compile(
    r"(?<!\d)[2-9][0-9]{3}(?:[ -]?[0-9]{4}){2}(?!\d)"
)

NAME_PATTERN = re.compile(
    r"(\b(?:my name is|name:)[ \t]+)"
    r"([A-Za-z]+(?:[-'][A-Za-z]+)*)"
    r"(?=[ \t]*(?:[,.!?;\n]|$))",
    flags=re.IGNORECASE
)


def mask_phone_numbers(message):
    return PHONE_PATTERN.sub("[PHONE]", message)


def mask_emails(message):
    return EMAIL_PATTERN.sub("[EMAIL]", message)


def mask_upi_ids(message):
    return UPI_PATTERN.sub("[UPI]", message)


def mask_pan_numbers(message):
    return PAN_PATTERN.sub("[PAN]", message)


def mask_aadhaar_numbers(message):
    return AADHAAR_PATTERN.sub("[AADHAAR]", message)


def mask_labeled_names(message):
    return NAME_PATTERN.sub(r"\1[NAME]", message)


def mask_personal_info_with_report(message):
    """
    Mask text and return:
    1. The masked text
    2. The number of replacements made by each rule
    """

    rules = [
        ("EMAIL", EMAIL_PATTERN, "[EMAIL]"),
        ("UPI", UPI_PATTERN, "[UPI]"),
        ("PAN", PAN_PATTERN, "[PAN]"),
        ("AADHAAR", AADHAAR_PATTERN, "[AADHAAR]"),
        ("PHONE", PHONE_PATTERN, "[PHONE]"),
        ("NAME", NAME_PATTERN, r"\1[NAME]"),
    ]

    report = {}

    for label, pattern, replacement in rules:
        message, count = pattern.subn(replacement, message)
        report[label] = count

    return message, report


def mask_personal_info(message):
    """
    Keep the original function available for the GUI
    and our existing tests.
    """
    masked_message, _ = mask_personal_info_with_report(message)
    return masked_message


if __name__ == "__main__":
    # Fictional examples for testing only.
    message = (
        "My name is Alex. "
        "Email: test@example.com, "
        "Phone: 987 654 3210"
    )

    masked_message, report = mask_personal_info_with_report(message)

    print("Masked message:")
    print(masked_message)

    print("\nMasking report:")
    for category, count in report.items():
        print(f"{category}: {count}")
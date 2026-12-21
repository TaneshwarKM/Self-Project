import re


def mask_phone_numbers(message):
    # A pattern for a few common Indian mobile-number formats.
    phone_pattern = r"(?<!\d)(?:\+91[ -]?)?[6-9][0-9]{4}[ -]?[0-9]{5}(?!\d)"

    # Replace matching numbers with [PHONE].
    return re.sub(phone_pattern, "[PHONE]", message)


# Fictional examples for testing.
message_1 = "My phone number is 98765 43210."
message_2 = "Contact me at +91-9876543210."

print(mask_phone_numbers(message_1))
print(mask_phone_numbers(message_2))
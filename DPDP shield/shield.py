import re


def mask_phone_numbers(message):
    phone_pattern = r"(?<!\d)(?:\+91[ -]?)?[6-9][0-9]{4}[ -]?[0-9]{5}(?!\d)"
    return re.sub(phone_pattern, "[PHONE]", message)


def mask_emails(message):
    email_pattern = r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}"
    return re.sub(email_pattern, "[EMAIL]", message)

def mask_upi_ids(message):
    upi_pattern = (
        r"(?<![A-Za-z0-9._%+@-])"
        r"[A-Za-z0-9][A-Za-z0-9._-]*"
        r"@[A-Za-z][A-Za-z0-9]*(?:\.[A-Za-z0-9]+)*"
        r"(?![A-Za-z0-9_@-])"
    )
    return re.sub(upi_pattern, "[UPI]", message)

def mask_personal_info(message):
    # Mask longer or more specific patterns before phone numbers.
    message = mask_emails(message)
    message = mask_upi_ids(message)
    message = mask_pan_numbers(message)
    message = mask_aadhaar_numbers(message)
    message = mask_phone_numbers(message)
    return message


def mask_pan_numbers(message):
    pan_pattern = r"(?<![A-Za-z0-9])[A-Z]{5}[0-9]{4}[A-Z](?![A-Za-z0-9])"
    return re.sub(pan_pattern, "[PAN]", message, flags=re.IGNORECASE)


def mask_aadhaar_numbers(message):
    aadhaar_pattern = r"(?<!\d)[2-9][0-9]{3}(?:[ -]?[0-9]{4}){2}(?!\d)"
    return re.sub(aadhaar_pattern, "[AADHAAR]", message)


def mask_personal_info(message):
    # Mask longer or more specific patterns before phone numbers.
    message = mask_emails(message)
    message = mask_pan_numbers(message)
    message = mask_aadhaar_numbers(message)
    message = mask_phone_numbers(message)

    return message


if __name__ == "__main__":
    # Fictional examples for testing only.
    message = (
        "Email: test@example.com, "
        "Phone: 98765 43210, "
        "PAN: ABCDE1234F, "
        "Aadhaar: 2345 6789 0123"
    )

    print(mask_personal_info(message))
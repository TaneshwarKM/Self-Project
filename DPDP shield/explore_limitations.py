from shield import mask_personal_info


# Fictional examples for testing only.
examples = [
    ("Phone format we support", "Call 98765 43210"),
    ("Different phone spacing", "Call 98 765 43210"),
    ("UPI-like ID", "Pay user@bank"),
    ("Order reference", "Order reference: 234567890123"),
]


for label, message in examples:
    print(f"\n{label}")
    print("Input: ", message)
    print("Output:", mask_personal_info(message))
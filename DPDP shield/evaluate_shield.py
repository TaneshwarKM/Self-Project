from shield import mask_personal_info


# These examples are fictional and are only for testing.
# "expected" means what we would ideally like the app to produce.

examples = [
    {
        "name": "Email",
        "input": "Email test@example.com",
        "expected": "Email [EMAIL]",
    },
    {
        "name": "Phone number",
        "input": "Call 98765 43210",
        "expected": "Call [PHONE]",
    },
    {
        "name": "Phone with different spacing",
        "input": "Call 98 765 43210",
        "expected": "Call [PHONE]",
    },
    {
        "name": "UPI-like ID",
        "input": "Pay user@bank",
        "expected": "Pay [UPI]",
    },
    {
        "name": "PAN-like number",
        "input": "PAN ABCDE1234F",
        "expected": "PAN [PAN]",
    },
    {
        "name": "Aadhaar-like number",
        "input": "Aadhaar 2345 6789 0123",
        "expected": "Aadhaar [AADHAAR]",
    },
    {
        "name": "Email and phone together",
        "input": "Email test@example.com or call 98765 43210",
        "expected": "Email [EMAIL] or call [PHONE]",
    },
    {
        "name": "Text without personal information",
        "input": "The meeting is tomorrow.",
        "expected": "The meeting is tomorrow.",
    },
    {
        "name": "Order reference is not Aadhaar",
        "input": "Order reference: 234567890123",
        "expected": "Order reference: 234567890123",
    },
    {
        "name": "Another phone spacing format",
        "input": "Call 987 654 3210",
        "expected": "Call [PHONE]",
    },
    {
        "name": "Person's name",
        "input": "My name is Alex",
        "expected": "My name is [NAME]",
    },
]


passed = 0

for example in examples:
    actual = mask_personal_info(example["input"])

    if actual == example["expected"]:
        passed += 1
        print(f"PASS: {example['name']}")
    else:
        print(f"NEEDS WORK: {example['name']}")
        print(f"  Input:    {example['input']}")
        print(f"  Expected: {example['expected']}")
        print(f"  Actual:   {actual}")
        print()

print(f"\nResults: {passed}/{len(examples)} examples matched.")
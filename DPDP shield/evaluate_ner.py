import sys
import spacy

# Use the model name supplied in the command, or the small model by default.
model_name = sys.argv[1] if len(sys.argv) > 1 else "en_core_web_sm"

print(f"Evaluating model: {model_name}")
nlp = spacy.load(model_name)

# Fictional examples. The lists contain the names we expect to find.
test_cases = [
    {
        "text": "My name is Priya Sharma and I live in Delhi.",
        "expected_names": ["Priya Sharma"],
    },
    {
        "text": "Rahul works at Invariance Automation.",
        "expected_names": ["Rahul"],
    },
    {
        "text": "Contact Alex at alex@example.com.",
        "expected_names": ["Alex"],
    },
    {
        "text": "Ananya Gupta sent a message to Rohan Mehta.",
        "expected_names": ["Ananya Gupta", "Rohan Mehta"],
    },
    {
        "text": "The meeting is scheduled for Monday in Delhi.",
        "expected_names": [],
    },
    {
        "text": "The support ticket has been closed.",
        "expected_names": [],
    },
]

correct = 0
missed = 0
false_alarms = 0

for number, case in enumerate(test_cases, start=1):
    text = case["text"]
    doc = nlp(text)

    # Store the character positions of each expected name.
    expected_spans = set()
    for name in case["expected_names"]:
        start = text.index(name)
        expected_spans.add((start, start + len(name)))

    # Store positions of entities that the model labels PERSON.
    predicted_spans = {
        (entity.start_char, entity.end_char)
        for entity in doc.ents
        if entity.label_ == "PERSON"
    }

    matched = expected_spans & predicted_spans
    missed_spans = expected_spans - predicted_spans
    false_spans = predicted_spans - expected_spans

    correct += len(matched)
    missed += len(missed_spans)
    false_alarms += len(false_spans)

    print(f"\nExample {number}: {text}")
    print("Expected:", case["expected_names"])
    print("Detected:", [text[start:end] for start, end in sorted(predicted_spans)])
    print("Missed:", [text[start:end] for start, end in sorted(missed_spans)])
    print("False alarms:", [text[start:end] for start, end in sorted(false_spans)])

print("\n--- SUMMARY ---")
print(f"Correct detections: {correct}")
print(f"Missed names:       {missed}")
print(f"False alarms:       {false_alarms}")

# Recall: Of the names in our examples, how many did we find?
total_expected = correct + missed
if total_expected:
    print(f"Name recall:        {correct / total_expected:.1%}")

# Precision: Of the model's PERSON predictions, how many were correct?
total_predicted = correct + false_alarms
if total_predicted:
    print(f"Name precision:     {correct / total_predicted:.1%}")
else:
    print("Name precision:     Not defined (no names predicted)")
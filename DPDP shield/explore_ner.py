import spacy

# Load the pre-trained English language model.
nlp = spacy.load("en_core_web_sm")

# Use fictional examples for testing.
examples = [
    "My name is Priya Sharma and I live in Delhi.",
    "Rahul works at Invariance Automation.",
    "Contact Alex at alex@example.com.",
]

for text in examples:
    print("\nINPUT:", text)

    # The model processes the text and identifies possible entities.
    doc = nlp(text)

    if not doc.ents:
        print("No entities detected.")
        continue

    print("DETECTED ENTITIES:")
    for entity in doc.ents:
        print(f"  Text: {entity.text}")
        print(f"  Type: {entity.label_}")
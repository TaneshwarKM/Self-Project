from shield import mask_personal_info_with_report


def mask_with_ai(message, nlp):
    """
    Mask names suggested by the NER model, then apply
    the existing rule-based masking system.

    Returns:
        masked_text: final masked text
        report: counts from the existing rules
        suggested_names: names identified by the model
    """

    # Analyze the original text before changing it.
    doc = nlp(message)

    person_entities = [
        entity
        for entity in doc.ents
        if entity.label_ == "PERSON"
    ]

    suggested_names = [entity.text for entity in person_entities]

    # Replace from right to left so earlier character positions
    # remain correct after each replacement.
    ai_masked_text = message

    for entity in reversed(person_entities):
        ai_masked_text = (
            ai_masked_text[:entity.start_char]
            + "[NAME]"
            + ai_masked_text[entity.end_char:]
        )

    # Apply the existing email, phone and other masking rules.
    masked_text, report = mask_personal_info_with_report(ai_masked_text)

    return masked_text, report, suggested_names


if __name__ == "__main__":
    import spacy

    # Load the model once when the program starts.
    nlp = spacy.load("en_core_web_md")

    # Fictional example for testing.
    message = (
        "Priya Sharma lives in Delhi. "
        "Contact her at priya@example.com or 98765 43210."
    )

    masked_text, report, suggested_names = mask_with_ai(message, nlp)

    print("ORIGINAL:")
    print(message)

    print("\nAI-SUGGESTED NAMES:")
    print(suggested_names)

    print("\nMASKED TEXT:")
    print(masked_text)

    print("\nREPLACEMENT COUNTS:")
    print(f"AI name suggestions: {len(suggested_names)}")

    for category, count in report.items():
        print(f"Rule-based {category}: {count}")
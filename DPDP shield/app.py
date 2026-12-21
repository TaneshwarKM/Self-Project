from shield import mask_personal_info


def main():
    print("=== Privacy Shield for AI ===")
    print("Use fictional data only.")
    print("Type 'quit' to exit.")

    while True:
        try:
            message = input("\nEnter a message: ")
        except (EOFError, KeyboardInterrupt):
            print("\nGoodbye!")
            break

        if message.strip().lower() == "quit":
            print("Goodbye!")
            break

        masked_message = mask_personal_info(message)
        print("Masked message:", masked_message)


if __name__ == "__main__":
    main()
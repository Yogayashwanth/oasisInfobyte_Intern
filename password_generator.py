import random
import string


def generate_password(length, use_letters, use_numbers, use_symbols):
    characters = ""

    if use_letters:
        characters += string.ascii_letters   # a-z + A-Z
    if use_numbers:
        characters += string.digits          # 0-9
    if use_symbols:
        characters += string.punctuation     # !@#$%^&*...

    if not characters:
        return None

    password = ''.join(random.choice(characters) for _ in range(length))
    return password


def main():
    print("=== Password Generator ===")

    try:
        length = int(input("Enter password length: "))
        if length <= 0:
            print("Password length must be greater than 0.")
            return

        print("\nInclude the following character types? (y/n)")
        use_letters = input("Letters (a-z, A-Z): ").lower() == 'y'
        use_numbers = input("Numbers (0-9): ").lower() == 'y'
        use_symbols = input("Symbols (!@#$...): ").lower() == 'y'

        password = generate_password(length, use_letters, use_numbers, use_symbols)

        if password:
            print("\nGenerated Password:", password)
        else:
            print("\nYou must select at least one character type.")

    except ValueError:
        print("Please enter valid numeric input.")


if __name__ == "__main__":
    main()

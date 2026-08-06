# Oasis Infobyte Python Internship
# Task 3: Random Password Generator

import random
import string

def generate_password():
    print("=======================================")
    print("      RANDOM PASSWORD GENERATOR        ")
    print("=======================================")
    
    while True:
        # Get password length from user
        length_input = input("\nEnter desired password length (minimum 8): ").strip()
        
        try:
            length = int(length_input)
            
            # Rule: Password length must be at least 8 characters
            if length < 8:
                print("Error: Password length must be 8 or more characters.")
                continue
        except ValueError:
            print("Error: Please enter a valid number for the length.")
            continue
            
        # Get character type preferences from user
        print("\nChoose which character types to include:")
        include_upper = input("Include uppercase letters (A-Z)? (yes/no): ").strip().lower() in ['yes', 'y']
        include_lower = input("Include lowercase letters (a-z)? (yes/no): ").strip().lower() in ['yes', 'y']
        include_nums  = input("Include numbers (0-9)? (yes/no): ").strip().lower() in ['yes', 'y']
        include_syms  = input("Include symbols (!@#$...)? (yes/no): ").strip().lower() in ['yes', 'y']
        
        # Count how many categories are selected
        categories_selected = 0
        char_pool = ""
        
        if include_upper:
            char_pool += string.ascii_uppercase
            categories_selected += 1
        if include_lower:
            char_pool += string.ascii_lowercase
            categories_selected += 1
        if include_nums:
            char_pool += string.digits
            categories_selected += 1
        if include_syms:
            char_pool += string.punctuation
            categories_selected += 1
            
        # Rule: Must select at least 2 character types
        if categories_selected < 2:
            print("\nError: You must choose at least 2 character types to build a secure password.")
            continue
            
        # Generate the password by picking random characters from the pool
        password_chars = []
        for i in range(length):
            random_char = random.choice(char_pool)
            password_chars.append(random_char)
            
        # Combine the characters into a single string
        password = "".join(password_chars)
        
        # Display the generated password
        print("-" * 45)
        print(f"Your generated password is: {password}")
        print("-" * 45)
        
        # Ask if the user wants to generate another one
        choice = input("\nGenerate another password? (yes/no): ").strip().lower()
        if choice not in ['yes', 'y']:
            print("Thank you for using the Password Generator! Goodbye.")
            break

if __name__ == "__main__":
    generate_password()

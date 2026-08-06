# Oasis Infobyte Python Internship
# Task 2: BMI Calculator

def calculate_bmi():
    print("=======================================")
    print("        WELCOME TO BMI CALCULATOR      ")
    print("=======================================")
    
    while True:
        # Get weight from user
        weight_input = input("\nEnter your weight in kilograms (e.g. 70) or type 'q' to quit: ").strip()
        
        # Check if user wants to exit
        if weight_input.lower() == 'q':
            print("Thank you for using the BMI Calculator! Goodbye.")
            break
            
        # Get height from user
        height_input = input("Enter your height in meters (e.g. 1.75): ").strip()
        
        try:
            # Convert input text to decimal numbers
            weight = float(weight_input)
            height = float(height_input)
            
            # Simple validation: height and weight must be positive numbers
            if weight <= 0 or height <= 0:
                print("Error: Weight and height must be greater than zero. Please try again.")
                continue
                
            # BMI calculation formula: weight / (height * height)
            bmi = weight / (height ** 2)
            
            # Round BMI value to 2 decimal places
            bmi = round(bmi, 2)
            
            # Classify BMI into categories based on standard rules
            if bmi < 18.5:
                category = "Underweight"
            elif 18.5 <= bmi < 25.0:
                category = "Normal Weight"
            elif 25.0 <= bmi < 30.0:
                category = "Overweight"
            else:
                category = "Obese"
                
            # Print results to the user
            print("-" * 35)
            print(f"Your calculated BMI is: {bmi}")
            print(f"Health Category: {category}")
            print("-" * 35)
            
        except ValueError:
            # Catch errors if user typed non-numeric characters
            print("Error: Invalid input. Please enter valid numeric values for weight and height.")
            
        # Ask user if they want to calculate again
        choice = input("\nWould you like to calculate another BMI? (yes/no): ").strip().lower()
        if choice not in ['yes', 'y']:
            print("Thank you for using the BMI Calculator! Goodbye.")
            break

if __name__ == "__main__":
    calculate_bmi()
# Updated

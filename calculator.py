
import math

def calculator():
    print("==============================")
    print("      SCIENTIFIC CALCULATOR")
    print("==============================")

    while True:
        print("\nSelect an operation:")
        print("1. Addition (+)")
        print("2. Subtraction (-)")
        print("3. Multiplication (*)")
        print("4. Division (/)")
        print("5. Power")
        print("6. Square Root")
        print("7. Sine")
        print("8. Cosine")
        print("9. Tangent")
        print("10. Logarithm")
        print("0. Exit")

        choice = input("\nYour choice: ")

        if choice == "0":
            print("Goodbye!")
            break

        try:
            if choice in ["1", "2", "3", "4", "5"]:
                a = float(input("Enter first number: "))
                b = float(input("Enter second number: "))

                if choice == "1":
                    result = a + b
                elif choice == "2":
                    result = a - b
                elif choice == "3":
                    result = a * b
                elif choice == "4":
                    if b == 0:
                        print("Cannot divide by zero!")
                        continue
                    result = a / b
                else:
                    result = a ** b

            elif choice == "6":
                a = float(input("Enter number: "))
                if a < 0:
                    print("Invalid input!")
                    continue
                result = math.sqrt(a)

            elif choice in ["7", "8", "9"]:
                a = float(input("Enter angle in degrees: "))
                radians = math.radians(a)

                if choice == "7":
                    result = math.sin(radians)
                elif choice == "8":
                    result = math.cos(radians)
                else:
                    result = math.tan(radians)

            elif choice == "10":
                a = float(input("Enter number: "))
                if a <= 0:
                    print("Number must be positive!")
                    continue
                result = math.log10(a)

            else:
                print("Invalid choice!")
                continue

            print("Result:", result)

        except ValueError:
            print("Please enter a valid number!")

calculator()

import library.lib_integers
from os import system

while True:

    system("clear||cls")

    # print the supported problem types
    print("What type of problem would you like to generate?")
    print("==============================================")
    print("")
    print("1. Addition without carry")
    print("2. Addition with carry")
    print("3. Subtraction without borrow")
    print("4. Subtraction with borrow")

    # check a valid menu choice is selected
    while True:
        print("")
        problem_choice = input("Enter the number of your choice: ")
        if problem_choice in ["1", "2", "3", "4"]:
            break
        else:
            print("Invalid choice. Please select a valid problem type.")

    system("clear||cls")

    # print the supported difficulty levels
    print("Select difficulty level:")
    print("=======================")
    print("")
    print("1. Bronze (1-9)")
    print("2. Silver (10-99)")
    print("3. Gold (100-999)")
    print("")

    # check a valid difficulty level is selected
    while True:
        difficulty_choice = input("Enter the number of your choice: ")
        print("================================")
        if difficulty_choice in ["1", "2", "3"]:
            break
        else:
            print("")
            print("Invalid choice. Please select a valid difficulty level.")

    prob_min, prob_max = library.lib_integers.difficulty_levels[difficulty_choice]

    system("clear||cls")

    while True:
        try:
            print("")
            num_questions = int(input("Enter the number of questions: "))
            if num_questions <= 0:
                print("Please enter a positive integer.")
                continue
            break
        except ValueError:
            print("Invalid input. Please enter a valid integer.")


    question_list = []
    for x in range(num_questions):
        if problem_choice == "1":
            a, b = library.lib_integers.generate_int_addition_no_carry(prob_min, prob_max)
            question_list.append([f"Question {x + 1}: {a} + {b} = ?", a + b,False])
        elif problem_choice == "2":
            a, b = library.lib_integers.generate_int_addition_with_carry(prob_min, prob_max)
            question_list.append([f"Question {x + 1}: {a} + {b} = ?", a + b,False])
        elif problem_choice == "3":
            a, b = library.lib_integers.generate_int_subtraction_no_borrow(prob_min, prob_max)
            question_list.append([f"Question {x + 1}: {a} - {b} = ?", a - b,False])
        elif problem_choice == "4":
            a, b = library.lib_integers.generate_int_subtraction_with_borrow(prob_min, prob_max)
            question_list.append([f"Question {x + 1}: {a} - {b} = ?", a - b,False])
        else:
            print("Invalid problem choice. Exiting.")
            exit(1)

    correct_count = 0
    for question, answer, result in question_list:
        print("")
        print(question)
        user_answer = input("Your answer: ")
        if user_answer.strip() == str(answer):
            print("Correct!")
            correct_count += 1
        else:
            print(f"Incorrect. The correct answer is {answer}.")

    print("")
    print(f"You answered {correct_count} out of {len(question_list)} questions correctly.")

    input("Press Enter to restart...")

import library.lib_integers
import library.lib_worksheet
import os
import webbrowser
from datetime import datetime
from os import system

problem_names = {
    "1": "Addition without carrying",
    "2": "Addition with carrying",
    "3": "Subtraction without borrowing",
    "4": "Subtraction with borrowing",
}
difficulty_names = {"1": "Bronze", "2": "Silver", "3": "Gold"}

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
            op, answer = "+", a + b
        elif problem_choice == "2":
            a, b = library.lib_integers.generate_int_addition_with_carry(prob_min, prob_max)
            op, answer = "+", a + b
        elif problem_choice == "3":
            a, b = library.lib_integers.generate_int_subtraction_no_borrow(prob_min, prob_max)
            op, answer = "-", a - b
        else:
            a, b = library.lib_integers.generate_int_subtraction_with_borrow(prob_min, prob_max)
            op, answer = "-", a - b
        question_list.append(library.lib_worksheet.make_question(a, op, b, answer))

    system("clear||cls")

    # choose how to use the questions
    print("What would you like to do with the questions?")
    print("=============================================")
    print("")
    print("1. Answer them here")
    print("2. Make a worksheet (classroom display and A4 printout)")
    while True:
        print("")
        mode_choice = input("Enter the number of your choice: ")
        if mode_choice in ["1", "2"]:
            break
        print("Invalid choice. Please select 1 or 2.")

    if mode_choice == "2":
        default_title = problem_names[problem_choice]
        print("")
        title = input(f"Worksheet title [{default_title}]: ").strip() or default_title
        subtitle = (f"{difficulty_names[difficulty_choice]} level "
                    f"({prob_min}\u2013{prob_max}) \u00b7 {num_questions} questions")
        page = library.lib_worksheet.build_html(question_list, title, subtitle)

        folder = os.path.join(os.path.dirname(os.path.abspath(__file__)), "worksheets")
        os.makedirs(folder, exist_ok=True)
        filename = datetime.now().strftime("worksheet_%Y%m%d_%H%M%S.html")
        path = os.path.join(folder, filename)
        with open(path, "w", encoding="utf-8") as f:
            f.write(page)

        print("")
        print(f"Worksheet saved to: {path}")
        print("Open it in a web browser to show it to the class, or use 'Print (A4)' to hand it out.")
        try:
            webbrowser.open("file://" + path)
        except Exception:
            pass
        print("")
        input("Press Enter to restart...")
        continue

    correct_count = 0
    for number, q in enumerate(question_list, 1):
        answer = q["answer"]
        print("")
        print(f"Question {number}: {q['text']}")
        user_answer = input("Your answer: ")
        if user_answer.strip() == str(answer):
            print("Correct!")
            correct_count += 1
        else:
            print(f"Incorrect. The correct answer is {answer}.")

    print("")
    print(f"You answered {correct_count} out of {len(question_list)} questions correctly.")

    input("Press Enter to restart...")

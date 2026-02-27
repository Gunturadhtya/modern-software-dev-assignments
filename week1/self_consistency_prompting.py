import os
import re
from collections import Counter
from dotenv import load_dotenv
from ollama import chat

load_dotenv()

NUM_RUNS_TIMES = 5

# TODO: Fill this in! Try to get as close to 100% correctness across all runs as possible.
YOUR_SYSTEM_PROMPT = """
Q: When I was 6 my sister was half my age. Now I’m 70, how old is my sister?
A: When I was 6, my sister was half my age, which is $6 / 2 = 3$ years old. This means she is $6 - 3 = 3$ years younger than me. If I am now 70, she is still 3 years younger than me. So, $70 - 3 = 67$. The answer is 67.

Q: A farmer has 100 apples. He sells 30 apples on Monday. On Tuesday, he gives away half of his remaining apples. How many apples does he have left?
A: The farmer starts with 100 apples. He sells 30, so he has $100 - 30 = 70$ apples left. On Tuesday, he gives away half of the remaining 70 apples, which is $70 / 2 = 35$ apples. This leaves him with $70 - 35 = 35$ apples. The answer is 35.

Q: A rectangular garden has a length of 10 meters and a width that is half the length. What is the total perimeter of the garden?
A: The length is 10 meters. The width is half the length, so the width is $10 / 2 = 5$ meters. The perimeter of a rectangle is calculated as $2 \times (length + width)$. So, the perimeter is $2 \times (10 + 5) = 2 \times 15 = 30$ meters. The answer is 30.

Q: A train departs with 50 passengers. At the first station, 8 people get off and 12 people get on. How many passengers are on the train now?
A: The train starts with 50 people. 8 people get off, leaving $50 - 8 = 42$ people. Then 12 people get on, so there are $42 + 12 = 54$ people. The answer is 54.

Q: If you buy 3 shirts for $15 each and use a $10 discount coupon, how much do you pay in total?
A: 3 shirts at $15 each cost $3 \times 15 = 45$ dollars. Applying the $10$ discount coupon means subtracting 10 from the total: $45 - 10 = 35$ dollars. The answer is 35.
"""

USER_PROMPT = """
Solve this problem, then give the final answer on the last line as "Answer: <number>".

Henry made two stops during his 60-mile bike trip. He first stopped after 20
miles. His second stop was 15 miles before the end of the trip. How many miles
did he travel between his first and second stops?
"""

EXPECTED_OUTPUT = "Answer: 25"


def extract_final_answer(text: str) -> str:
    """Extract the final 'Answer: ...' line from a verbose reasoning trace.

    - Finds the LAST line that starts with 'Answer:' (case-insensitive)
    - Normalizes to 'Answer: <number>' when a number is present
    - Falls back to returning the matched content if no number is detected
    """
    matches = re.findall(r"(?mi)^\s*answer\s*:\s*(.+)\s*$", text)
    if matches:
        value = matches[-1].strip()
        num_match = re.search(r"-?\d+(?:\.\d+)?", value.replace(",", ""))
        if num_match:
            return f"Answer: {num_match.group(0)}"
        return f"Answer: {value}"
    return text.strip()


def test_your_prompt(system_prompt: str) -> bool:
    """Run the prompt NUM_RUNS_TIMES, majority-vote on the extracted 'Answer: ...' lines.

    Prints "SUCCESS" if the majority answer equals EXPECTED_OUTPUT.
    """
    answers: list[str] = []
    for idx in range(NUM_RUNS_TIMES):
        print(f"Running test {idx + 1} of {NUM_RUNS_TIMES}")
        response = chat(
            model="llama3.1:8b",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": USER_PROMPT},
            ],
            options={"temperature": 1},
        )
        output_text = response.message.content
        final_answer = extract_final_answer(output_text)
        print(f"Run {idx + 1} answer: {final_answer}")
        answers.append(final_answer.strip())

    if not answers:
        print("No answers produced.")
        return False

    counts = Counter(answers)
    majority_answer, majority_count = counts.most_common(1)[0]
    print(f"Majority answer: {majority_answer} ({majority_count}/{len(answers)})")

    if majority_answer.strip() == EXPECTED_OUTPUT.strip():
        print("SUCCESS")
        return True

    # Print distribution for debugging when majority does not match expected
    print(f"Expected output: {EXPECTED_OUTPUT}")
    print("Answer distribution:")
    for answer, count in counts.most_common():
        print(f"  {answer}: {count}")
    return False


if __name__ == "__main__":
    test_your_prompt(YOUR_SYSTEM_PROMPT)



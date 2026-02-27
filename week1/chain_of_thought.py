import os
import re
from dotenv import load_dotenv
from ollama import chat

load_dotenv()

NUM_RUNS_TIMES = 5

# TODO: Fill this in!
YOUR_SYSTEM_PROMPT = """
Solve this problem, then give the final answer on the last line as "Answer: <number>".

what is 7^{12345} (mod 100)?

calculate the gcd(7, 100) = 1, which mean 7 is coprime of 100, because 7 is coprime of 100 i can use euler totient theorem to calculate where the cycle repeated $a^{\phi(n)} \equiv 1$ \pmod{100}, to calculate the euler totient of 100, i need to calculate the coprime first that is 2$^{4$} \times 5^{2$} = 40$

after i found the euler totient of 100 we need to calculate what is 12345$ = 40$ \times $q + $r, $q is how many cycle of 40 to reach the 12345 and $r is the remainder, that is 12345$ = 40$ \times 308$ + 25$, bcus 7$^{40$} \equiv 1$ \pmod{100$} then the modulate equation will be like this 7$^{12345$} \equiv 1$^{308$} \times 7^{25$} \pmod{100$}, if we continue the equation then 7$^{12345$} \equiv 7$^{25$} \pmod{100$} 

to find the 7$^25 we can use successive squaring
7$^{1$} = 7$
7$^{2$} = 49$
7$^{4$} = 2401$ \pmod{100$} = 1$
7$^{8$} = 1$^{2$} \pmod{100} = 1$
7$^{16$} = 1$^{2$} \pmod{100} = 1$

7$^{25$} = 7^{$16} \times 7^{$8} \times 7^{$1}
7$^{25$} = 1$ \times 1$ \times 7$
1$ \times 1$ \pmod{100$} = 1$
1$ \times 7$ = 7$
7$^{25$} = 7$

then the answer of 7$^{12345$} /pmod{100$} = 7$
"""


USER_PROMPT = """
Solve this problem, then give the final answer on the last line as "Answer: <number>".

what is 3^{12345} (mod 100)?
"""


# For this simple example, we expect the final numeric answer only
EXPECTED_OUTPUT = "Answer: 43"


def extract_final_answer(text: str) -> str:
    """Extract the final 'Answer: ...' line from a verbose reasoning trace.

    - Finds the LAST line that starts with 'Answer:' (case-insensitive)
    - Normalizes to 'Answer: <number>' when a number is present
    - Falls back to returning the matched content if no number is detected
    """
    matches = re.findall(r"(?mi)^\s*answer\s*:\s*(.+)\s*$", text)
    if matches:
        value = matches[-1].strip()
        # Prefer a numeric normalization when possible (supports integers/decimals)
        num_match = re.search(r"-?\d+(?:\.\d+)?", value.replace(",", ""))
        if num_match:
            return f"Answer: {num_match.group(0)}"
        return f"Answer: {value}"
    return text.strip()


def test_your_prompt(system_prompt: str) -> bool:
    """Run up to NUM_RUNS_TIMES and return True if any output matches EXPECTED_OUTPUT.

    Prints "SUCCESS" when a match is found.
    """
    for idx in range(NUM_RUNS_TIMES):
        print(f"Running test {idx + 1} of {NUM_RUNS_TIMES}")
        response = chat(
            model="llama3.1:8b",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": USER_PROMPT},
            ],
            options={"temperature": 0.3},
        )
        output_text = response.message.content
        final_answer = extract_final_answer(output_text)
        if final_answer.strip() == EXPECTED_OUTPUT.strip():
            print("SUCCESS")
            return True
        else:
            print(f"Expected output: {EXPECTED_OUTPUT}")
            print(f"Actual output: {final_answer}")
    return False


if __name__ == "__main__":
    test_your_prompt(YOUR_SYSTEM_PROMPT)



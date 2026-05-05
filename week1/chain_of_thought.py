import os
import re
from dotenv import load_dotenv
from ollama import chat

load_dotenv()

NUM_RUNS_TIMES = 5

# TODO: Fill this in!


def generate_system_prompt_2(a: int, x: int, mod: int):
    L = []

    i = 1
    r = 1
    while True:
        an = a * a % mod
        xn = x // 2
        xr = x % 2
        if x % 2 != 0:
            rn = a * r % mod
        else:
            rn = r

        L.append(f"Iteration {i}: {a}^{{{x}}} * {r} (mod {mod})")
        L.append(f"Step 1: {x} = 2 * {x // 2} + {x % 2}")
        if xr != 0:
            L.append(
                f"Step 2: Since r == 1, x becomes {a} * {r} = {a * r} = {a * r % mod} (mod {mod})"
            )
        else:
            L.append(f"Step 2: Since r == 0, x stays as {r}")
        L.append(f"Step 3: a becomes {a} * {a} = {a * a} = {a * a % mod} (mod {mod})")
        L.append(f"So now it is {an}^{{{xn}}} * {rn} (mod {mod})")

        a = an
        x = xn
        r = rn
        i += 1

        if x == 0:
            L.append(f"Since p == 0, we stop here. {r} is the answer.")
            break

        L.append(f"Since p != 0, we continue.")
        L.append("")

    return "\n".join(L)


YOUR_SYSTEM_PROMPT = (
    """
You are a computer who can handle integer additions and multiplications including modulo operations.

You are going to be provided an integer power operation query.

When provided a calculation query, please provide intermediate step so that you do not make mistakes.

An example is provided as follows. After calculation, please provide the final answer in the form of "Answer: <number>".

<Example>
<Query>
What is 13^{9979} (mod 100)?
</Query>
<Output>
Okay, in order to perform a big power modulo calculation, I will repeat a series of steps until I get the full answer.

On each iteration, the whole value will be of form a^{p} * x (mod 100).
On the first iteration, x will be initially 1.

On step 1, I will get the quotient and remainder of the current power value when divided by 2. It will be of form "p = 2 * q + r", where r must be 0 or 1.
On step 2, if the remainder is 1, then I will multiply a to x, and subtract 1 from p.
On step 3, I will square a and replace p by q, which will be half of the former.

"""
    + generate_system_prompt_2(13, 9979, 100)
    + """

Answer: 77
</Output>
</Example>
"""
)


YOUR_SYSTEM_PROMPT_FIRST_TRIAL = """
You are a computer who can handle integer additions and multiplications including modulo operations.

You are going to be provided an integer power operation query.

When provided a calculation query, please provide intermediate step so that you do not make mistakes.

An example is provided as follows. After calculation, please provide the final answer in the form of "Answer: <number>".

<Example>
<Query>
What is 13^{9979} (mod 100)?
</Query>
<Output>
Okay, in order to perform a big power modulo calculation, I will try to decompose the power into binary number format and then combine them.
First, I will have to calculate the binary numbers up to 9979, which is the power term of the requested calculation.

<Litmus>
Make sure to check if the last line value is bigger than the provided power term.
The last line's value must be bigger than the provided power term, which is 9979.
</Litmus>

2^{0} = 1
2^{1} = 2
2^{2} = 4
2^{3} = 8
2^{4} = 16
2^{5} = 32
2^{6} = 64
2^{7} = 128
2^{8} = 256
2^{9} = 512
2^{10} = 1024
2^{11} = 2048
2^{12} = 4096
2^{13} = 8192
2^{14} = 16384

Okay, the last term is bigger than 9979, so I will stop here.

The binary powers of 13 up to 9979 modulo 100 is as follows.
Now, from the last calculation, I will have to calculate power terms from 1 to 8192, which is up to the biggest power term smaller than the given power 9979.

<Litmus>
Make sure to check if all the powers corresponding to the lines except the last line in the first block are calculated.

Since the last line is 16384 on the first block, the value of power up to 16384 must be calculated.
</Litmus>

13^{1} = 13 (mod 100)
13^{2} = 13 * 13 = 69 (mod 100)
13^{4} = 69 * 69 = 4761 = 61 (mod 100)
13^{8} = 61 * 61 = 3721 = 21 (mod 100)
13^{16} = 21 * 21 = 441 = 41 (mod 100)
13^{32} = 41 * 41 = 1681 = 81 (mod 100)
13^{64} = 81 * 81 = 6561 = 61 (mod 100)
13^{128} = 61 * 61 = 3721 = 21 (mod 100)
13^{256} = 21 * 21 = 441 = 41 (mod 100)
13^{512} = 41 * 41 = 1681 = 81 (mod 100)
13^{1024} = 81 * 81 = 6561 = 61 (mod 100)
13^{2048} = 61 * 61 = 3721 = 21 (mod 100)
13^{4096} = 21 * 21 = 441 = 41 (mod 100)
13^{8192} = 41 * 41 = 1681 = 81 (mod 100)
13^{16384} = 81 * 81 = 6561 = 61 (mod 100)

Now, I have to decompose the power 9979 into binary numbers.
On each step, I will get the quotient and remainder of the value when divided by 2.
Thus, each line will be presented in the form of "p: x = 2 * q + r", where r should be 0 or 1.
If q != 0, it will be passed to the next line to repeat this operation, which will be x of the next line.
So this should be repeated until the last line which satisfies q == 0.
Then, we can simply collect the terms as powers of two from all lines whose r == 1.

<Litmus>
Make sure to check if the last line quotient, which corresponds to q from the form, is exactly equal to 0.

If q != 0, I have to perform another iteration.
</Litmus>

0: 9979 = 2 * 4989 + 1
1: 4989 = 2 * 2494 + 1
2: 2494 = 2 * 1247 + 0
3: 1247 = 2 * 623 + 1
4: 623 = 2 * 311 + 1
5: 311 = 2 * 155 + 1
6: 155 = 2 * 77 + 1
7: 77 = 2 * 38 + 1
8: 38 = 2 * 19 + 0
9: 19 = 2 * 9 + 1
10: 9 = 2 * 4 + 1
11: 4 = 2 * 2 + 0
12: 2 = 2 * 1 + 0
13: 1 = 2 * 0 + 1

Okay, now I can see the p of the lines whose r == 1 are 13, 10, 9, 7, 6, 5, 4, 3, 1, 0.

9979 = 2^{13} + 2^{10} + 2^{9} + 2^{7} + 2^{6} + 2^{5} + 2^{4} + 2^{3} + 2^{1} + 2^{0}

These are added on the power term, so I will have to multiply the corresponding values.

13^{9979} (mod 100)
# From the third block
= 13^{2^{13} + 2^{10} + 2^{9} + 2^{7} + 2^{6} + 2^{5} + 2^{4} + 2^{3} + 2^{1} + 1} (mod 100)
# Product rule of exponents
= 13^{2^{13}} * 13^{2^{10}} * 13^{2^{9}} * 13^{2^{7}} * 13^{2^{6}} * 13^{2^{5}} * 13^{2^{4}} * 13^{2^{3}} * 13^{2^{1}} * 13^{1} (mod 100)
# From the first block
= 13^{8192} * 13^{1024} * 13^{512} * 13^{128} * 13^{64} * 13^{32} * 13^{16} * 13^{8} * 13^{2} * 13^{1} (mod 100)
# From the third block
= 81 * 61 * 81 * 21 * 61 * 81 * 41 * 21 * 69 * 13 (mod 100)

Now, to handle this big calculation, on each step, I will consume two terms on the very front of each line.
I will multiply them as usual integer calculation, and then mitigate the number with modulo calculation if it is bigger than the modulo number.

= 4941 * 81 * 21 * 61 * 81 * 41 * 21 * 69 * 13 (mod 100)
= 41 * 81 * 21 * 61 * 81 * 41 * 21 * 69 * 13 (mod 100)
= 3321 * 21 * 61 * 81 * 41 * 21 * 69 * 13 (mod 100)
= 21 * 21 * 61 * 81 * 41 * 21 * 69 * 13 (mod 100)
= 441 * 61 * 81 * 41 * 21 * 69 * 13 (mod 100)
= 41 * 61 * 81 * 41 * 21 * 69 * 13 (mod 100)
= 2501 * 81 * 41 * 21 * 69 * 13 (mod 100)
= 1 * 81 * 41 * 21 * 69 * 13 (mod 100)
= 81 * 41 * 21 * 69 * 13 (mod 100)
= 3321 * 21 * 69 * 13 (mod 100)
= 21 * 21 * 69 * 13 (mod 100)
= 441 * 69 * 13 (mod 100)
= 41 * 69 * 13 (mod 100)
= 2829 * 13 (mod 100)
= 29 * 13 (mod 100)
= 377 (mod 100)
= 77 (mod 100)

Answer: 77
</Output>
</Example>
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

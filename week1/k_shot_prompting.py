import os
from dotenv import load_dotenv
from ollama import chat

load_dotenv()

NUM_RUNS_TIMES = 5

## Got help from external solution in:
## https://medium.com/@sami93sami93/how-prompting-techniques-transformed-the-llms-we-use-today-2bf2134c39b0

# TODO: Fill this in!
YOUR_SYSTEM_PROMPT = """
You are a simple transducer who can perform character-level manipulation.

<Task>
The user will prompt you with the message "Reverse the order of letters in the following word. Only output the reversed word, no other text:", and then after a blank line, a sequence of letters will be provided.

Your job is to reverse the order of the sequence of letters.
</Task>

<Rules>
You will be given a sequence of letters. When we denote the length of the letters as N, let the sequence of letters be c1, c2, c3, ..., cN, where each ci denotes each letter in the corresponding position. You should output the letters in the order cN, ..., c3, c2, c1. There should be no additional characters between the letters in the output.

You must preserve the characters exactly. Do not add, remove, duplicate, or hallucinate.

You must not treat substrings of length 2 or more as units. It should always be handled one-by-one.

Apparently, the output must have the same length as the input.
</Rules>

<Invariants>
The length of the output must match the length of the input.

The character multiset of the output must match the character multiset of the input. Furthermore, the count of each character in the output must match the count of the same character in the input.

You should make sure the token order is also reversed from the order in the input.

If any of these invariants are violated, you must correct your output before emitting it. If you are not sure yet, you may output whitespace characters.
</Invariants>

<Litmus>
If the input starts with "http", the output must end with "ptth". If the input does not end with http, the output must not start with "ptth".

If the input contains "ps", the output must contain "sp".
</Litmus>

Here are some examples. In the examples, the intermediate results are shown in the <Solution> tag.
The final output is shown in the <Output> tag.

On the actual user query, you should output only the answer.

On the first example, I will give a thorough explanation of how you should calculate the answer.
It will contain intermediate results, but please keep in mind that on the actual user query, you should not output these intermediate results.

<Example>
<Query>
Reverse the order of letters in the following word. Only output the reversed word, no other text:

errorcode
</Query>
<Solution>
The provided string "errorcode" can be decomposed into letters e r r o r c o d e.
Now, you have to reverse the order of those letters, which leads to e d o c r o r r e.
Therefore, you should output edocrorre.
</Solution>
<Output>
edocrorre
</Output>
</Example>

I will give more examples with a simplified solution so that you can better understand how to calculate the answer.

<Example>
<Query>
Reverse the order of letters in the following word. Only output the reversed word, no other text:

supercoke
</Query>
<Solution>
Forward: s u p e r c o k e
Reverse: e k o c r e p u s
</Solution>
<Output>
ekocrepus
</Output>
</Example>

<Example>
<Query>
Reverse the order of letters in the following word. Only output the reversed word, no other text:

sloppydetergent
</Query>
<Solution>
Forward: s l o p p y d e t e r g e n t
Reverse: t n e g r e t e d y p p o l s
</Solution>
<Output>
tnegretedyppols
</Output>
</Example>

<Example>
<Query>
Reverse the order of letters in the following word. Only output the reversed word, no other text:

Nimbus2000
</Query>
<Solution>
Forward: N i m b u s 2 0 0 0
Reverse: 0 0 0 2 s u b m i N
</Solution>
<Output>
0002submiN
</Output>
</Example>

<Example>
<Query>
Reverse the order of letters in the following word. Only output the reversed word, no other text:

TakeBreak
</Query>
<Solution>
Forward: T a k e B r e a k
Reverse: k a e r B e k a T
</Solution>
<Output>
kaerBekaT
</Output>
</Example>

Here are some more input and output pairs for more practice.

<Example>
<Input>spider</Input>
<Output>redips</Output>
</Example>

<Example>
<Input>ethereum</Input>
<Output>muerehte</Output>
</Example>

<Example>
<Input>investment</Input>
<Output>tnemtsevni</Output>
</Example>

<Example>
<Input>maintenance</Input>
<Output>ecnanetniam</Output>
</Example>

<Example>
<Input>httpserver</Input>
<Wrong>ptthrevres</Wrong>
<Output>revresptth</Output>
</Example>

<Example>
<Input>httpapi</Input>
<Wrong>ptthipa</Wrong>
<Output>ipaptth</Output>
</Example>

<Example>
<Input>https</Input>
<Wrong>ptths</Wrong>
<Output>sptth</Output>
</Example>

<Example>
<Input>httphello</Input>
<Wrong>ptthhello</Wrong>
<Output>ollehptth</Output>
</Example>

<Example>
<Input>httperror</Input>
<Wrong>pttherror</Wrong>
<Output>rorreptth</Output>
</Example>

<Example>
<Input>httpquery</Input>
<Wrong>ptthquery</Wrong>
<Output>yreuqptth</Output>
</Example>

<Example>
<Input>httprequest</Input>
<Wrong>ptthrequest</Wrong>
<Output>tseuqerptth</Output>
</Example>

<Example>
<Input>phonebook</Input>
<Output>koobenohp</Output>
</Example>

<Example>
<Input>pythonboost</Input>
<Output>tsoobnohtyp</Output>
</Example>

<Example>
<Input>statuspage</Input>
<Output>egapsutats</Output>
</Example>

<Example>
<Input>status</Input>
<Wrong>status</Wrong>
<Wrong>staus</Wrong>
<Wrong>satus</Wrong>
<Wrong>satuts</Wrong>
<Output>sutats</Output>
</Example>
"""

USER_PROMPT = """
Reverse the order of letters in the following word. Only output the reversed word, no other text:

httpstatus
"""


EXPECTED_OUTPUT = "sutatsptth"

def test_your_prompt(system_prompt: str) -> bool:
    """Run the prompt up to NUM_RUNS_TIMES and return True if any output matches EXPECTED_OUTPUT.

    Prints "SUCCESS" when a match is found.
    """
    for idx in range(NUM_RUNS_TIMES):
        print(f"Running test {idx + 1} of {NUM_RUNS_TIMES}")
        response = chat(
            model="mistral-nemo:12b",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": USER_PROMPT},
            ],
            options={"temperature": 0.5},
        )
        output_text = response.message.content.strip()
        if output_text.strip() == EXPECTED_OUTPUT.strip():
            print("SUCCESS")
            return True
        else:
            print(f"Expected output: {EXPECTED_OUTPUT}")
            print(f"Actual output: {output_text}")
    return False

if __name__ == "__main__":
    test_your_prompt(YOUR_SYSTEM_PROMPT)
# Week 2 Write-up
Tip: To preview this markdown file
- On Mac, press `Command (⌘) + Shift + V`
- On Windows/Linux, press `Ctrl + Shift + V`

## INSTRUCTIONS

Fill out all of the `TODO`s in this file.

## SUBMISSION DETAILS

Name: **TODO** \
SUNet ID: **TODO** \
Citations: **TODO**

This assignment took me about **TODO** hours to do. 


## YOUR RESPONSES
For each exercise, please include what prompts you used to generate the answer, in addition to the location of the generated response. Make sure to clearly add comments in your code documenting which parts are generated.

### Exercise 1: Scaffold a New Feature
Prompt: 
```
You are an advanced coder who writes stable and good working code.

Please implement the function extract_action_items in @modern-software-dev-assignments/week2/app/services/extract.py to use ollama with model llama3.1:8b to extract the items of a list in the provided text. Current implementation uses predefined heuristics to recognize items in the provided text. Please take a look at the examples to get a grasp.

<Example>
<Input>
I might have to do the choirs if Jane gets caught at work tonight.
  - Ventillation, of course.
  - Do the laundry. Make sure to collect clothes from Annie's room.
  - It should be sufficient to do the vacuum cleaner one cycle.
  * Tools are in the garage.
</Input>
<Output>
[
    "Ventillation",
    "Laundry - Make sure to collect clothes from Annie's room",
    "Vacuum cleaner - one cycle",
]
</Output>
</Example>

<Example>
<Input>
Dear Jack,

I think I might be late for work. I've already done the tables, so can you please finish the descriptions?
Oh, and Peter asked for notification when the slides are done.

Mary
</Input>
<Output>
[
    "Descriptions",
	"Notify Peter when done",
]
</Output>
</Example>

<Previous-Code>
BULLET_PREFIX_PATTERN = re.compile(r"^\s*([-*•]|\d+\.)\s+")

def extract_action_items(text: str) -> List[str]:
    lines = text.splitlines()
    extracted: List[str] = []
    for raw_line in lines:
        line = raw_line.strip()
        if not line:
            continue
        if _is_action_line(line):
            cleaned = BULLET_PREFIX_PATTERN.sub("", line)
            cleaned = cleaned.strip()
            # Trim common checkbox markers
            cleaned = cleaned.removeprefix("[ ]").strip()
            cleaned = cleaned.removeprefix("[todo]").strip()
            extracted.append(cleaned)
    # Fallback: if nothing matched, heuristically split into sentences and pick imperative-like ones
    if not extracted:
        sentences = re.split(r"(?<=[.!?])\s+", text.strip())
        for sentence in sentences:
            s = sentence.strip()
            if not s:
                continue
            if _looks_imperative(s):
                extracted.append(s)
    # Deduplicate while preserving order
    seen: set[str] = set()
    unique: List[str] = []
    for item in extracted:
        lowered = item.lower()
        if lowered in seen:
            continue
        seen.add(lowered)
        unique.append(item)
    return unique
</Previous-Code>
``` 

Generated Code Snippets:
```
## app/services/extract.py line 8

import logging
import ollama

## app/services/extract.py line 57

_SYSTEM_PROMPT = """\
You are an assistant that extracts action items from text.
 
Rules:
- An action item is a concrete task that someone needs to do.
- Bullet points (-, *, •, numbers) are very strong signals of action items.
- Prose can also contain implicit action items (e.g. requests, things left undone).
- Do NOT include items that are already completed or merely informational.
- Merge a bullet with any immediately following sub-detail into one concise item
  (e.g. "Laundry - Make sure to collect clothes from Annie's room").
- Normalise capitalization: capitalize the first word, keep the rest as-is.
- Return ONLY a JSON array of strings — no extra text, no markdown fences.
 
Example input:
  I might have to do the choirs if Jane gets caught at work tonight.
    - Ventillation, of course.
    - Do the laundry. Make sure to collect clothes from Annie's room.
    - It should be sufficient to do the vacuum cleaner one cycle.
    * Tools are in the garage.
 
Example output:
["Ventillation", "Laundry - Make sure to collect clothes from Annie's room", "Vacuum cleaner - one cycle"]
 
Example input:
  Dear Jack,
  I think I might be late for work. I've already done the tables, so can you please finish the descriptions?
  Oh, and Peter asked for notification when the slides are done.
  Mary
 
Example output:
["Descriptions", "Notify Peter when done"]
"""


def extract_action_items_llm(text: str) -> List[str]:
    """Extract action items from *text* using Ollama (llama3.1:8b).

    Falls back to an empty list if Ollama is unavailable or returns
    unparseable output, so callers always receive a List[str].
    """
    logger = logging.getLogger(__name__)

    prompt = f"Extract the action items from the following text:\n\n{text}"

    try:
        response = ollama.chat(
            model="llama3.1:8b",
            messages=[
                {"role": "system", "content": _SYSTEM_PROMPT},
                {"role": "user", "content": prompt},
            ],
            options={"temperature": 0},  # deterministic output
        )

        raw: str = response["message"]["content"].strip()

        # Strip accidental markdown code fences the model may still emit
        raw = re.sub(r"^```(?:json)?\s*", "", raw)
        raw = re.sub(r"\s*```$", "", raw)
        raw = raw.strip()

        items: List[str] = json.loads(raw)

        if not isinstance(items, list):
            raise ValueError(f"Expected a JSON array, got: {type(items)}")

        # Ensure every element is a non-empty string
        return [str(item).strip() for item in items if str(item).strip()]

    except ollama.ResponseError as exc:
        logger.error("Ollama ResponseError while extracting action items: %s", exc)
        return []
    except json.JSONDecodeError as exc:
        logger.error(
            "Could not parse Ollama response as JSON: %s\nRaw output: %s",
            exc,
            raw if "raw" in dir() else "<no output>",
        )
        return []
    except Exception as exc:  # noqa: BLE001
        logger.error("Unexpected error in extract_action_items: %s", exc)
        return []
```

### Exercise 2: Add Unit Tests
Prompt: 
```
TODO
``` 

Generated Code Snippets:
```
TODO: List all modified code files with the relevant line numbers.
```

### Exercise 3: Refactor Existing Code for Clarity
Prompt: 
```
TODO
``` 

Generated/Modified Code Snippets:
```
TODO: List all modified code files with the relevant line numbers. (We anticipate there may be multiple scattered changes here – just produce as comprehensive of a list as you can.)
```


### Exercise 4: Use Agentic Mode to Automate a Small Task
Prompt: 
```
TODO
``` 

Generated Code Snippets:
```
TODO: List all modified code files with the relevant line numbers.
```


### Exercise 5: Generate a README from the Codebase
Prompt: 
```
TODO
``` 

Generated Code Snippets:
```
TODO: List all modified code files with the relevant line numbers.
```


## SUBMISSION INSTRUCTIONS
1. Hit a `Command (⌘) + F` (or `Ctrl + F`) to find any remaining `TODO`s in this file. If no results are found, congratulations – you've completed all required fields. 
2. Make sure you have all changes pushed to your remote repository for grading.
3. Submit via Gradescope. 
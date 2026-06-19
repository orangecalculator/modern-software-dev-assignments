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
Now, please extend the following code to allow more testing. I don't think you will need to erase the current testcase. Also, can you generate some more input and add it?

<Previous-Code>
def test_extract_bullets_and_checkboxes():
    text = """
    Notes from meeting:
    - [ ] Set up database
    * implement API extract endpoint
    1. Write tests
    Some narrative sentence.
    """.strip()

    items = extract_action_items(text)
    assert "Set up database" in items
    assert "implement API extract endpoint" in items
    assert "Write tests" in items
</Previous-Code>

<Testcase>
<Input>
Dear Private Ryan,

I have to go report at the command center, so do your usual tasks. I will not accept ANY EXCUSES!!!
Truck 9939 oil tank needs a refill. Truck 9949 needs a look at the engine. The engine sound seemed unusual.

Now when you see this, GET MOVING!!!

Sergeant Max
</Input>
</Testcase>

Please modify the original testcase to also adapt to minor mangling by the generative model.
``` 

Generated Code Snippets:
```
## tests/test_extract.py line 5

from typing import List

# ---------------------------------------------------------------------------
# Helper
# ---------------------------------------------------------------------------


def any_item_contains(items: List[str], *keywords: str) -> bool:
    """Return True if any item in *items* contains ALL of *keywords* (case-insensitive)."""
    lowered_items = [i.lower() for i in items]
    return any(all(kw.lower() in item for kw in keywords) for item in lowered_items)


# ---------------------------------------------------------------------------
# Original test — kept intact
# ---------------------------------------------------------------------------


def test_extract_bullets_and_checkboxes():
    text = """
    Notes from meeting:
    - [ ] Set up database
    * implement API extract endpoint
    1. Write tests
    Some narrative sentence.
    """.strip()
    items = extract_action_items(text)
    assert any_item_contains(items, "database"), f"Expected a database setup item, got: {items}"
    assert any_item_contains(items, "api") or any_item_contains(
        items, "endpoint"
    ), f"Expected an API/endpoint item, got: {items}"
    assert any_item_contains(items, "test"), f"Expected a write-tests item, got: {items}"


# ---------------------------------------------------------------------------
# Provided testcase — military memo with implicit prose tasks
# ---------------------------------------------------------------------------


def test_extract_implicit_tasks_from_prose():
    """Tasks embedded in commanding prose with no bullet points."""
    text = """
    Dear Private Ryan,
    I have to go report at the command center, so do your usual tasks. I will not accept ANY EXCUSES!!!
    Truck 9939 oil tank needs a refill. Truck 9949 needs a look at the engine. The engine sound seemed unusual.
    Now when you see this, GET MOVING!!!
    Sergeant Max
    """.strip()

    items = extract_action_items(text)

    assert len(items) >= 2, f"Expected at least 2 action items, got: {items}"
    assert any_item_contains(
        items, "9939"
    ), f"Expected an item about Truck 9939 (oil/refill), got: {items}"
    assert any_item_contains(
        items, "9949"
    ), f"Expected an item about Truck 9949 (engine), got: {items}"


# ---------------------------------------------------------------------------
# Generated testcase 1 — email with mixed bullets and prose
# ---------------------------------------------------------------------------


def test_extract_mixed_bullets_and_prose_email():
    """Realistic work e-mail: some tasks in bullets, one buried in prose."""
    text = """
    Hi everyone,
 
    Quick update before the weekend. The client confirmed the deadline is Friday,
    so we need to move fast. Lisa, can you take care of the staging deployment?
 
    Remaining items:
    - Update the README with the new environment variables
    - Fix the broken pagination on the search results page
    - Send the invoice to accounting
 
    Also, don't forget that Tom is waiting on the API credentials.
 
    Thanks
    """.strip()

    items = extract_action_items(text)

    assert len(items) >= 4, f"Expected at least 4 action items, got: {items}"
    assert any_item_contains(items, "readme"), f"Expected README update item, got: {items}"
    assert any_item_contains(items, "pagination"), f"Expected pagination fix item, got: {items}"
    assert any_item_contains(items, "invoice"), f"Expected invoice item, got: {items}"
    assert any_item_contains(items, "api", "credentials") or any_item_contains(
        items, "tom"
    ), f"Expected API credentials / Tom item, got: {items}"


# ---------------------------------------------------------------------------
# Generated testcase 2 — grocery / errand note with sub-details
# ---------------------------------------------------------------------------


def test_extract_errand_note_with_sub_details():
    """Short personal note where sub-details should be merged into the parent item."""
    text = """
    Before you head out:
    * Pick up the dry cleaning. The ticket is on the fridge.
    * Buy milk — we need at least 2 litres.
    - Call the landlord about the leaky faucet in the bathroom.
    """.strip()

    items = extract_action_items(text)

    assert len(items) >= 3, f"Expected at least 3 action items, got: {items}"
    assert any_item_contains(items, "dry cleaning"), f"Expected dry-cleaning item, got: {items}"
    assert any_item_contains(items, "milk"), f"Expected milk item, got: {items}"
    assert any_item_contains(items, "landlord") or any_item_contains(
        items, "faucet"
    ), f"Expected landlord/faucet item, got: {items}"


# ---------------------------------------------------------------------------
# Generated testcase 3 — text with already-completed items that must be excluded
# ---------------------------------------------------------------------------


def test_exclude_completed_items():
    """Completed tasks (marked or stated as done) must NOT appear in output."""
    text = """
    Project status:
    - [x] Deploy to staging         <- already done
    - [x] Write unit tests          <- already done
    - [ ] Schedule user interviews
    - [ ] Update onboarding docs
    I've already sent the invoices, so that's off the list.
    """.strip()

    items = extract_action_items(text)

    # Pending items must be present
    assert any_item_contains(
        items, "interview"
    ), f"Expected 'schedule user interviews' item, got: {items}"
    assert any_item_contains(items, "onboarding") or any_item_contains(
        items, "docs"
    ), f"Expected 'update onboarding docs' item, got: {items}"

    # Completed items must NOT appear
    assert not any_item_contains(
        items, "staging"
    ), f"'Deploy to staging' is done and should be excluded, got: {items}"
    assert not any_item_contains(
        items, "unit test"
    ), f"'Write unit tests' is done and should be excluded, got: {items}"
    assert not any_item_contains(
        items, "invoice"
    ), f"'Send invoices' is done and should be excluded, got: {items}"


# ---------------------------------------------------------------------------
# Generated testcase 4 — purely informational text with no action items
# ---------------------------------------------------------------------------


def test_no_action_items_in_informational_text():
    """Purely factual/informational text should yield no action items."""
    text = """
    The Eiffel Tower was completed in 1889 and stands 330 metres tall.
    It was designed by Gustave Eiffel and attracts millions of visitors each year.
    Paris is the capital of France.
    """.strip()

    items = extract_action_items(text)

    assert items == [], f"Expected no action items from informational text, got: {items}"
```

### Exercise 3: Refactor Existing Code for Clarity
Prompt: 
```
Please check the source code under app whose extensions are .py and search for code that seems to need refactoring. Please the locations of the code and evaluate how necessary it would be from 1 to 10 out of 10.

Please show the code in blocks enclosed by '---' and please specify the file and the line of those codes. Please minimize the number of lines by showing the changed code.

Please specify the return type on python annotations too.
``` 

Generated/Modified Code Snippets:
```
## app/routers/notes.py line 3
from pydantic import BaseModel

## app/routers/notes.py line 12
class CreateNoteRequest(BaseModel):
    content: str

class NoteResponse(BaseModel):
    id: int
    content: str
    created_at: str

## app/routers/notes.py line 13
@router.post("", response_model=NoteResponse)
def create_note(payload: CreateNoteRequest) -> NoteResponse:
    content = payload.content.strip()

## app/routers/notes.py line 20
    return NoteResponse(
        id=note["id"],
        content=note["content"],
        created_at=note["created_at"],
    )

## app/routers/notes.py line 27
@router.get("/{note_id}", response_model=NoteResponse)
def get_single_note(note_id: int) -> NoteResponse:

## app/routers/notes.py line 32
    return NoteResponse(id=row["id"], content=row["content"], created_at=row["created_at"])

## app/routers/action_items.py line 4
from pydantic import BaseModel

## app/routers/action_items.py line 13
class ExtractRequest(BaseModel):
    text: str
    save_note: bool = False

class ActionItem(BaseModel):
    id: int
    text: str

class ExtractResponse(BaseModel):
    note_id: Optional[int] = None
    items: List[ActionItem]

class ActionItemRow(BaseModel):
    id: int
    note_id: Optional[int]
    text: str
    done: bool
    created_at: str

class MarkDoneRequest(BaseModel):
    done: bool = True

class MarkDoneResponse(BaseModel):
    id: int
    done: bool

## app/routers/action_items.py line 14
@router.post("/extract", response_model=ExtractResponse)
def extract(payload: ExtractRequest) -> ExtractResponse:
    text = payload.text.strip()

## app/routers/action_items.py line 21
    if payload.save_note:

## app/routers/action_items.py line 26
    return ExtractResponse(note_id=note_id, items=[ActionItem(id=i, text=t) for i, t in zip(ids, items)])

## app/routers/action_items.py line 29
@router.get("", response_model=List[ActionItemRow])
def list_all(note_id: Optional[int] = None) -> List[ActionItemRow]:

## app/routers/action_items.py line 33
        ActionItemRow(
            id=r["id"],
            note_id=r["note_id"],
            text=r["text"],
            done=bool(r["done"]),
            created_at=r["created_at"],
        )

## app/routers/action_items.py line 44
@router.post("/{action_item_id}/done", response_model=MarkDoneResponse)
def mark_done(action_item_id: int, payload: MarkDoneRequest) -> MarkDoneResponse:
    done = payload.done
    db.mark_action_item_done(action_item_id, done)
    return MarkDoneResponse(id=action_item_id, done=done)
```


### Exercise 4: Use Agentic Mode to Automate a Small Task
Prompt: 
```
Please implement two API endpoints.

First, please implement an API endpoint that uses extract_action_items_llm() implementation in extract.py . Of course, the endpoint implementation should be similar to extract() endpoint in action_items.py. Then, please implement the "Extract LLM" button in index.html to use this endpoint instead compared to the "Extract" button already exposed.

Secondly, please implement an API endpoint that provides a way to retrieve all notes. Likely it should be implemented in notes.py. Then, please implement the "List Notes" button to use this endpoint to show all notes.
``` 

Generated Code Snippets:
```
## app/routers/action_items.py line 54
@router.post("/extract-llm", response_model=ExtractResponse)
def extract_llm(payload: ExtractRequest) -> ExtractResponse:
    text = payload.text.strip()
    if not text:
        raise HTTPException(status_code=400, detail="text is required")

    note_id: Optional[int] = None
    if payload.save_note:
        note_id = db.insert_note(text)

    items = extract_action_items_llm(text)
    ids = db.insert_action_items(items, note_id=note_id)
    return ExtractResponse(
        note_id=note_id, items=[ActionItem(id=i, text=t) for i, t in zip(ids, items)]
    )

## app/routers/notes.py line 36
@router.get("", response_model=List[NoteResponse])
def list_notes() -> List[NoteResponse]:
    rows = db.list_notes()
    return [
        NoteResponse(id=row["id"], content=row["content"], created_at=row["created_at"])
        for row in rows
    ]

## frontend/index.html line 27
      <button id="extract_llm">Extract LLM</button>
      <button id="list_notes">List Notes</button>

## frontend/index.html line 34
      async function performExtract(endpoint) {

## frontend/index.html line 40
          const res = await fetch(endpoint, {

## frontend/index.html line 68
      $('#extract').addEventListener('click', () => performExtract('/action-items/extract'));
      $('#extract_llm').addEventListener('click', () => performExtract('/action-items/extract-llm'));

      $('#list_notes').addEventListener('click', async () => {
        itemsEl.textContent = 'Loading notes...';
        try {
          const res = await fetch('/notes');
          if (!res.ok) throw new Error('Request failed');
          const notes = await res.json();
          if (!notes || notes.length === 0) {
            itemsEl.innerHTML = '<p class="muted">No notes found.</p>';
            return;
          }
          itemsEl.innerHTML = notes.map(note => (
            `<div style="margin-bottom: 1rem; padding-bottom: 0.5rem; border-bottom: 1px solid #eee;">
              <div class="muted">Note #${note.id} &middot; ${note.created_at}</div>
              <div style="white-space: pre-wrap; margin-top: 0.5rem;">${note.content}</div>
            </div>`
          )).join('');
        } catch (err) {
          console.error(err);
          itemsEl.textContent = 'Error loading notes';
        }
      });
```


### Exercise 5: Generate a README from the Codebase
Prompt: 
```
Please generate a README.md documentation under the week2/ folder about the app code under week2/app/. When doing so, please make sure to include the followings.

(a) A brief overview of the project
(b) How to set up and run the project
(c)API endpoints and functionality
(d)Instructions for running the test suite
``` 

Generated Code Snippets:
Please check the [README.md](./README.md) file.


## SUBMISSION INSTRUCTIONS
1. Hit a `Command (⌘) + F` (or `Ctrl + F`) to find any remaining `TODO`s in this file. If no results are found, congratulations – you've completed all required fields. 
2. Make sure you have all changes pushed to your remote repository for grading.
3. Submit via Gradescope. 
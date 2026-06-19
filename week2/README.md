# Action Item Extractor (Week 2)

This project is a web application designed to convert free-form notes into structured, actionable items. It utilizes a FastAPI backend, an SQLite database for persistence, and offers two methods for action item extraction: a rule-based heuristic parser and an LLM-powered parser using Ollama.

---

## Table of Contents
1. [Overview](#overview)
2. [Project Structure](#project-structure)
3. [Setup & Installation](#setup--installation)
4. [Running the Application](#running-the-application)
5. [API Endpoints & Functionality](#api-endpoints--functionality)
6. [Running the Test Suite](#running-the-test-suite)

---

## Overview

The **Action Item Extractor** helps users organize unstructured notes (such as meeting logs, checklists, or personal memos) by extracting concrete, actionable tasks from them.

### Key Features
- **Heuristic-based Extraction**: Rapid, regex-based heuristic parsing that identifies bullet points (`-`, `*`, `•`, numberings) and typical action keywords (e.g., `todo:`, `action:`, `next:`).
- **LLM-based Extraction**: Advanced NLP-driven extraction using Ollama (`llama3.1:8b`). It analyzes complex sentence structure and commanding prose to extract implicit action items that heuristics might miss.
- **Database Persistence**: Automatic logging and tracking of raw notes and generated action items, allowing users to toggle completion status.
- **Interactive UI**: A clean, single-page web interface to write notes, trigger either extraction method, view database logs, and mark tasks as done.

---

## Project Structure

```text
week2/
├── app/
│   ├── db.py               # SQLite database setup and helper functions
│   ├── main.py             # FastAPI entrypoint, routing, and static file mount
│   ├── routers/
│   │   ├── action_items.py # API endpoints for action items (extraction, completion tracking)
│   │   └── notes.py        # API endpoints for notes creation and listing
│   └── services/
│       └── extract.py      # Core heuristic & Ollama LLM extraction logic
├── frontend/
│   └── index.html          # Single-page web interface
├── tests/
│   └── test_extract.py     # pytest suite for extraction verification
├── assignment.md           # Original assignment prompt
└── writeup.md              # Progress writeup and answers
```

---

## Setup & Installation

### 1. Set Up Environment & Dependencies
This project uses Poetry for dependency management and a Python environment (typically conda-managed).

```bash
# Activate the conda environment
conda activate cs146s

# Install dependencies using Poetry
poetry install
```

### 2. Configure Ollama (For LLM Extraction)
LLM extraction runs locally on your machine via **Ollama**.

1. Install Ollama: Follow the instructions at [ollama.com](https://ollama.com).
2. Pull the required `llama3.1:8b` model:
   ```bash
   ollama pull llama3.1:8b
   ```
3. Make sure the local Ollama service is running.

---

## Running the Application

To launch the FastAPI development server, run the following command from the **project workspace root**:

```bash
poetry run uvicorn week2.app.main:app --reload
```

Once started, open your browser and navigate to:
- **Web App**: [http://127.0.0.1:8000/](http://127.0.0.1:8000/)
- **Swagger API Docs**: [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)

---

## API Endpoints & Functionality

All endpoints accept and return JSON payloads.

### Notes Router (`/notes`)

#### 1. Create a Note
- **Method / Path**: `POST /notes`
- **Description**: Stores a raw note string.
- **Request Body (`CreateNoteRequest`)**:
  ```json
  {
    "content": "Meeting with design team. Next: fix broken header image. Lisa is already working on staging."
  }
  ```
- **Response Body (`NoteResponse`)**:
  ```json
  {
    "id": 1,
    "content": "Meeting with design team. Next: fix broken header image. Lisa is already working on staging.",
    "created_at": "2026-06-19 11:45:00"
  }
  ```

#### 2. List All Notes
- **Method / Path**: `GET /notes`
- **Description**: Returns all raw notes stored in the database.
- **Response Body**: Array of `NoteResponse`.

#### 3. Get Single Note
- **Method / Path**: `GET /notes/{note_id}`
- **Description**: Retrieve a specific note by its integer ID.

---

### Action Items Router (`/action-items`)

#### 1. Extract (Heuristic-based)
- **Method / Path**: `POST /action-items/extract`
- **Description**: Parses text using rule-based heuristics and saves extracted action items.
- **Request Body (`ExtractRequest`)**:
  ```json
  {
    "text": "- [ ] Update database schema\n- Check client billing",
    "save_note": true
  }
  ```
- **Response Body (`ExtractResponse`)**:
  ```json
  {
    "note_id": 2,
    "items": [
      { "id": 1, "text": "Update database schema" },
      { "id": 2, "text": "Check client billing" }
    ]
  }
  ```

#### 2. Extract (LLM-based)
- **Method / Path**: `POST /action-items/extract-llm`
- **Description**: Sends input text to the Ollama `llama3.1:8b` model for intelligent structure parsing.
- **Request Body (`ExtractRequest`)**: (Same as above)
- **Response Body (`ExtractResponse`)**: (Same as above)

#### 3. List Action Items
- **Method / Path**: `GET /action-items`
- **Description**: Lists action items. Supports optional query filtering.
- **Query Parameters**: `note_id` (optional, integer)
- **Response Body**: Array of `ActionItemRow` elements containing `id`, `note_id`, `text`, `done` (boolean), and `created_at`.

#### 4. Mark Action Item Done
- **Method / Path**: `POST /action-items/{action_item_id}/done`
- **Description**: Toggles or updates the done/completed status of a specific item.
- **Request Body (`MarkDoneRequest`)**:
  ```json
  {
    "done": true
  }
  ```
- **Response Body (`MarkDoneResponse`)**:
  ```json
  {
    "id": 1,
    "done": true
  }
  ```

---

## Running the Test Suite

The test suite validates the regex rules and heuristic sentence parsing behaviors of the extraction utility. 

You can run tests using `pytest` inside the conda environment or via poetry. Execute the command from the **project workspace root**:

```bash
# Running via activated Conda environment
pytest week2/tests

# Running via poetry
poetry run pytest week2/tests
```

*Note: Since LLM-based extractions depend on local Ollama server availability and status, current test suites focus primarily on deterministic heuristic behaviors.*

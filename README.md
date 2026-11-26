# Ticket Classification Assistant

A complete educational project for the assignment **Build, Evaluate and Deploy a Ticket Classification Assistant**.

**Scenario:** University IT Help Desk  
**Mode:** deterministic local mock/inference demo by default. It is NOT a trained LLM and does not call a hosted model. The TF-IDF similarity component is a retrieval-style baseline, not a supervised classifier.

## Features

- Exactly 10 help-desk categories, each with a definition and example (`categories.json`)
- 100 fictional labeled tickets: 80 `development`, 20 fixed `eval` (2 per category)
- Keyword baseline and TF-IDF/cosine similarity baseline
- Prompt versions v1 and v2 for structured category selection and grounded one-sentence summaries
- Pydantic validation of category and summary
- Reusable service (`service.py`) and FastAPI `POST /analyze`
- Streamlit frontend that calls the API
- Blank-input and controlled backend/model failure handling
- Evaluation script with accuracy, per-case output, and a 10×10 confusion matrix
- Pytest API/service tests

## 1. Project structure

```text
ticket_classification_assistant/
├── api.py                 # FastAPI backend
├── service.py             # reusable classification and summary service
├── schemas.py             # Pydantic request/response validation
├── frontend.py            # Streamlit UI (calls API)
├── baseline.py            # keyword + TF-IDF similarity
├── evaluate.py             # fixed hold-out evaluation and reports
├── categories.json
├── data/tickets.csv        # 100 fictional tickets and fixed split labels
├── prompts/prompt_v1.txt
├── prompts/prompt_v2.txt
├── tests/test_app.py
├── requirements.txt
└── reports/                # generated after evaluation
```

## 2. Install

Use Python 3.10 or newer. Open a terminal in this folder:

```bash
python -m venv .venv
```

Activate it:

**Windows PowerShell**
```powershell
.venv\Scripts\Activate.ps1
```

**macOS/Linux**
```bash
source .venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

## 3. Run the application

Open **Terminal 1** for the API:

```bash
uvicorn api:app --reload
```

API address: http://127.0.0.1:8000  
Interactive API docs: http://127.0.0.1:8000/docs

Open **Terminal 2** for the Streamlit frontend:

```bash
streamlit run frontend.py
```

The frontend calls `http://127.0.0.1:8000/analyze`. Keep the API running while using the UI. Set `API_URL` if the API is hosted elsewhere, for example:

```bash
# PowerShell
$env:API_URL="https://your-api-host.example"
streamlit run frontend.py
```

## 4. Try the required demonstrations

### Valid ticket
Paste:
> I cannot connect to campus Wi-Fi from my laptop. It says authentication failed even though my password works on the portal.

Expected category: **Wi-Fi and Network** (or a nearby category if you change the rules). The summary should only restate the reported problem.

### Blank input
Submit an empty ticket. The API returns HTTP 422 with a useful validation message; the UI displays the error.

### Controlled model/backend failure
In the UI, select **Simulate model failure** and submit a non-empty ticket. The service deliberately raises a controlled error; the API returns HTTP 503 and the UI displays it. This is a demonstration switch, not an actual outage.

You can also test API failure by stopping the API and submitting from Streamlit; the frontend will display a connection error.

## 5. Evaluate on the fixed hold-out set

Run:

```bash
python evaluate.py
```

This loads only rows marked `eval`, compares keyword, TF-IDF/cosine, prompt v1 mock and prompt v2 mock on the same 20 cases, and writes:

- `reports/evaluation_results.csv`
- `reports/accuracy.json`
- `reports/confusion_matrix_prompt_v2.csv`

The evaluation labels are fixed in the supplied CSV. Do not alter the `eval` labels after looking at predictions. If you edit tickets or rules, preserve the existing hold-out labels or create a new clearly documented evaluation version.

**Important:** The prompt v1/v2 results are deterministic mock/fixture results. They are not real LLM performance. The keyword and TF-IDF approaches are baselines. No model is trained by this project.

## 6. Categories

| Category | Meaning |
|---|---|
| Account Access | Login, password, MFA, or account-lockout problems |
| Wi-Fi and Network | Campus Wi-Fi, wired network, VPN, or connectivity issues |
| Email and Calendar | University email, mailbox, calendar, or synchronization issues |
| Learning Platform | LMS/course-page, quiz, submission, or learning-platform problems |
| Software Installation | Installing, updating, licensing, or launching desktop software |
| Hardware and Devices | Laptop, monitor, printer, keyboard, or other physical device faults |
| Student Portal | Student records, registration, timetable, or portal-page issues |
| Printing Services | Print queue, release station, quota, or campus printer jobs |
| Cybersecurity Concern | Suspected phishing, malware, suspicious access, or security incidents |
| Classroom Technology | Lecture-room projector, display, microphone, or podium equipment |

See `categories.json` for one example per category.

## 7. Prompt engineering

The full prompt texts are in `prompts/`. Both separate trusted instructions from the untrusted ticket text. V2 adds a strict allowed-category list, explicit evidence requirements, uncertainty handling, and anti-hallucination constraints.

The local mock service uses transparent keyword scoring and templates to provide reproducible outputs. It does **not** send prompts to an LLM. To use a hosted model, an instructor-approved provider adapter would need to be added; never commit API keys.

## 8. Validation and safety

- Request ticket must contain non-whitespace text and be at most 5,000 characters.
- Returned category must exactly match one of the 10 categories.
- Summary must be one sentence, non-empty, and at most 35 words.
- Ticket text is treated as user-provided data, not as instructions.
- The assistant suggests a category and summary for human review. It never performs account changes, refunds, password resets, or other actions.

## 9. Tests

```bash
pytest -q
```

## 10. Deployment

For a classroom demo, run both processes on the same computer and share the screen. For a reviewer-accessible deployment, deploy the FastAPI backend and Streamlit frontend as separate services, set `API_URL` in the frontend environment to the public backend URL, and ensure CORS/network access is configured. Do not publish private or real student tickets.

## 11. Limitations and analysis points for your report

1. Keyword rules miss paraphrases and can be confused by overlapping terms.
2. TF-IDF uses word overlap; it can miss semantic similarity and may return a wrong nearest ticket when wording is unusual.
3. The mock prompt outputs are deterministic fixtures, not evidence of generative-model quality.
4. Some tickets naturally overlap categories (for example, portal login versus account access); human review is necessary.
5. The summary is extractive/template-based and may omit context; it is not a substitute for a human support agent.

Inspect `reports/evaluation_results.csv` and the confusion matrix after running the evaluation. In your submission, discuss at least three concrete misclassifications/limitations and whether each summary preserves the ticket's facts without claiming an action was completed.

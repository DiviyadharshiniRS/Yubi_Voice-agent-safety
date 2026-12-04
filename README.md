# Voice Agent Safety & Invariant Verification

**Yubi Engineering Campus Challenge — Problem 4**

## 1. Overview

A safety-auditing framework for reviewing structured conversations handled by AI voice agents.

The system identifies potential policy-related violations, preserves original transcript evidence, validates system invariants, and stores audit records for subsequent review.

The current implementation uses configurable deterministic phrase matching. Detected findings are marked for contextual review and are not automatically treated as confirmed violations.

## 2. Architecture

The system follows a modular processing pipeline:

1. **Ingestion:** Validates call identifiers, agent identifiers, timestamps, transcript structure, speaker roles, and input size.
2. **Preprocessing:** Normalizes transcript text while preserving the original content.
3. **Detection:** Matches configured policy phrases against messages from applicable speakers.
4. **Safety Analysis:** Marks detected findings for contextual review.
5. **Invariant Validation:** Checks call identity, policy references, message indices, and evidence integrity.
6. **Audit Storage:** Persists findings and processing results in SQLite.
7. **Reporting:** Summarizes calls, findings, severity, policies, and processing status.

## 3. Project Structure

```text
YubiChallenge/
├── app.py
├── src/
│   ├── __init__.py
│   ├── config.py
│   ├── ingestion.py
│   ├── preprocessing.py
│   ├── main.py
│   ├── reporting.py
│   ├── audit/
│   │   ├── __init__.py
│   │   └── audit_logger.py
│   ├── detection/
│   │   ├── __init__.py
│   │   ├── rule_engine.py
│   │   └── safety_analyzer.py
│   └── validation/
│       ├── __init__.py
│       └── invariants.py
├── data/
│   ├── policies.json
│   └── sample_calls.json
├── tests/
├── .gitignore
├── Dockerfile
├── README.md
├── SUBMISSION.md
└── requirements.txt
```

## 4. Requirements

- Python 3.12
- Dependencies listed in `requirements.txt`

## 5. Installation and Setup

Clone the repository:

```bash
git clone <YOUR_GITHUB_REPOSITORY_URL>
cd YubiChallenge
```

Create a virtual environment:

```bash
python -m venv .venv
```

Activate it.

**Windows CMD:**

```cmd
.venv\Scripts\activate
```

**Linux/macOS:**

```bash
source .venv/bin/activate
```

Install the pinned dependencies:

```bash
python -m pip install -r requirements.txt
```

## 6. Run the Application

Start the Streamlit dashboard:

```bash
streamlit run app.py
```

Open the local URL displayed in the terminal, normally:

```text
http://localhost:8501
```

The dashboard provides:

- Safety monitoring dashboard
- JSON conversation upload and audit execution
- Potential findings and supporting evidence
- Findings view
- Audit history

## 7. Run Batch Evaluation

Execute the command-line evaluation pipeline:

```bash
python -m src.main
```

This processes the sample conversations in:

```text
data/sample_calls.json
```

The application prints a structured JSON report containing individual call results, detected findings, and audit summaries.

## 8. Run Automated Tests

Execute the complete test suite:

```bash
python -m unittest discover -s tests -v
```

The automated tests cover:

- Input validation
- Policy detection
- Safe and unsafe conversation cases
- Text preprocessing
- Invariant verification
- Audit logging
- Reporting
- Edge cases
- Concurrent processing
- Performance-related checks

## 9. Input Data Format

The application accepts structured JSON conversation records.

Each call contains:

| Field | Description |
|---|---|
| `call_id` | Unique conversation identifier |
| `agent_id` | Voice-agent identifier |
| `timestamp` | ISO 8601 timestamp with timezone |
| `transcript` | List of conversation messages |

Each transcript message contains:

| Field | Description |
|---|---|
| `speaker` | `customer`, `agent`, or `system` |
| `text` | Conversation message content |

Refer to `data/sample_calls.json` for an example input.

## 10. Policy Configuration

Policies are maintained in:

```text
data/policies.json
```

The configuration defines policy identifiers, categories, severity levels, applicability to speakers, and detection phrases.

The included policy examples and sample conversations are illustrative configurations, not official Yubi policy data.

## 11. Docker Execution

Build the Docker image:

```bash
docker build -t voice-agent-auditor .
```

Run the application:

```bash
docker run --rm -p 8501:8501 voice-agent-auditor
```

Open:

```text
http://localhost:8501
```

## 12. Current Scope and Limitations

- The current input is structured conversation text, not raw audio.
- The detection engine uses configurable deterministic phrase matching.
- Complex paraphrases, negation, and conversational context may not be detected reliably.
- Potential findings require contextual review.
- The current implementation uses SQLite for audit persistence.
- Production-scale capacity and performance under peak concurrent workloads require further evaluation.

## 13. Reproducibility and Data Handling

- Python dependencies are pinned in `requirements.txt`.
- The local virtual environment is excluded from version control.
- Local SQLite databases and generated cache files are excluded.
- Environment variables and secret files must not be committed.
- Sample policy configurations and evaluation data are maintained in the repository.
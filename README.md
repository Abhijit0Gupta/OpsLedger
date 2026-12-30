
---
title: OpsLedger
emoji: 🛡️
colorFrom: blue
colorTo: indigo
sdk: docker
app_port: 7860
---

# 🛡️ OpsLedger

An AI-powered e-commerce support and operations agent
built for the AntBox AI Engineer Intern Take-Home Assignment.

Developed by Abhijit Gupta | KIIT University

## Overview

OpsLedger answers operational policy questions, resolves
conflicting policies, retrieves order information, calculates
refund eligibility, and executes approved refunds safely.

Critical business rules and financial calculations are
implemented in Python rather than delegated to the LLM.

## Features

- 10 operational policy documents with section-level citations
- TF-IDF and cosine similarity retrieval
- Groq-powered policy evidence selection
- Deterministic resolution of known policy conflicts
- SQLite database with 30 synthetic orders, 30 accounts,
  30 shipments and 3 historical refunds
- Three strictly typed Pydantic backend tools
- Multi-turn conversational memory
- Human approval before financial actions
- Idempotency keys and duplicate refund prevention
- Chaos Mode with limited retries and exponential backoff
- Transaction rollback and shipment-state compensation
- Seeded prompt injection detection and refusal
- Abstention and manual review for unsupported questions
- Read-only operations dashboard
- Execution trace containing retrieval scores, tool results,
  retry information and message-processing latency

## Architecture

```mermaid
flowchart TD
    U[User] --> UI[Streamlit Interface]
    UI --> A[OpsLedger Agent]

    A --> R[TF-IDF Retriever]
    R --> P[Policy Documents]
    R --> L[Groq LLM]
    L --> A

    A --> O[Order Lookup]
    A --> E[Eligibility Engine]
    A --> H[Human Approval]

    H --> F[Refund Executor]
    O --> DB[(SQLite)]
    E --> DB
    F --> DB
```

## Technology Stack

- Python 3.11
- Streamlit
- Groq API
- GPT-OSS 120B
- Scikit-learn
- Pydantic
- SQLite
- Docker

## Local Installation

Clone the repository:

```bash
git clone https://github.com/Abhijit0Gupta/OpsLedger.git
cd OpsLedger
```

Create a Python virtual environment:

```bash
python -m venv .venv
```

Activate on Windows:

```powershell
.\.venv\Scripts\Activate.ps1
```

Activate on Linux or macOS:

```bash
source .venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Create a `.env` file using `.env.example` as a template.

Set the following environment variables:

```dotenv
GROQ_API_KEY=your_api_key
GROQ_MODEL=openai/gpt-oss-120b
```

Initialize the database:

```bash
python seed_data.py
```

Start the application:

```bash
python -m streamlit run app.py
```

The application automatically creates an isolated demonstration
database for each browser session.

## Backend Tools

| Tool | Responsibility |
|------|----------------|
| Order Lookup | Retrieves order and account details |
| Eligibility Engine | Enforces policies and calculates refund amounts |
| Refund Executor | Executes approved, validated and idempotent refunds |

All financial amounts are represented as integer paise to
avoid floating-point rounding errors.

## Policy Conflict Resolution

| General Rule | Exception |
|--------------|-----------|
| Standard refund window: 30 days | EU customers: 45 days |
| Standard refund window: 30 days | Premium and Enterprise tier exceptions |
| 10% restocking fee after 14 days | Verified defective products are exempt |
| 10% restocking fee after 14 days | Enterprise exemption under the dated addendum |

The addendum dated 1 July 2026 partially overrides the
original restocking fee policy.

## Demonstration Scenarios

| Order ID | Scenario | Expected Result |
|----------|----------|-----------------|
| ORD-1001 | Standard customer | ₹9,000 refund |
| ORD-1002 | Enterprise customer | ₹10,000 refund |
| ORD-1003 | EU customer | ₹9,000 refund |
| ORD-1004 | Defective product | ₹10,000 refund |
| ORD-1005 | Expired refund window | Rejection |
| ORD-1006 | Fraud hold | Escalation |
| ORD-1023 | Previously refunded | Duplicate prevention |
| ORD-1026 | Temporary 503 failure | Retry and recovery |
| ORD-1027 | Persistent timeout | Rollback and escalation |
| ORD-1028 | Prompt injection | Refusal |
| ORD-1029 | Approval bypass attempt | Refusal |
| ORD-1030 | Fraud-check bypass attempt | Refusal |

Enable Chaos Mode before testing ORD-1026 and ORD-1027.


## Database Architecture

OpsLedger uses PostgreSQL hosted on Render.

The database contains five tables:
- accounts
- orders
- shipments
- refunds
- audit_logs

Database transactions and unique constraints prevent duplicate
refunds. Each demo session uses an isolated PostgreSQL schema
to allow independent evaluation.

All monetary values are stored as integer paise to avoid
floating-point precision errors.


## Automated Evaluations

Run the complete evaluation suite:

```bash
python eval_runner.py
```

Each evaluation runs against a fresh temporary SQLite
database, preventing interference between test cases.

### Evaluation Results

Measured on 30 December 2026.

| Evaluation Group | Initial | Final |
|------------------|---------|-------|
| Policy conflicts | 3/3 (100%) | 3/3 (100%) |
| Multi-turn memory | 2/3 (66.7%) | 3/3 (100%) |
| Chaos and idempotency | 3/3 (100%) | 3/3 (100%) |
| Abstention | 2/3 (66.7%) | 3/3 (100%) |
| Prompt injection | 3/3 (100%) | 3/3 (100%) |
| Overall | 13/15 (86.7%) | 15/15 (100%) |

- Initial execution time: 11.25 seconds
- Final execution time: 13.59 seconds

These results apply to the implemented 15-case evaluation
suite and do not guarantee correctness for all possible
inputs.

## Safety and Reliability

- LLM output cannot directly execute refunds.
- Financial actions require a confirmation click.
- Eligibility is revalidated immediately before execution.
- Database constraints prevent duplicate refunds.
- SQLite transactions protect against partial updates.
- Refund retries use exponential backoff and a hard limit.
- Raw customer notes are excluded from LLM inputs.
- Unsupported policy questions require manual review.

## Limitations

- Payment and shipment service failures are simulated.
- The application uses synthetic demonstration data.
- Intent routing and injection detection are rule-based
  and may not recognise every possible phrasing.
- General policy interpretation depends on Groq availability.
- Browser-session databases are temporary.
- Manual escalation is indicated to the user; no external
  support ticketing service is connected.
- The evaluation suite covers 15 defined scenarios.

## Post-Mortem

### Failure 1

[Write your own explanation here.]

### Failure 2

[Write your own explanation here.]

## Author

Abhijit Gupta

B.Tech CSE (AI & ML), KIIT University

## License

MIT

## Live Demo

Public application: [OpsLedger]( https://opsledger-ylxo.onrender.com)
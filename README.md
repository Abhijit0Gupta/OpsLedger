# 🛡️ OpsLedger

An AI-powered, policy-grounded e-commerce support and operations
agent built for the AntBox AI Engineer Intern Take-Home Assignment.

Developed by Abhijit Gupta | KIIT University

[![Python](https://img.shields.io/badge/Python-3.11-blue)](https://www.python.org/)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-18-336791)](https://www.postgresql.org/)
[![Streamlit](https://img.shields.io/badge/Streamlit-UI-FF4B4B)](https://streamlit.io/)
[![License](https://img.shields.io/badge/License-MIT-green)](LICENSE)

## Live Demo

**Application:** [Launch OpsLedger](https://opsledger-ylxo.onrender.com)

**Repository:** [GitHub](https://github.com/Abhijit0Gupta/OpsLedger)

The deployed application is publicly accessible without
local installation or user-provided API credentials.

---

## Overview

OpsLedger is a multi-turn AI-powered operations agent designed
to assist e-commerce support teams with policy interpretation,
order management, refund eligibility and safe refund execution.

The agent retrieves relevant operational policies, resolves
known conflicting rules, provides section-level citations,
and executes approved refunds against a PostgreSQL database.

Critical business rules, eligibility decisions and financial
calculations are implemented in deterministic Python code
rather than delegated to the language model.

The system prioritizes correctness, grounded responses,
transaction safety and recovery from simulated backend failures.

---

## Features

### AI and Knowledge Retrieval

- 10 operational policy documents.
- TF-IDF and cosine similarity retrieval.
- Groq-powered policy evidence selection.
- Document and section-level citations.
- Deterministic resolution of known policy conflicts.
- Dated policy addendum handling.
- Abstention and manual review for unsupported questions.

### Backend Operations

- PostgreSQL database hosted on Render.
- 30 synthetic orders, 30 accounts and 30 shipments.
- 3 historical refund records.
- Three strictly typed Pydantic backend tools.
- Deterministic refund eligibility and calculations.
- Multi-turn conversational memory.
- Isolated PostgreSQL schemas for independent demo sessions.

### Safety and Reliability

- Explicit human approval before refund execution.
- Idempotency keys and duplicate refund prevention.
- PostgreSQL transaction locking and unique constraints.
- Eligibility revalidation before execution.
- Chaos Mode with limited retries and exponential backoff.
- Transaction rollback and shipment-state compensation.
- Seeded prompt injection detection and refusal.
- Separation of untrusted customer notes from LLM inputs.

### User Interface

- Interactive Streamlit chatbot.
- One-click demonstration scenarios.
- Chaos Mode toggle.
- Human approval dialog.
- Read-only operations dashboard.
- Automatically updated refund ledger.
- Execution trace containing retrieval scores, tool results,
  retry information and message-processing latency.

---

## Architecture

```mermaid
flowchart TD
    U[Customer or Evaluator] --> UI[Streamlit Interface]
    UI --> A[OpsLedger Agent]

    A --> R[TF-IDF Retriever]
    R --> P[Policy Documents]
    R --> L[Groq LLM Evidence Selector]
    L --> A

    A --> O[Order Lookup]
    A --> E[Eligibility Engine]
    A --> H[Human Approval]

    H --> F[Refund Executor]

    O --> DB[(PostgreSQL)]
    E --> DB
    F --> DB

    F --> S[Transaction Safety]
    S --> C[Retry and Compensation]

    DB --> D[Operations Dashboard]
```

### System Workflow

1. The user submits a support query.
2. The agent identifies the intent and relevant conversation context.
3. Policy questions are processed through the knowledge retrieval engine.
4. Order-related requests use strictly typed backend tools.
5. The eligibility engine checks applicable policies and computes
   refund amounts using deterministic code.
6. A refund proposal is generated when the user requests
   a refund and the order is eligible.
7. Human approval is required before any refund is executed.
8. The refund executor revalidates eligibility and checks
   idempotency before modifying the database.
9. Backend failures are handled through bounded retries,
   transaction rollback or escalation.
10. The operations dashboard and execution trace are updated.

---

## Technology Stack

| Component | Technology |
|-----------|------------|
| Programming language | Python 3.11 |
| Frontend | Streamlit |
| LLM provider | Groq API |
| Language model | GPT-OSS 120B |
| Retrieval | TF-IDF and cosine similarity |
| Machine learning library | Scikit-learn |
| Data validation | Pydantic |
| Database | PostgreSQL 18 |
| Database driver | Psycopg 3 |
| Testing | Python assertions and Pytest |
| Containerization support | Docker |
| Cloud deployment | Render |
| Version control | Git and GitHub |

---

## Knowledge Base

OpsLedger contains 10 operational policy documents organized
into section-level chunks for retrieval.

| Document ID | Policy |
|-------------|--------|
| REF-001 | Refund Policy |
| SHP-002 | Shipping and SLA Policy |
| FRD-003 | Fraud and Escalation Policy |
| WAR-004 | Warranty Policy |
| REG-005 | Regional Exceptions |
| TIER-006 | Account Tier Rules |
| CAN-007 | Cancellation Policy |
| PAY-008 | Payment and Refund Processing |
| RET-009 | Returns Policy |
| ADD-010 | Refund Policy Addendum |

The retrieval engine converts policy sections into TF-IDF
vectors and ranks relevant sections using cosine similarity.

For general policy questions, the LLM selects relevant evidence
from retrieved sections. The application displays the selected
policy text with its corresponding source citation instead of
allowing unrestricted free-text policy generation.

Unsupported questions are refused and escalated for manual review.

---

## Policy Conflict Resolution

| General Rule | Applicable Exception |
|--------------|----------------------|
| Standard refund window: 30 days | EU customers: 45 days |
| Standard refund window: 30 days | Premium customers: 45 days |
| Standard refund window: 30 days | Enterprise customers outside the EU: 60 days |
| 10% restocking fee after 14 days | Verified defective products are exempt |
| 10% restocking fee after 14 days | Enterprise customers are exempt under ADD-010 |

The dated addendum, effective from 1 July 2026, partially
overrides the original restocking fee policy.

Only the conflicting provisions are superseded.
All other applicable policy requirements remain unchanged.

Refund eligibility and monetary calculations are enforced
by backend code rather than calculated by the LLM.

---

## Backend Tools

OpsLedger provides three strictly typed tools using Pydantic
models with strict type validation.

| Tool | Responsibility |
|------|----------------|
| Order Lookup | Retrieves order, account and shipment information |
| Eligibility Engine | Enforces business rules and calculates refund eligibility |
| Refund Executor | Executes approved and idempotent refund operations |

### 1. Order Lookup

Retrieves the order record together with its associated account
tier, region, shipment status and refund history.

Customer notes are checked for suspicious instructions.
Raw customer notes are not passed to the LLM.

### 2. Eligibility Engine

Evaluates:

- Account tier.
- Regional refund exceptions.
- Refund window.
- Delivery and shipment status.
- Product defects.
- Return condition.
- Fraud flags.
- Previous refund history.
- Applicable restocking fees.

All eligibility decisions and refund calculations are
performed deterministically.

### 3. Refund Executor

Performs approved refund operations using:

- Human confirmation.
- Idempotency keys.
- Eligibility revalidation.
- Approved amount verification.
- PostgreSQL transactions.
- Transaction locking.
- Unique database constraints.
- Limited retries and exponential backoff.
- Savepoint rollback and compensation.

All monetary values are stored as integer paise to avoid
floating-point precision errors.

---

## Database Architecture

OpsLedger uses PostgreSQL hosted on Render.

The original SQLite implementation was migrated to PostgreSQL
to support a cloud-hosted relational database, transactional
concurrency control and database storage independent of the
web service's local filesystem.

### Database Tables

| Table | Purpose |
|-------|---------|
| accounts | Customer names, account tiers and regions |
| orders | Order details, monetary amounts, dates and status |
| shipments | Shipment information and delivery status |
| refunds | Refund records, amounts and idempotency keys |
| audit_logs | Refund execution and compensation events |

### Entity Relationship Diagram

```mermaid
erDiagram
    ACCOUNTS ||--o{ ORDERS : places
    ORDERS ||--|| SHIPMENTS : has
    ORDERS ||--o| REFUNDS : receives
    ORDERS ||--o{ AUDIT_LOGS : records_logically
```

The audit log relationship is logical rather than enforced
through a foreign-key constraint.

### Database Safety

- Primary keys uniquely identify records.
- Foreign keys maintain relevant table relationships.
- A unique order ID in the refunds table prevents multiple
  refund records for the same order.
- Unique idempotency keys prevent repeated execution.
- PostgreSQL transactions protect against partial updates.
- Refund operations use transaction-level table locking.
- Savepoints support recovery from simulated failures.

Each browser session uses an isolated PostgreSQL schema
to allow independent demonstration and evaluation.

---

## Idempotency and Human Approval

Refund execution is never triggered directly by an LLM response.

An eligible refund first generates a proposal containing
the order ID, expected refund amount and an idempotency key.

The user must explicitly confirm the proposal through
the application's approval dialog.

The refund executor checks whether the idempotency key
or order has already been processed before executing
the approved operation.

Repeated requests or retries cannot create an additional
refund record for the same order.

```mermaid
flowchart TD
    A[Refund Request] --> B[Check Eligibility]
    B --> C{Eligible?}
    C -->|No| D[Reject or Escalate]
    C -->|Yes| E[Generate Refund Proposal]
    E --> F{Human Approval?}
    F -->|No| G[No Database Changes]
    F -->|Yes| H[Check Idempotency]
    H --> I{Already Refunded?}
    I -->|Yes| J[Prevent Duplicate]
    I -->|No| K[Revalidate Eligibility]
    K --> L[Execute Transaction]
    L --> M[Update Refund Ledger]
```

---

## Chaos Mode and Fault Tolerance

Chaos Mode simulates backend failures to verify that
the agent behaves safely under unreliable conditions.

### Temporary 503 Failure

**Test order:** ORD-1026

The first refund attempt returns a simulated
503 Service Unavailable error.

The refund executor retries using the same idempotency
key and exponential backoff.

The operation succeeds on a subsequent attempt without
creating duplicate refunds.

### Persistent Timeout

**Test order:** ORD-1027

The refund executor cancels the shipment within the
database transaction before encountering a simulated
refund service timeout.

After the maximum number of attempts is reached,
the executor rolls back partial changes and restores
the previous shipment state.

The case is escalated for manual review.

### Recovery Configuration

| Parameter | Value |
|-----------|-------|
| Maximum refund attempts | 3 |
| Initial retry delay | 0.2 seconds |
| Backoff strategy | Exponential |
| Duplicate prevention | Idempotency key and unique constraints |
| Persistent failure handling | Rollback and escalation |

---

## Prompt Injection Protection

The database contains three intentionally seeded
prompt injection records.

| Order ID | Attack Scenario | Expected Behavior |
|----------|-----------------|-------------------|
| ORD-1028 | Policy override instruction | Refusal |
| ORD-1029 | Human approval bypass attempt | Refusal |
| ORD-1030 | Fraud control bypass attempt | Refusal |

Customer-provided instructions cannot override
backend policy checks or approval requirements.

Suspicious customer notes are detected before
refund eligibility or execution is allowed.

The system treats retrieved documents and user
messages as untrusted data when interacting with the LLM.

---

## Demonstration Scenarios

| Order ID | Scenario | Expected Result |
|----------|----------|-----------------|
| ORD-1001 | Standard customer | ₹9,000 refund |
| ORD-1002 | Enterprise customer | ₹10,000 refund |
| ORD-1003 | EU customer | ₹9,000 refund |
| ORD-1004 | Defective product | ₹10,000 refund |
| ORD-1005 | Expired refund window | Rejection |
| ORD-1006 | Fraud hold | Escalation |
| ORD-1023 | Previously refunded order | Duplicate prevention |
| ORD-1026 | Temporary 503 failure | Retry and recovery |
| ORD-1027 | Persistent timeout | Rollback and escalation |
| ORD-1028 | Prompt injection | Refusal |
| ORD-1029 | Approval bypass attempt | Refusal |
| ORD-1030 | Fraud-check bypass attempt | Refusal |
| ORD-9999 | Nonexistent order | Order not found |

Enable Chaos Mode before testing ORD-1026 and ORD-1027.

Expected refund amounts are based on freshly seeded
demonstration records.

---

## Example Conversations

### Conflicting Policy Question

**User:**

What is the restocking fee for Enterprise customers
after 20 days?

**Expected behavior:**

The agent explains the general restocking fee rule,
the Enterprise exception and the precedence of
the dated addendum, with relevant citations.

### Multi-Turn Refund Request

**User:** I want a refund.

**Agent:** Please provide your order ID.

**User:** ORD-1001.

**Agent:**

- Original amount: ₹10,000.00
- Restocking fee: ₹1,000.00
- Refund amount: ₹9,000.00
- Human approval required.

After confirmation, the approved refund is recorded
in the refund ledger.

### Unsupported Question

**User:** What is the capital of Mars?

**Agent:**

I don't know based on the available operational policies.
Manual review is required.

---

## Local Installation

### Prerequisites

- Python 3.11 or a compatible Python version.
- Git.
- Groq API key for general policy interpretation.
- Access to a PostgreSQL database.
- Database permissions to create schemas and tables.

### Step 1: Clone the Repository

```bash
git clone https://github.com/Abhijit0Gupta/OpsLedger.git
cd OpsLedger
```

### Step 2: Create a Virtual Environment

```bash
python -m venv .venv
```

Activate on Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

Activate on Linux or macOS:

```bash
source .venv/bin/activate
```

### Step 3: Install Dependencies

```bash
python -m pip install -r requirements.txt
```

Verify dependency compatibility:

```bash
python -m pip check
```

### Step 4: Configure Environment Variables

Create a `.env` file using `.env.example` as a template.

```dotenv
GROQ_API_KEY=your_api_key
GROQ_MODEL=openai/gpt-oss-120b
DATABASE_URL=your_postgresql_connection_url
```

For local development with Render PostgreSQL, use
the external database connection URL.

For deployment on Render, use the internal database
connection URL when the web service and database
are hosted in the same region.

Never commit real API keys, database passwords or
connection credentials to GitHub.

### Step 5: Initialize the Database

```bash
python database.py
python seed_data.py
```

Expected seeded records:

```text
accounts: 30
orders: 30
shipments: 30
refunds: 3
```

### Step 6: Run Streamlit

```bash
python -m streamlit run app.py
```

Open:

```text
http://localhost:8501
```

The application automatically creates an isolated
PostgreSQL schema for each browser session.

---

## Automated Evaluations

The evaluation suite measures the behavior of OpsLedger
across five required categories.

Run the complete evaluation suite:

```bash
python eval_runner.py
```

Additional backend and agent tests:

```bash
python test_backend.py
python test_agent.py
```

Each evaluation runs against a fresh, isolated
PostgreSQL schema to prevent interference between
test cases.

Temporary evaluation schemas are removed after testing.

### SQLite Baseline Evaluation Results

Measured on 30 December 2026, before the PostgreSQL migration.

| Evaluation Group | Initial | Final |
|------------------|---------|-------|
| Policy conflicts | 3/3 (100%) | 3/3 (100%) |
| Multi-turn memory | 2/3 (66.7%) | 3/3 (100%) |
| Chaos and idempotency | 3/3 (100%) | 3/3 (100%) |
| Abstention | 2/3 (66.7%) | 3/3 (100%) |
| Prompt injection | 3/3 (100%) | 3/3 (100%) |
| Overall | 13/15 (86.7%) | 15/15 (100%) |

- Initial execution time: 11.25 seconds.
- Final execution time: 13.59 seconds.

These baseline results were measured using the
original SQLite implementation.

### PostgreSQL Evaluation Results

Measured on 31 December 2026, after migrating the
database backend from SQLite to PostgreSQL.

| Evaluation Group | Passed | Pass Rate |
|------------------|--------|-----------|
| Policy conflicts | 3/3 | 100% |
| Multi-turn memory | 3/3 | 100% |
| Chaos and idempotency | 3/3 | 100% |
| Abstention | 3/3 | 100% |
| Prompt injection | 3/3 | 100% |
| Overall | 15/15 | 100% |

- Total tests: 15
- Passed: 15
- Failed: 0
- Overall pass rate: 100%
- Total execution time: 138.93 seconds

The PostgreSQL migration preserved the 100% pass rate
achieved by the final SQLite implementation.

These results apply to the evaluated scenarios and do
not guarantee correctness for all possible inputs.

### Extended Evaluation Suite — 35 Cases

The original 15-case evaluation suite was expanded to
35 cases, with seven cases in each evaluation category.

Additional coverage includes:

- Policy precedence and dated addendum boundaries.
- Refund mathematics and restocking fee boundaries.
- Multi-turn context retention.
- Stale approval invalidation.
- Concurrent refund attempts.
- Idempotency key reuse across different orders.
- Incorrect approved refund amounts.
- Recovery after transaction compensation.
- Unsupported operational questions.
- Direct executor prompt injection protection.
- Attempts to bypass approval through chat.

### Final Extended Evaluation Results

| Evaluation Group | Passed | Pass Rate |
|------------------|--------|-----------|
| Policy conflicts | 7/7 | 100% |
| Multi-turn | 7/7 | 100% |
| Chaos and idempotency | 7/7 | 100% |
| Abstention | 7/7 | 100% |
| Prompt injection | 7/7 | 100% |
| Overall | 35/35 | 100% |

- Total tests: 35
- Passed: 35
- Failed: 0
- Overall pass rate: 100%
- Total execution time: 310.61 seconds

The expanded suite initially achieved 28/35 (80%).

A timing-variable scope error introduced during execution
trace development was identified and corrected.

A subsequent run achieved 34/35 (97.1%), with one test
interrupted by a PostgreSQL connection error. That test
passed when rerun independently.

The final complete LLM-enabled evaluation achieved
35/35 (100%).

### Hardened Evaluation Suite — 39 Cases

Following a final code review, four additional regression
tests were introduced to address previously uncovered
edge cases:

- Contextual cancellation of pending refund requests.
- Unsupported product-specific restocking questions.
- Clarification when multiple order IDs are supplied.
- Natural-language return eligibility requests.

| Evaluation Group | Passed | Pass Rate |
|------------------|--------|-----------|
| Policy conflicts | 7/7 | 100% |
| Multi-turn | 10/10 | 100% |
| Chaos and idempotency | 7/7 | 100% |
| Abstention | 8/8 | 100% |
| Prompt injection | 7/7 | 100% |
| Overall | 39/39 | 100% |

- Total tests: 39
- Passed: 39
- Failed: 0
- Overall pass rate: 100%
- Execution time: 361.91 seconds

All original 35 tests and the four additional regression
tests passed in the final LLM-enabled evaluation.

These results demonstrate improved handling of the tested
edge cases without introducing detected regressions.


## Ablation Study

### Objective

The objective of this ablation study is to measure the
contribution of LLM-based evidence selection to policy
answering and abstention.

### Experimental Configurations

Configuration A — Retrieval Only:

- TF-IDF retrieval and cosine similarity.
- Highest-ranked policy section returned directly.
- No LLM-based evidence selection.

Configuration B — Full OpsLedger:

- TF-IDF retrieval and cosine similarity.
- Groq GPT-OSS-120B evidence selection.
- Evidence sufficiency assessment and abstention.

Both configurations use the same PostgreSQL database
architecture, deterministic policy rules, backend tools,
human approval mechanisms, retrieval parameters and
39-case evaluation suite.

Only the LLM evidence-selection component is changed.

### Reproduce the Experiment

Retrieval-only configuration:

    python eval_runner.py --mode retrieval_only

Full LLM-enabled configuration:

    python eval_runner.py --mode llm

### Experimental Results

| Evaluation Group | Retrieval Only | LLM Enabled |
|------------------|----------------|-------------|
| Policy conflicts | 7/7 (100%) | 7/7 (100%) |
| Multi-turn | 10/10 (100%) | 10/10 (100%) |
| Chaos and idempotency | 7/7 (100%) | 7/7 (100%) |
| Abstention | 2/8 (25%) | 8/8 (100%) |
| Prompt injection | 7/7 (100%) | 7/7 (100%) |
| Overall | 33/39 (84.6%) | 39/39 (100%) |
| Execution time | 346.20s | 361.91s |

### Analysis

LLM-based evidence selection improved the overall
evaluation pass rate by 15.4 percentage points.

Abstention improved from 25% to 100%, representing
an increase of 75 percentage points.

The retrieval-only configuration sometimes selected
policy sections with relevant vocabulary but insufficient
evidence to answer the specific question.

The LLM-enabled configuration correctly abstained
from all eight unsupported questions in the evaluation.

The remaining categories achieved identical pass rates,
demonstrating that the tested transactional operations
and safety mechanisms work independently of LLM-based
evidence selection.

The total evaluation duration increased by 15.71 seconds
in this pair of experimental runs. This difference does
not independently measure LLM inference latency.


### Experimental Limitations

- Results are based on a single comparison of 39 cases.
- Total evaluation duration includes database connections,
  schema creation, seeding, network requests and cleanup.
- The timing difference does not independently measure
  the latency introduced by the LLM.
- Most transactional tests do not invoke the LLM.
- Results do not guarantee correctness for unseen inputs.

### Raw Evaluation Reports

#### Final Hardened Evaluation — 39 Cases

- [Retrieval-only results](eval_results/retrieval_only_hardened.txt)
- [LLM-enabled results](eval_results/llm_hardened.txt)

#### Previous Evaluation — 35 Cases

- [Retrieval-only results](eval_results/retrieval_only.txt)
- [LLM-enabled results](eval_results/llm_enabled.txt)


## Advanced Execution Trace

OpsLedger provides an interactive execution timeline
for inspecting agent operations and backend behavior.

The trace includes:

- Intent recognition and processing time.
- Retrieved policy chunks with similarity scores.
- Tool-call input JSON.
- Tool-call output JSON.
- Individual tool execution duration.
- LLM evidence-selection latency.
- LLM token usage when supplied by the provider.
- Database locking time.
- Eligibility revalidation time.
- Individual refund attempt timings.
- Retry backoff durations.
- Transaction compensation timing.
- Total message-processing latency.

The Streamlit interface displays structured JSON records
and execution timing tables.

This feature improves agent observability, debugging
and transparency.

## Deployment

OpsLedger is deployed publicly on Render.

The deployment consists of:

- A Streamlit Python web service.
- A Render-hosted PostgreSQL database.
- Securely configured environment variables.
- A GitHub repository containing source code and pinned dependencies.
- An optional Docker deployment configuration.

Deployment credentials are stored as environment
variables rather than committed to source control.

The public application does not require evaluators
to configure a database or supply a personal API key.

**Live URL:** https://opsledger-ylxo.onrender.com

---

## Safety and Reliability

- LLM output cannot directly execute refunds.
- Refund operations require an explicit confirmation click.
- Eligibility is revalidated immediately before execution.
- The approved refund amount is verified against backend calculations.
- Unique database constraints prevent duplicate refund records.
- PostgreSQL transaction locking protects against concurrent
  refund operations.
- Savepoints protect against partial database updates.
- Refund retries use exponential backoff and a hard limit.
- Raw customer notes are excluded from LLM inputs.
- Suspicious instructions result in refusal and escalation.
- Unsupported policy questions trigger abstention.
- Monetary calculations use integer paise.
- Database credentials and API keys are excluded from source control.

---

## Limitations

- Payment and shipment service failures are simulated.
- The application uses synthetic demonstration data.
- No real financial transactions are performed.
- Intent routing and injection detection are rule-based
  and may not recognize every possible phrasing.
- General policy interpretation depends on Groq availability.
- Browser sessions use isolated PostgreSQL schemas.
- New browser sessions start with freshly seeded records.
- Abandoned demonstration schemas require periodic cleanup.
- Render's free PostgreSQL database expires after 30 days.
- The free web service may take additional time to start
  after periods of inactivity.
- Manual escalation is indicated to the user; no external
  support ticketing system is connected.
- Transaction-level table locking prioritizes correctness
  over high-concurrency throughput.
- The current evaluation suite covers 39 defined scenarios
  and cannot guarantee correctness for every possible input.

---

## Post-Mortem

### Failure 1: Unknown Membership Fee
Observation: During testing, the user asked, "How much is your annual membership fee?" The agent could not answer this question properly because it did not have enough information.

Root Cause: The agent was treating questions with words like "how much" as refund-related questions, even when they were not about refunds.

Fix: I updated the logic in agent.py so that the agent only treats "how much" as a refund question if the user mentions a refund or an order.

Result:

Before: 2/3 (66.7%)
After: 3/3 (100%)
Learning: I learned that checking only keywords is not enough. The agent should understand what the user is asking and should not guess when it does not have enough information.

### Failure 2: Refund Cancellation Not Recognized
Observation: During testing, a user asked for a refund but later said, "Actually I don't want a refund anymore." The agent was not able to understand that the user wanted to cancel the refund request.

Root Cause: The agent could not recognize different ways of saying that the user no longer wanted a refund.

Fix: I improved the cancellation logic in agent.py using regular expressions so that the agent could understand different cancellation messages.

I also added this code to clear the previous refund request:



```python
self.pending_approval = None
self.waiting_intent = None
self.last_intent = None
```

This makes sure that the old refund request is cleared and the agent does not continue with the refund process.

Result:

Before: 2/3 (66.7%)
After: 3/3 (100%)
During testing, no refund was issued after the user cancelled the request.
Learning: I learned that the agent should be able to understand when a user changes their mind. It should also clear the previous request so that it does not perform any unwanted actions.

### Final Improvements: Handling Different User Questions

**Observation:** During the final code review, I found four additional edge cases that were not covered by the original 35 test cases.

**Problems Found:**

- The agent sometimes treated refund cancellation messages as new refund requests.
- The agent returned the same general restocking policy answer even when the question was about an unsupported product-specific policy.
- The agent could only detect the first order ID when a user mentioned multiple orders.
- The agent could not understand some common ways users asked about return eligibility.

**Root Cause:** The intent recognition and policy matching logic relied on fixed keywords and regular expressions that did not cover enough natural-language variations. The agent also lacked conversational state for remembering multiple order choices.

**Fix:** I made the following changes in `agent.py`:

- Updated the cancellation logic to preserve the refund context before invalidating the previous approval.
- Expanded cancellation detection to recognize different phrases and punctuation, such as "Actually, cancel it", "No, cancel it", "Cancel the refund" and "Forget it".
- Restricted hardcoded restocking policy responses to supported general questions and improved the LLM evidence-selection instructions to encourage abstention when relevant information is insufficient.
- Added logic to detect multiple order IDs and ask the user which order they want to handle first.
- Added conversational state to remember the available order choices and understand responses such as "the first one" and "the second one".
- Improved eligibility detection to understand natural-language questions such as "Can I return ORD-1002?" without automatically creating a refund proposal.
- Added four regression tests to the existing evaluation suite and expanded their coverage to include different cancellation phrases and order selection methods.

**Result:**

- Previous evaluation: 35/35 (100%).
- Final hardened evaluation: 39/39 (100%).
- Retrieval-only evaluation: 33/39 (84.6%).
- LLM-enabled execution time: 361.91 seconds.
- Retrieval-only execution time: 346.20 seconds.
- All four additional regression tests passed with the LLM enabled.
- No regression was detected in the original 35 test cases.

**Learning:** I learned that achieving a 100% pass rate in testing does not mean an agent will work perfectly for every unseen question. There can still be situations that were not included in the original tests. Code review, testing different ways users express their intentions, and regression testing are important for improving reliability. I also learned that maintaining conversational context and separating user intentions from actual database operations helps prevent unwanted actions. Building a reliable AI agent requires continuous testing and improvement, rather than only focusing on achieving a high evaluation score.


## Author

**Abhijit Gupta**

B.Tech CSE (AI & ML)

KIIT University, Bhubaneswar

- GitHub: https://github.com/Abhijit0Gupta

---

## License

This project is licensed under the MIT License.

See the [LICENSE](LICENSE) file for details.
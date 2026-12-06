# Problem 4: AI Voice Agent Safety & Invariant Verification

**Candidate Name:** Diviyadharshini R S  
**Institution & Roll Identifier:** Madras Institute of Technology | 2023503527  
**GitHub Repository Link:** https://github.com/DiviyadharshiniRS/Yubi_Voice-agent-safety
**Target Commit Hash:** 5c1243eac5ba3c37a27bf6009df4ded9637fd1d7

## 1. Problem Definition

Autonomous voice agents may produce unsafe or policy-violating responses during customer interactions. The objective is to develop a verification framework that audits voice-agent conversations, identifies potential policy violations, preserves supporting evidence, and maintains reliable audit records.

## 2. Solution Approach

The system accepts structured voice-agent conversation records and processes them through these stages:

1. Validate incoming call records and transcript structure.
2. Normalize transcript text while preserving original content.
3. Detect configured policy-related phrases using a deterministic rule engine.
4. Mark potential findings for contextual review.
5. Verify findings against system invariants.
6. Store audit records in SQLite and generate reports.

For example, when an agent requests a customer's password, the system identifies a potential sensitive-information violation and sends the finding for review.

The included policies and sample conversations are illustrative configurations, not official Yubi policy data.

## 3. User Interface Design

A Streamlit dashboard provides safety monitoring, JSON conversation upload, audit execution, potential findings with supporting evidence, and audit history. A command-line interface is also available for batch evaluation.

## 4. System Architecture & Technical Approach

The application is implemented in Python using modular components.

Its architecture consists of ingestion, preprocessing, deterministic policy detection, safety assessment, invariant validation, SQLite audit storage, and reporting.

Policies are maintained in a configurable JSON file. Original transcript evidence is preserved alongside normalized detection text. The initial implementation operates on structured transcripts rather than raw audio.

## 5. Invariants, Concurrency & Edge Conditions

The system validates required call fields, timezone-aware timestamps, supported speaker roles, transcript size limits, policy references, message indices, and original evidence integrity.

SQLite uniqueness constraints and duplicate-safe-call handling support repeat processing of identical inputs. Automated tests cover invalid records, edge cases, evidence preservation, duplicate handling, concurrent access, and reporting.

Detected phrases are not automatically treated as confirmed violations; they are marked for contextual review.

## 6. Empirical Benchmarks & Performance Metrics

Environment: Python 3.12.4, Windows 11, AMD64 architecture.

In a sequential SQLite-backed synthetic benchmark, 1,000 calls were processed in 17.620 seconds, achieving approximately 56.75 calls/second, 17.595 ms average latency, and 19.664 ms P95 latency.

A separate in-memory synthetic benchmark processed 1,000 calls at approximately 1,056.53 calls/second, with 0.937 ms average latency.

These are local synthetic measurements, not production-capacity claims or proof of performance at 100,000 daily calls.

## 7. Trade-Off Analysis & Scalability Limits

Deterministic phrase matching is lightweight, explainable, and configurable. However, it cannot reliably identify all paraphrases, negation, or complex conversational context. The current analyzer therefore routes matches for contextual review instead of claiming automatic confirmation.

SQLite simplifies deployment but may become a write bottleneck under sustained high concurrency. Scaling towards 100,000 daily calls would require further workload testing, optimized persistence, controlled parallel processing, and potentially distributed processing infrastructure.

## 8. AI Assistance Audit Log

AI assistance was used for architecture discussions, code drafting, debugging, and test design.

One initial AI-generated database suggestion introduced a unique index without accounting for duplicate safe-call records already present. The test suite exposed the resulting database initialization error. A migration was subsequently added to remove duplicate safe-call records before index creation, after which the complete test suite passed.

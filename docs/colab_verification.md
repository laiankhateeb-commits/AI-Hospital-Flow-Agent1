# Colab verification and submission checklist — Milestone 2

**Team:** Rawnaq Maghamsi and Laian Khateeb
**Date:** 13 December 2026

## Observed actual Colab run

Rawnaq provided screenshots of her Google Colab session after running the GitHub notebook. The screenshots show a successful clone and dependency installation, all test modules executing, a Mermaid graph, the streamed graph evidence, and final path summaries. Python version: 3.13.18; pytest: 8.3.5. The user-provided screenshot of the test summary reports:

```text
collected 67 items
67 passed in 1.88s
```

Final summary visible in the screenshots:

| Scenario | Result | Attempts |
|---|---|---:|
| success | completed | 8 |
| missing_information | completed | 8 |
| temporary_failure | completed | 9 |
| budget_exhaustion | stopped_budget | 2 |
| thread_isolation | isolated: True | — |

No API key was configured, so the optional live mode was skipped. No screenshots containing account or unrelated browser details are published in GitHub.

## Dependency warnings and final setup revision

The prior run installed exact project pins into the shared Colab runtime. Pip reported existing package conflicts: LangChain's installed version expected a newer LangGraph, Google ADK expected an older websockets package, and Google GenAI expected an older tenacity package. These did not prevent the 67 tests or the mock graph demonstration from succeeding.

The final notebook now clones a fresh checkout on each Run all, creates an isolated virtual environment, installs the unchanged pinned requirements there (not into Colab system site-packages), invokes pip check, and runs all project commands with that interpreter. A bootstrap fallback uses pinned virtualenv if the runtime's standard venv cannot initialize. The code under src/tests and requirements pins are unchanged. The isolated runner passed all 67 tests and all four mock paths locally on Python 3.12 and 3.13, with pip check reporting no broken requirements; rerun this final notebook in Colab to confirm clean isolated installation and end-to-end execution.

## Checklist against the instructor's seven deliverables

| Required item | Repository evidence |
|---|---|
| Updated Git repo | README.md, requirements.txt and one Colab notebook |
| LangGraph | src/hospital_graph.py, src/graph_model.py and Mermaid diagram in docs/milestone2.md |
| Four automatic paths | tests/test_hospital_graph.py and src/graph_demo.py |
| Traces and checkpoints | docs/graph_traces/*.json; two thread IDs and real interrupt/resume |
| Lesson 4 comparison | docs/milestone2.md, section 5 |
| Progress report | docs/progress_report.md |
| AI-use appendix and contribution | docs/ai_usage.md and docs/progress_report.md |

The selected LangGraph version 1.0.10 was installed and ran in Colab; the instructor's course-specific version is not stated in the supplied slides and remains to be confirmed. A live API key is optional for automated tests, and actual live execution still has not been verified. Submit the repository URL and final commit identifier in the course portal by 16 December 2026. The final isolated Colab run should be repeated before submission.

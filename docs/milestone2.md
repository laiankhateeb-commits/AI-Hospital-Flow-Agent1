# Milestone 2 — AI Hospital Flow Agent: LangGraph orchestration

**Team:** Rawnaq Maghamsi and Laian Khateeb
**Due:** 16 December 2026
**Basis:** Course lesson 4 (state machine, bounded execution) and lesson 5 (StateGraph, conditional edges, reducers, model–tool loop, interrupts and checkpoints).

## 1. Design

The agent continues to use the five validated clinic tools of Milestone 1 and synthetic data only. The model is a planner: it requests allowed observations and proposes a transfer or no action. The application independently checks the proposal, medical eligibility, appointment state and capacity. A human approval bound to the exact conversation and proposal is required before a write. The optional live JSON model sees observations and requests, not an approval callback or executable tools. The default mock is deterministic, offline and does not understand arbitrary natural-language constraints.

The state in `src/hospital_graph.py` is a TypedDict. The accumulating `messages`, `observations` and `trace` lists use `Annotated[..., operator.add]`; each node returns only new items. Scalar fields (step, event, status, request, clinic ID, proposal, receipt) overwrite the previous value. State is serializable, enabling the checkpoint mechanism. `traced` wraps nodes and adds one trace entry per completed node.

## 2. Graph

Conditional edges are based on the event returned by the node. The model–read tool cycle obtains observations, then the model selects the next step. The eligibility check and approval gate are controlled by application logic, not the model.

```mermaid
flowchart TD
  S([START]) --> C[classify]
  C -->|missing| Q[ask_user: interrupt]
  Q -->|clarification| C
  C -->|valid| M[model]
  M -->|read request| R[read_tool]
  R -->|observation| M
  M -->|transfer proposal| E[eligibility]
  E -->|eligible| P[prepare_approval]
  P -->|budget sufficient| A[await_approval: interrupt]
  A -->|matching approval| K[recheck]
  K -->|eligible and unchanged| W[execute_approved: transfer then notify]
  W --> Z[respond]
  C -->|invalid| Z
  Q -->|invalid| Z
  M -->|no action / invalid / repeated read| Z
  R -->|failure / budget| Z
  E -->|rejected / failure / budget| Z
  P -->|insufficient budget| Z
  A -->|declined / invalid approval| Z
  K -->|stale / failure / budget| Z
  Z --> F([END])
```

To display the actual compiled graph's Mermaid source:
```bash
python -c "from src.hospital_graph import HospitalGraph; print(HospitalGraph().graph.get_graph().draw_mermaid())"
```

## 3. Execution policy

- Count every external tool attempt before calling it (including failed attempts and retries). Default maximum: 10. The separate framework limit is not the business budget: `recursion_limit=80` acts only as an emergency guard against unexpected graph loops.
- Reject repeated successful read requests instead of cycling forever. A known pre-mutation temporary failure may be retried once if budget remains. Permanent failures terminate without retry.
- All five tools enforce the existing executable contracts. The model cannot ask for write tools. After the human interrupt, the trusted approval handler validates both identifiers; the approval scope is opened only inside the dedicated execution node and is closed on exit. Writes do not occur before approval.
- There is a second eligibility check after approval. At least three remaining steps are required before asking for approval. If a transfer succeeds but notification cannot complete, the graph reports notification pending instead of claiming total success.
- `interrupt` is called inside clarification and approval nodes. Those nodes have no external side effects before the interrupt because LangGraph restarts the node on resume. No interruption occurs within the write node.
- The clinic tools are bounded synchronous in-memory operations. The LangGraph version does not reuse the original Unix main-thread SIGALRM deadline wrapper (graph nodes may execute in worker threads); live HTTP requests retain a 30-second timeout. A production implementation would need durable transactions, idempotency keys, external deadlines and real authentication before touching real records.

## 4. Required test paths and evidence

All four paths use the deterministic mock, no key and no network model call. Generate evidence with `python -m src.graph_demo`.

| Path | Final status | Tool attempts | Evidence |
|---|---|---:|---|
| Existing data, approved | completed | 8 | `graph_traces/success.json` |
| Missing clinic ID, clarify then approve | completed | 8 | `graph_traces/missing_information.json` |
| Temporary transfer failure, one retry | completed | 9 | `graph_traces/temporary_failure.json` |
| Budget 2, stop before third attempt | stopped_budget | 2 | `graph_traces/budget_exhaustion.json` |

Each JSON contains the actual stream updates, final TypedDict state, ordered node trace, individual tool-attempt outcomes, checkpoint IDs and pending nodes, and final synthetic assignments. Automated paths explicitly simulate approval through `Command(resume=...)`. The live CLI prompts the operator by default.

Checkpointer demonstration: the same compiled graph uses `InMemorySaver` and separate `thread_id` configs. `thread-a` stops for clarification, `thread-b` independently stops for approval, and A is resumed without changing B's checkpoint. See `graph_traces/thread_isolation.json`. Each thread has isolated state; the synthetic clinic itself is shared. State survives pause/resume within the running process, not a process restart.

## 5. Comparison with lesson 4 / Milestone 1

The previous implementation (`src/agent.py`) used ordinary Python control flow, manual retries and a StateManager. The same clinic tools, proposal logic, contract validation and trusted approval boundary are retained. In the graph, event-to-node conditional edges replace embedded transitions, reducers append results automatically, and checkpointer plus interrupt/Command makes clarification and approval explicit and resumable. This simplifies tracing, visualization and resuming a paused conversation. It adds complexity to state design, transition maps, serialization and dependency management. The old SIGALRM tool timeout is still tested in Milestone 1, not enforced on graph worker nodes; the change is noted above.

## 6. Verification and boundaries

Local verification on 13 December 2026 (Python 3.12): all 52 Milestone 1 tests and 15 new graph tests passed (67 total). The four generated mock paths and thread isolation ran successfully. The chosen LangGraph release is pinned to 1.0.10, a locally installed version; the supplied lesson slides did not identify a required package version. Confirm the course-site/notebook version before submission. On 13 December 2026 the team also executed the notebook in Google Colab (Python 3.13.18): 67/67 tests passed in 1.88 seconds and all four mock paths and thread isolation produced the expected outcomes. The screenshots show unrelated preinstalled-package dependency conflicts during installation, not failures in the project. The notebook was then updated to isolate dependencies in a fresh virtual environment and use checked subprocesses. The isolated runner passed all 67 tests and all four mock paths locally on Python 3.12 and 3.13, with pip check reporting no broken requirements; the final revised notebook still needs a Colab rerun. See `docs/colab_verification.md`. Live API execution has not been verified. The system is not for clinical use.

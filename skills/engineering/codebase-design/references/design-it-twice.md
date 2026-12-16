# Design It Twice: Interface Tournament

Use this procedure when a module boundary is non-trivial, shared by multiple callers, or expensive to change later.

## Procedure

1. **Frame the problem**: write a 5-line brief stating the callers, core invariants, I/O boundaries, and expected change axes.
2. **Run 3 parallel independent design passes**, each tasked with producing one distinct interface design (types, public signatures, error model, and 2 representative call-site examples):
   - **Candidate A — Minimal Deep Facade**: smallest possible surface area; caller supplies intent, module owns orchestration and state.
   - **Candidate B — Composable Primitives**: small pure building blocks with explicit data flow and caller-controlled composition.
   - **Candidate C — Boundary-First / Adapter Seam**: explicit domain types parsed at entry with injected I/O seam(s) for testability.
3. **Score all 3 candidates** in a single comparison matrix (1–5 scale, 5 = best):
   - **Depth**: ratio of hidden complexity to surface area.
   - **Locality**: how tightly co-changing logic stays together.
   - **Seam Placement**: clean separation of pure domain logic from I/O adapters.
   - **Coupling Rank**: Data coupling at boundaries; zero control flags or shared mutable state.
   - **Connascence**: weakest cross-boundary connascence (prefer static name/type over position/order/algorithm).
4. **Select or synthesize**: pick the winning shape (or combine the strongest seam and signature traits) and state why the losing shapes were rejected.

## Completion Criterion

Output the scoring matrix, the chosen interface signatures, and the specific trade-offs accepted before writing implementation code.

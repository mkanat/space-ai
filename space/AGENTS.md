# Space implementation principle

The Space Paper defines the axioms. Use Lean to prove their geometric consequences.
Keep each Lean proof beside the Python module it supports, with the same base name.
Write papers in Markdown only.
In Python, start with the simplest implementation. Optimize only when a current
workload demonstrates a need. Python may use arithmetic or other methods that
differ from the proof, provided they preserve the mathematical results and give
the Observer only the operations allowed by the axioms.

Generate decisions that preserve a common geometric realization of the Universe
by construction. The Universe maintains the comparison graph as relationships
are added. Keep general feasibility checking in test utilities.

Add behavior to production code only when a current production use requires it.
Keep checks needed only for testing in tests or test utilities.
Test implemented behavior. Skip tests that only confirm a feature is unimplemented.
Run tests through Bazel. Use `bazelisk test //space/...` for the full Space suite.

Do not add defensive code that production does not need.

Name Python methods and functions with verb phrases that describe what they do.
Never use words with the stem `resolv-` in code, documentation, or replies.

In Python, including tests and stubs, import modules for standalone functions
and use `module.function`. Import classes, types and constants directly from
their defining modules. No re-exports in `__init__.py`. Use full enum member
names like `Similarity.FIRST`.

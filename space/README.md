# Space

The goal is to build an AI from the axioms of the [Space Paper](../../axioms/space/space_from_reason_alone.md) and its [mathematical formalization](../../axioms/space/formalized.md).

Run the demo and tests from the repository root. Bazel also checks the Lean proofs.

```sh
uv run --locked python -m space.demo
bazelisk test //space/...
```

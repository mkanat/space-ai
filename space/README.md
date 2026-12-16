# Space

The goal is to build an AI from the axioms of the [Space Paper](../../axioms/space/space_from_reason_alone.md) and its [mathematical formalization](../../axioms/space/formalized.md).

Run the demo and tests from the repository root with `z3` on your PATH.

```sh
.venv/bin/python -m space.demo
bazelisk test //space/...
```

To check the proofs, first build the neighboring ReasonSpace package, then run

```sh
file="$PWD/space/Proof.lean"
(cd ../axioms/space/lean/ReasonSpace && lake env lean "$file")
```

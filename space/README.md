# Space

The goal is to build an AI from the axioms of the [Space Paper](../../axioms/space/space_from_reason_alone.md) and its [mathematical formalization](../../axioms/space/formalized.md).

Ask about words and Collections using the decisions in [words.csv](words.csv), or supply three distinct words from the file. The first word is the subject.

```sh
uv run --locked python -m space.demo --words
uv run --locked python -m space.demo --words cat dog man
```

Check that all decisions admit a single Euclidean drawing, in any number of dimensions. The optional file uses the same columns as `words.csv`.

```sh
bazelisk run //space:validate_words
bazelisk run //space:validate_words -- "$PWD/custom.csv"
```

Run the random demo and tests from the repository root. Bazel also checks the Lean proofs.

```sh
uv run --locked python -m space.demo
bazelisk test //space/...
```

The random demo includes an independent three-Entity triangle with a midpoint
question that exercises exact geometric inference. To profile generation and
question answering without printing the demo, run

```sh
mkdir -p tmp
uv run --locked python -m profiling.sampling run --blocking -r 997 \
  --flamegraph -o tmp/space.html -m space.demo --benchmark 160000
```

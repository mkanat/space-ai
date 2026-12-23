# Space

The goal is to build an AI from the axioms of the [Space Paper](../../axioms/space/space_from_reason_alone.md) and its [mathematical formalization](../../axioms/space/formalized.md).

Ask about words and Collections using the decisions in [words.csv](words.csv), or supply three distinct words from the file. The first word is the subject.

```sh
uv run --locked python -m space.demo --words
uv run --locked python -m space.demo --words cat dog man
```

Use `spring` for the season and `spring[2]` for the verb. The first sense of each word takes no suffix.

Check that all decisions admit a single Euclidean drawing, in any number of dimensions. The optional file uses the same columns as `words.csv`.

```sh
bazelisk run //space:validate_words
bazelisk run //space:validate_words -- "$PWD/custom.csv"
```

Add `--complete` to require a forced answer for each subject in every triple
of distinct words. The check exits with an error and shows an open question
if the file is incomplete.

```sh
bazelisk run //space:validate_words -- --complete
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

`words.csv` includes 1,199 comparisons derived from [SimVerb-3500](https://doi.org/10.17863/CAM.9391)
by Daniela Gerz, Ivan Vulić, Felix Hill, Roi Reichart and Anna Korhonen
([CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)). For pairs sharing a verb,
we kept a preference only when every rating for one pair exceeded every rating for the other.

# How many judgments do we need?

*Space research note · 16 December 2026*

With the 329 words in our demo there are 17,643,612 distinct similarity
questions. We can learn every answer with at most **803,089** comparisons.
Given the CSV, every exact strategy restricted to Entity questions
needs **at least 310,397** more comparisons on some Euclidean completion. Both numbers concern
exact recovery. They say little about the cost of answering a small set of
useful questions.

## 1. What information theory gives us

Fix the labels and any evidence shared in advance. Let $K$ count the different
answer tables still possible for the questions we care about. Two drawings
that give the same table count once. A fixed-length code needs at least
$\lceil\log_2 K\rceil$ bits. A learner asking questions with at most $b$
answers needs at least $\lceil\log_b K\rceil$ questions in the worst case.
Even adaptive questions form a tree with at most $b^q$ leaves at depth
at most $q$. Each distinguishable table needs its own leaf.

For **average** storage, suppose a source produces tables $T$ with known
probabilities. [Shannon's source coding bound](https://web.stanford.edu/class/ee376a/files/scribes/lecture7.pdf)
places the optimal expected binary prefix length between $H(T)$ and
$H(T)+1$ bits, with the upper endpoint excluded. We have no such distribution
for English vocabularies. Counting the frequencies of first, equal and second
in one CSV would ignore the dependencies among questions.

### What geometry adds

Take $n$ labeled Entities in unrestricted Euclidean dimension. Require every
comparison of two alternatives from a distinct subject. Number the Entities
and give each unordered distance to its earlier endpoint. Entity $i$ owns
$n-i$ distances, which we may order independently. Concatenate the lists
into one strict order. The [Euclidean construction in §3](joint.md) realizes
every such order. Two different permutations in a list disagree on a
permitted question at its owner. Hence

$$K\ \ge\ \prod_{k=1}^{n-1} k!,\qquad
\log_2 K\ \ge\ \sum_{k=1}^{n-1}\log_2(k!)=\Theta(n^2\log n).$$

For the last step, the largest half of the factorials each contribute
$\Theta(n\log n)$ bits. Conversely, store each subject's rank for every
alternative, giving ties the same rank. This uses at most
$n(n-1)\lceil\log_2(n-1)\rceil$ bits. Thus **worst-case storage is
$\Theta(n^2\log n)$**. This concerns Entity answers alone. Two drawings
with identical Entity answers can disagree about Collections.

## 2. How much work remains for our words?

The [demo data](../../words.csv) at commit `73d3352` mentions 3,391 of
53,956 unordered distances. Fix any compatible ranking of those distances,
including ties. Put all 50,565 untouched distances above them, strictly
ordered by the independent lists from §1. Every choice preserves every CSV
row. Each list of length $k_i$ contributes $k_i!$ distinguishable choices.

For this family an Entity comparison either has a fixed answer or has two
possible strict answers. Ties can occur only among the fixed distances.
Consequently the binary decision-tree bound applies even though our interface
allows ties. If the learner can also ask about Collections, the same family
still gives a ternary lower bound.

| Exact recovery after reading the CSV | Worst-case lower bound |
|:--|--:|
| Additional fixed-length storage for a complete table | 310,397 bits |
| Additional questions using Entities alone | 310,397 |
| Additional questions allowing Collections | 195,839 |

These are lower bounds on distinguishing possible completions. The current
partial Universe is already a valid record of what we know. No extra judgments
are needed to reproduce that record.

### Reproduce the lower bounds

Run this Python snippet from the repository root. The order of labels affects
the bound. We use lexicographic order without optimizing it.

```python
import csv
import math

with open("space/words.csv", encoding="utf-8") as f:
    pairs = {tuple(sorted((r["subject"], r[key])))
             for r in csv.DictReader(f) for key in ("first", "second")}
names = sorted({v for pair in pairs for v in pair})
sizes = [sum((a, b) not in pairs for b in names[i+1:])
         for i, a in enumerate(names)]
count = math.prod(math.factorial(k) for k in sizes)
ternary = math.ceil(math.log(count, 3))
assert 3**(ternary - 1) < count <= 3**ternary
print((count - 1).bit_length(), ternary)
```

### Where to stop

For complete recovery, sort the 328 alternatives for each subject. Balanced
merge sort uses at most $328\cdot9-512+1=2,441$ comparisons per subject.
The merge tree has 184 leaves at depth 8 and 144 at depth 9. Each of the
327 merges saves at least one comparison against its total input size.
Merge equal ranks as a group and reuse any forced answer. Across 329 subjects
that is at most 803,089 external judgments even starting from scratch.
This gives the matching $\Theta(n^2\log n)$ query bound.

For our next experiment, fix the questions we actually need. Compare asking
each still-open target directly against sorting the relevant alternatives per
subject. Measure external judgments and elapsed time at identical answer
coverage. Only pursue tighter bounds if they could change which strategy we use.

# Vocabulary compression in Space

*Space research paper · 16 December 2026*

## Abstract

How many senses must an Observer take as primitive, and how many similarity
decisions must it make to recover a vocabulary's answers? We can measure each cost separately. On 117,659 WordNet senses, a dependency model gives a computed
minimum of 6,323 primitive senses. A tuned heuristic with parallel parsing finds 6,329 in 2.36 seconds on the test machine. Yet one
simple geometry on the minimum set agrees with a taxonomy-based reference on
only 36.2% of the comparisons tested. Recovering the definitions leaves a
substantial geometric problem.

We give exact criteria for seed selection and decision selection. For a fixed
table of Entity comparisons, contracting ties and keeping cover relations
yields a minimum equivalent subset. For a particular family of definitions
with two modifiers and $n$ kinds, the minimum number of base decisions is
$\binom n2+n+1$. At $n=14$, 106 judgments determine all 9,828 comparisons of
28 Collections. We give a lower bound, a construction, and a Python replay
through the Space implementation. Lean checks the core lemmas listed in §10.

## 1. What must survive compression?

Consider *duckling*, *gosling* and *foal*. Suppose we construct them as
Collections of *young* with *duck*, *goose* and *horse*. Equal Contribution
places each at the midpoint of its two members in a Euclidean representation.
Write $M(i,a)=(i+a)/2$. Then

$$
d(M(i,a),M(j,a))=\tfrac12 d(i,j).
$$

One judgment about the three kinds answers the question about their young.
It answers the corresponding question for **every** shared modifier. The recipes alone leave the ordering among duck, goose and horse open.

A **sense** is one reading of a word. Two readings can have different
recipes and participate in different comparisons. A **seed** is a sense made
available without using a recipe. A **decision** supplies one three-way
answer to a permissible comparison. An answer is **forced** when at least
one consistent completion exists and every completion gives that answer.
We count a subject with an unordered pair of alternatives once. Thus $m$
distinct participants give $m\binom{m-1}{2}$ questions.

We study finite universes, allow arbitrary finite dimension and give the
Observer only the operations in *Space From Reason Alone*. Distances, graph
algorithms and optimization belong to the mathematical analysis. Which
linguistic expressions deserve a midpoint representation is an empirical
choice. The Space axioms alone do not assign recipes to English words.

## 2. How many senses must be primitive?

Let $V$ be a finite set of senses. Each $v$ has a family $R_v$ of sets of
prerequisites. A single recipe requires all its members. Any one complete
recipe suffices. Begin with seeds $B$ and repeatedly add available senses
until nothing changes. A missing definition gives $R_v=\varnothing$. This
differs from a recipe with zero prerequisites, which is immediately usable.

**Theorem 1 (seed criterion).** Call a nonempty set $U$ blocked if every
recipe for every $v\in U$ requires some member of $U$. The seeds generate
$V$ exactly when they intersect every blocked set.

*Proof.* If a blocked set contains no seed, its first constructed member
would need an earlier member. Conversely, if construction stops short, the
remaining senses are blocked. Otherwise a recipe could still fire. $\square$

With one recipe per defined sense, take every undefined sense as a seed.
Draw an edge from each prerequisite to its user and remove edges entering
seeds. A topological ordering exists exactly when no directed cycle remains.
Minimizing the remaining seeds is the directed feedback vertex set problem.
A self-loop requires its own vertex. With alternatives, taking the union of
the edges can overestimate the minimum. For example, let $x$ require either
$y$ or $z$, let $y$ require $x$, and supply $z$. The cycle involving $x$
and $y$ requires no additional seed.

### Exact search and measured sensitivity

Give each sense a binary variable $b_v$ and minimize $\sum_v b_v$. Start
with some necessary inequalities $\sum_{v\in U} b_v\ge1$. Solve, replay,
and add a missed blocked set whenever replay fails. In the single-recipe
case a residual cycle suffices. Each cut excludes the current proposal. A
successful optimum matches the lower bound because the sampled constraints
are necessary for every solution. This finite procedure can require many cuts.

We used definition spans in the Princeton WordNet 3.0 Gloss Corpus, excluding
usage examples and retaining multiword annotations. Each row changes what
constitutes a usable recipe. The columns count mandatory seeds, further seeds
and the resulting minimum.

| Interpretation | Mandatory | Further | Total |
|:--|--:|--:|--:|
| Require every recorded reading | 3,306 | 3,017 | 6,323 |
| Permit any tagged semicolon clause | 3,306 | 1,653 | 4,959 |
| Require a unique reading per taggable item | 90,895 | 241 | 91,136 |

For the first row, untagged items add no prerequisite. The graph has 450,268
edges and 1,924 cyclic components. The largest contains 9,815 senses. Graph
reductions selected 2,859 further seeds and left 996 vertices. HiGHS found
158 more with 1,787 cycle inequalities. Each of the three final sets was
replayed on its original recipes. These are solver-backed results under
specific extraction rules. The clause variant can discard essential content.
The strict variant measures the cost of missing annotations as well as cycles.

## 3. A minimum subset of Entity decisions

Fix a consistent table of comparisons among distinct Entities. We may retain
any subset of its rows. We must recover every original answer. Each vertex
is an unordered pair of Entities, representing one distance. A strict row
gives an arrow from the shorter distance to the longer one. A tie gives both
arrows. Every supplied row compares pairs sharing an endpoint.

**Theorem 2 (minimum table).** Let $p$ count distance vertices, $c$ count
classes connected by ties, and $h$ count covers in the partial order after
contracting these classes. A minimum equivalent subset contains

$$
                         p-c+h
$$

rows. Isolated vertices can be counted or omitted consistently.

*Proof.* In a consistent table, a directed cycle consists entirely of ties.
Thus a class of $s$ vertices requires at least $s-1$ retained ties to connect
it. Strict paths cannot substitute for a tie. After contraction, a cover
$X<Y$ has no intermediate class, so any path witnessing it needs a direct
edge from $X$ to $Y$. This proves the lower bound. Conversely, keep a spanning
tree of each class and one original row for each cover. Every removed edge
can now be replayed by a path. This preserves the entire reachability
relation. $\square$

The geometric justification for the lower bound matters. If two distances
have no path either way, a linear extension can put either first, or the
two can be identified before extension. The finite point-order theorem
(T4, §30 of the mathematical companion) realizes each such ordering.
Thus geometry forces no missing direction between Entity pairs under these
assumptions. Collection premises or a fixed dimension change the problem.

### A practical reduction

[comparisons.py](comparisons.py) joins ties first and keeps a row exactly
when it joins two classes. It then processes the strict quotient from larger
distances to smaller ones. At vertex $x$, union the reachable sets already
computed for each outgoing neighbor. A direct neighbor in this union also
has a path of length at least two. Drop that edge, keep one witness for each
other neighbor, and store the union plus all neighbors. This implementation
can store quadratically many reachable pairs. The output uses the original
four CSV columns and preserves the original orientation of each retained row.

### Why the count depends on the ordering

Four kinds have six distances. Rank the disjoint pairs $ab,cd$ below
$ac,bd$, and these below $ad,bc$. Every pair in one level shares an
endpoint with every pair in the next. There are four covers at each boundary,
hence eight necessary rows. Within a level the distances share no endpoint
and we supplied no tie. All twelve permissible questions are answered.
The connected-graph lower bound of five rows is strict in this example.

## 4. Exact costs for a family of Collections

Let $n\ge3$ kinds be leaves of a rooted tree. For a shared subject, a deeper
common ancestor means greater similarity. Equal depths tie. Write
$H=\binom n2$. Allow only decisions on the distinct base Entities consisting
of the kinds and the stated modifiers. The targets are **all** questions on
distinct constructed participants. No auxiliary Entities are allowed.

**Theorem 3 (one modifier).** Exactly $H-1$ decisions suffice and are necessary.

*Proof.* The common modifier cancels. All kind-pair vertices must lie in
one undirected component because every two distances sharing a kind are
compared, and such adjacencies connect the pairs. For sufficiency, contract
unary branches. At each branching node, pairs with that lowest common
ancestor are the edges joining different child subtrees. These edges are
connected by shared endpoints, so ties span one class per branching node.
A comparison between classes can only involve ancestor and descendant.
Each branching node below the root can be compared with its parent by
keeping one leaf and moving the other outside the node. Thus the covers
form a tree. Theorem 2 gives $H-c+(c-1)=H-1$. $\square$

**Theorem 4 (two modifiers).** Form every $M(i,A)$ and $M(i,B)$. Prefer a
matching modifier first, then the closer kind, with the identical kind
closest. The exact cost is $H+n+1$.

*Construction.* Use $H-1$ kind decisions. For every $i$ supply the tie
$d(i,A)=d(i,B)$. The kinds lie on the perpendicular bisector of $AB$.
With $D=d(A,B)$ this gives

$$
4d(M(i,A),M(j,B))^2=d(i,j)^2+D^2.
$$

Choose a longest kind pair $i,j$. Two more permissible judgments give
$d(i,j)<d(i,A)<D$, so changing the modifier outweighs any kind distance.
A realization exists. Put the kinds in a hyperplane, then put the modifiers
on opposite sides of a fixed center in that plane at equal, sufficiently
large heights. The kind tree itself can be drawn with one orthogonal axis
per edge. Give leaves height zero and internal nodes positive heights
strictly decreasing with depth. Use the square root of each height drop as
edge length. Squared leaf distances are twice their common ancestor's height.

*Lower bound.* The next section proves necessity even if the decisions
chosen have a completely different form. The measured counts include
questions confined to either of the two single-modifier groups.

| Modifiers | Kinds | Collections | Decisions | Questions |
|:--|--:|--:|--:|--:|
| large and small | 3 | 6 | 7 | 60 |
| female and young | 5 | 10 | 16 | 360 |
| male and female | 14 | 28 | 106 | 9,828 |

## 5. Why fewer base decisions cannot work

Here we prove the lower bound in Theorem 4. Write $r_{ij}=d(i,j)^2$ for
each unordered pair of distinct base Entities. Each row connects two of
these variables. For this proof, ignore the directions of the edges. Adding
the same amount to the variables of one connected component preserves every
row.

**Component lemma.** Suppose a target comparison is the sign of
$\sum_e c_e r_e$ with $\sum_e c_e=0$. If the sign is forced, the coefficients
must sum to zero separately on each component.

*Proof.* Shift one component by any real $t$. To ensure geometric feasibility,
add a sufficiently large common offset $b$ to every off-diagonal entry.
For clarity, let $R$ be the symmetric hollow matrix after the first shift,
$J$ the all-ones matrix and $P=I-J/m$ the centering projection on $m$ points.
The centered Gram matrix of $R+b(J-I)$ is

$$
-\tfrac12 P R P + \tfrac b2 P.
$$

For $b$ larger than the operator norm of $R$ this is positive on the
zero-sum subspace and zero on constant vectors. Factor it as a Gram matrix.
Evaluating its quadratic form on $e_i-e_j$ gives exactly $R_{ij}+b>0$.
The drawing therefore realizes the shifted entries. Balance cancels $b$.
A nonzero coefficient sum on the chosen component would let $t$ change the
sign. $\square$

**Counting components.** The $H$ kind distances lie in one component by
the shared-modifier questions. Comparing $M(i,A)$ to $M(j,A)$ and $M(i,B)$
compares $r_{ij}$ to $r_{AB}$. Thus $AB$ lies in that component. Because
a legal edge shares an endpoint, a path from $AB$ to a kind pair must use a
cross pair, meaning a pair of one kind and one modifier.

Fix any component and write $C(i,A)$ for its membership indicator on cross
pairs. For distinct $i,j,k$, compare $M(i,A)$ to $M(j,B)$ and $M(k,B)$.
Before imposing any base decisions, the first squared distance satisfies

$$
4d(M(i,A),M(j,B))^2
=r_{ij}+r_{AB}+r_{iB}+r_{jA}-r_{iA}-r_{jB}.
$$

Subtract the expression for $k$. The resulting comparison is balanced.
The two kind terms cancel within their component, so the lemma gives
$C(j,A)-C(j,B)=C(k,A)-C(k,B)$. Every two rows admit a third kind $i$.
Consequently the difference is constant over all kinds. A nonzero
difference requires a whole column of $n$ cross pairs. A zero difference
puts both entries of each included row together.

Every component contains cross pairs, and each has at least two. There
are $2n$ such pairs, hence at most $n$ components. Connecting $H+1+2n$
vertices into at most $n$ components requires at least $H+1+n$ edges.
The construction in §4 attains this bound. $\square$

## 6. What survives a transfer to words?

### A test of the geometry

We selected 983 noun entries whose only definition clause had two taggable
items, a uniquely tagged adjective followed by a uniquely tagged noun. The
defined sense and the noun had to map to Open English WordNet. Keeping one
entry per modifier and kind, then requiring three kinds per modifier, left
307 senses in 43 groups. Three pairs of modifiers also had three or more
kinds in common. We counted shared questions only once.

For each noun choose a longest root path through hypernyms and instance
hypernyms, breaking ties by the lexicographically greatest sequence of
identifiers. Longer common prefixes mean closer kinds. Apply the same rule
to the **defined words' own** paths to obtain reference answers. Both sides
use WordNet. Agreement measures consistency with that proxy.

For a baseline, give each of the 6,323 seeds its own orthogonal unit vector.
Expand the selected recipes recursively, keeping distinct prerequisites in
first-occurrence order and splitting each list at its middle to form binary
Collections. A singleton reuses its vector. Exact dyadic arithmetic gave
43,444 matches in 120,099 questions (36.2%). Only 924 seeds occurred in
these histories. The tree shape and equidistant seeds are modeling choices.

Using **local** kinds as base Entities instead gave 89,699 matches in
112,101 shared-modifier questions (80.0%). The denominators differ. For
the remaining 7,998 questions we varied the importance of the modifier.

| Rule | Matches overall | Matches on 5,044 strict references |
|:--|--:|--:|
| Modifier first | 3,340 | 2,820 |
| Kind first | 4,312 | 3,792 |
| Ignore modifier | 5,382 | 3,476 |

A small positive $D^2$ below every positive gap between squared kind
distances, including zero as a level, gives kind priority in the orthogonal
construction. The two priority rules disagree on 1,900 answers. The
difference between total and strict matches shows how strongly ties affect
the evaluation.

### A conservative export

Keep only answers on which both priority choices and the word-level
reference agree. Of 118,199 stable answers, 25,452 failed the latter check.
Compress the remaining 92,747 by Theorem 2. We obtained 3,414 supplied rows
and 89,333 additional answers through inference. A replay through the Space
reader preserved all 8,775 original three-word comparisons and 23 demo
queries. The current [words.csv](../../words.csv) has 329 labels, including
302 additions. Its words are Entities. The transfer preserves these answers
without asserting that the Entities coincide with the tested midpoints.

This is a small, selected sample. The available Three Terms Task data had
no full three-label overlap with the merged vocabulary. No human or model
judgments filled the gaps. Neither the geometry of arbitrary glosses nor the
accuracy of the exported answers against human judgments has been established.

## 7. Practical algorithms and elapsed time

### Shrink the graph before searching

In [seeds.py](seeds.py), first take missing definitions as seeds. Delete
sources and sinks. Select every self-loop. Bypass any remaining vertex with
one predecessor or one successor, connecting its predecessors directly to
its successors. Every cycle through that vertex visits the unique neighbor,
so choosing the neighbor instead can only help. Shortcuts preserve the
remaining cycle constraints. Repeat locally after each change.

When reductions stall, let $i$ and $j$ be the current counts of inputs and
users, and $r$ the number of neighbors in both sets. Choose the vertex
maximizing $(i+\alpha r)(j+\beta r)$, breaking ties by greatest sense ID.
Select it as a seed and reduce again. The degree product counts two-edge
walks through a vertex. Reciprocal neighbors also give immediate two-cycles.
The score is a heuristic. Finally, visit proposed seeds in increasing ID
order and restore a seed's recipe if following its inputs cannot lead back
to itself without passing another seed. A single pass suffices to remove
redundancies because later restorations can only add paths.

With $(0,0)$, this gave 6,355 seeds before pruning and 6,333 after replaying
the deletion test on the original graph. The parallel variant runs the
initial reductions once, leaving 1,586 vertices. It prunes each candidate on
that residual graph, then checks the winner against the original graph.

### Parallel search and a minimum-round schedule

[parallel.py](parallel.py) streams the verified archive in roughly 1 MiB
batches ending at complete synsets. Workers parse batches while the parent
decompresses the next ones. At most 16 batches wait in the map buffer. The
parent joins keys before reducing the graph. Workers reuse the pool to try
all 64 ordered weight pairs from $\{0,1,2,3,5,8,16,64\}^2$. Each receives
the reduced graph once per batch of policies. Only the best result returns
from each batch. Minimizing by size and then policy makes the choice
independent of completion order. The winning $(2,3)$ gives 6,329 seeds.
The tuned variant reuses that choice on this corpus.

For a fixed seed set and fixed acyclic recipes, place seeds in round zero.
Schedule each remaining sense in round $1+\max t(u)$ over its prerequisites
$u$. Maintain a count of missing prerequisites and release all newly ready
senses together. With unit-time constructions and enough workers, this
minimizes the completion time of **every** sense. Indeed, each positive
round has a prerequisite in the previous round. Following these witnesses
yields a chain requiring that many steps in any schedule. This is the
critical path lower bound. The winning schedule has depth 193. The 6,333-seed heuristic had depth 165. The earlier
6,323-seed construction had depth 229. These observations give no lower bound across different seed choices.

## 8. What does an exact minimum cost?

We loaded the all-tags graph once and ran three methods on those same
117,659 vertices and 450,268 dependencies. [benchmark.py](benchmark.py)
uses CPython 3.14.10 with the HiGHS 1.16.1 Python bindings, NetworkX 3.7
and NumPy 2.4.6 on the machine in §9. All three methods rerun the shared
reduction independently. It fixes 6,066 seeds and leaves 1,586 vertices.

* **Exact** applies additional reductions, builds a fresh integer program,
  adds cycle inequalities and checks the lower bound (§2). HiGHS runs on
  one thread. All solver-specific work counts as selection time.
* **The 64-policy sweep** sends the residual graph to 32 persistent workers. The
  timer includes dispatch, data transfer, search, pruning and gathering
  the results.
* **Tuned** runs the previously selected $(2,3)$ policy in the calling
  process. It includes pruning. It benefits from tuning on this corpus.

Each method warmed up once. We then tried every permutation of the three
methods, giving six timed trials per method. We excluded loading, process
startup and shutdown. Each replay scheduled every sense against the
original dependencies. The [raw timings](benchmark.csv) include the
warm-up as trial zero. The table gives medians in seconds, computed
independently for each column. Through selection includes reduction.

| Method | Seeds | Reduce | Select | Through selection | Replay | Total |
|:--|--:|--:|--:|--:|--:|--:|
| Exact | 6,323 | 0.479 | 3.805 | 4.290 | 0.351 | 4.645 |
| 64 policies | 6,329 | 0.484 | 0.140 | 0.626 | 0.336 | 0.966 |
| Tuned | 6,329 | 0.489 | 0.033 | 0.521 | 0.333 | 0.858 |

The exact solver took 117 times as long as the tuned policy on the reduced
graph. The ratio fell to 8.2 after including reduction, and to 5.4 after
including replay. The tuned policy saved about 108 ms over the 64-policy
sweep in median total time. Most of the tuned run went into work common
to all three methods.

### What the extra work buys

The exact solver selected 257 more seeds after the common reduction.
The heuristics selected the same 263. Their excess is six senses, about
0.095% of the minimum. Both yield valid constructions. Only the exact run
establishes how close the heuristics came.

The exact solution here had depth 236, compared with 229 in §7 for the
same minimum size. Different reductions and tie choices can yield different
minimum sets. The two heuristics had depth 193. If construction latency
matters, the objective should account for depth as well as the seed count.

For this graph, use the fixed policy when rebuilding frequently. Use the
64-policy sweep to select weights when the graph changes. Use the exact
solver when a lower bound or the last few seeds justify its cost. The
ranking of the methods on other dictionaries remains an empirical question.

## 9. End-to-end timing and joint compression

Three runs per configuration used CPython 3.15.0rc3 on an AMD Ryzen 9
9950X with 16 physical cores and 32 hardware threads. Median elapsed
seconds include archive verification, parsing, reduction, search, schedule
replay and worker startup and shutdown. They exclude downloading, interpreter
launch and writing the optional CSV. One worker uses the caller directly.
Finish includes replay and worker exit. Stage medians need not sum to the median total.

| Workers | Load | Reduce | Search | Finish | Total | Tuned total |
|--:|--:|--:|--:|--:|--:|--:|
| 1 | 4.758 | 0.533 | 2.030 | 0.333 | 7.598 | 5.920 |
| 2 | 2.625 | 0.532 | 0.968 | 0.322 | 4.440 | — |
| 4 | 1.747 | 0.510 | 0.500 | 0.320 | 3.060 | 2.745 |
| 8 | 1.492 | 0.485 | 0.259 | 0.297 | 2.513 | 2.472 |
| 16 | 1.504 | 0.560 | 0.206 | 0.416 | 2.648 | 2.361 |
| 32 | 1.472 | 0.503 | 0.167 | 0.323 | 2.474 | — |

The 64-policy sweep gained $3.07\times$ end to end at 32 workers. Eight workers
came within 0.04 seconds. Parsing dominated after parallelization. The fastest
tested tuned configuration used 16 workers, gaining $2.51\times$ over tuned
serial execution. The tuned policy was selected on these data. The timings
are observations on one machine. The round theorem makes no claim of
optimal wall-clock time on finite hardware.

### A general decision criterion

Fix constructions and a finite menu $F$ of admissible judgments true in a
common reference realization giving the required answers. For every possible
world $w$ that disagrees with a target, form $E_w$, the menu judgments it
violates. A selection $D$ forces every target exactly when it intersects
every $E_w$. Otherwise a disagreeing world satisfies $D$. Conversely, hitting
all such sets eliminates every disagreeing world, while the reference
ensures consistency. An empty $E_w$ proves the menu insufficient.

This suggests an exact algorithm. Minimize the cost of hitting the sampled
sets, then seek a disagreeing completion using the finite Gram-matrix
criterion. Add its violated set and repeat. A sufficient minimizer of the
sample is globally cheapest for that menu. There are at most $2^{|F|}$
distinct sets, even with infinitely many drawings. The Python examples
implement the specialized graph algorithms. A general separation oracle
and a large-scale joint optimizer remain open implementation work.

For variable recipes $C$, primitive senses $B$ and decisions $D$, one
possible objective is $L(B)+L(C\mid B)+L(D\mid B,C)$, with an explicit
decoding convention and a fixed set of required answers. A real storage
claim requires accounting for labels, constructions and shared side
information. None of the seed counts alone measures encoded bytes.

## 10. Reproduction and scope of the proofs

From the repository root, the small example requires no corpus. The second
command accepts the [Princeton archive](https://wordnetcode.princeton.edu/glosstag-files/WordNet-3.0-glosstag.tar.gz)
at a local path and writes sense IDs with their earliest rounds. Seeds are
the rows at depth zero. Omit `--tuned` to search all 64 policies. Set
`--workers 1 2 4 8 16 32 --repeat 3` to repeat the archive comparison.

```sh
bazelisk run //space/papers/vocabulary:compress
uv run --locked python -m space.papers.vocabulary.parallel \
  /path/to/glosstag.tar.gz --workers 16 --tuned --schedule rounds.csv
uv run --locked python -m space.papers.vocabulary.compress \
  --compress space/words.csv > reduced.csv
bazelisk test //space/papers/vocabulary/...
```

The small example uses four senses with one two-sense cycle. In a separate
14-kind example, [modifiers.py](modifiers.py) encodes the selected branches,
suppressing unary nodes. All 1,092 kind questions agree with the extracted
tree. It reduces these to 90 decisions, adds 14 ties and two strict judgments,
constructs 28 Collections, then asks the actual Universe every question.
The CSV command expects consistent Entity decisions. On the 3,550-row
demo file the minimum subset retains every row. The 307-sense study and the two
alternative extraction policies are reported experiments.

The three-way benchmark in §8 runs separately with its own pinned Python
dependencies. Replace the archive path with the same local file as above.

```sh
PYTHONPATH="$PWD" PYTHONHASHSEED=0 OPENBLAS_NUM_THREADS=1 \
  uv run --no-project --script space/papers/vocabulary/benchmark.py \
  /path/to/glosstag.tar.gz > timings.csv
```

### Machine-checked statements

The Bazel Lean audit checks the following declarations in `Space.Vocabulary`.

- [vocabulary.lean](vocabulary.lean) proves `builds_iff_hits`,
  `builds_iff_acyclic`, `sufficient_iff_hits` and `optimal_of_sample`.
- [comparisons.lean](comparisons.lean) proves `preserves_paths`,
  `decision_bound` and `balanced_shift`. These cover path replacement,
  the edge count given a component bound and the linear step of §5.
- [collections.lean](collections.lean) proves `shared_modifier`,
  `midpoint_expansion`, `mixed_modifiers` and `modifier_priority`.
- [parallel.lean](parallel.lean) proves `earliest_rounds` for a feasible
  schedule with a tight predecessor at every positive round.

The tree counting argument, Gram perturbation and component enumeration are
paper proofs. Lean does not certify the corpus counts, benchmark times or
Python implementation.

### Sources

Max Kanat-Alexander, [Space From Reason Alone](https://github.com/mkanat/axioms/blob/526f09c3e95eb67b62657c14a50344f2f02f6450/space/space_from_reason_alone.md)
and its [mathematical companion](https://github.com/mkanat/axioms/blob/526f09c3e95eb67b62657c14a50344f2f02f6450/space/formalized.md).
The repository pins ReasonSpace at `fe3369c8` for Lean 4.37.

[WordNet Gloss Disambiguation Project](https://wordnetcode.princeton.edu/glosstag.shtml),
copyright 2008 Princeton University ([notice](Princeton-LICENSE.txt)).
[Open English WordNet contributors](https://github.com/globalwordnet/english-wordnet),
2025, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
We mapped sense keys and summarized selected paths.
Borghesani et al., [Three Terms Task](https://osf.io/at8cs/), aggregate data.

# Joint vocabulary compression

*Space research paper · 16 December 2026*

## Abstract

Can a definition pay for itself by making similarity decisions unnecessary?
In a sample of twelve animal senses, defining five young animals as Collections
cuts the description from 344 to 294 bits. It also answers 33 questions the
original Universe left open. Requiring those questions to stay open changes
the optimum to three definitions and 338 bits.

We give an exact algorithm for jointly choosing primitive Entities, midpoint
definitions and stored judgments under a fixed binary format. We derive two
ways to reduce the search. A shared modifier can turn geometry into an order
problem, sometimes leaving only two candidates. A shared primitive can split
the optimization into independent parallel searches. We also give an exact
Euclidean construction for any consistent table of Entity comparisons.

## 1. What a shorter vocabulary must preserve

The [first paper](vocabulary.md) minimized primitive senses for a dependency
model and stored rows for fixed comparisons. Here the definitions themselves
change which comparisons follow. A definition can save several rows, save
none, or make the requirements inconsistent.

Let the sender and receiver share an ordered dictionary of $N$ distinct
sense names. Each name is either a primitive Entity or an allowed binary
Collection $v=M(a,b)$ of other names. Equal Contribution places $v$ at
$(a+b)/2$. Definitions may nest and share inputs but must be acyclic.
Different senses of the same spelling need distinct names. The dictionary
contains every intermediate name we allow.

The input supplies required judgments $T$, additional judgments $F$ available
for storage, and questions $O$ that must stay open. A judgment compares two
distances from one subject, allowing a tie. A code selects definitions and
stores a subset of $T\cup F$. A valid code meets three conditions.

1. At least one Euclidean drawing of distinct primitive points satisfies all
   stored judgments with the specified midpoint constructions.
2. Every such drawing gives every answer in $T$.
3. For each question in $O$, at least two answers occur among those drawings.
   Different questions may use different witnesses.

An open question may lose one of three possible answers. Other questions
may change freely. This contract measures the information needed to reproduce
specified behavior. It gives no evidence that a proposed definition captures
a word's full meaning.

## 2. The exact search

### Counting bits

Set $w=\lceil\log_2 N\rceil$. In dictionary order emit a zero for a primitive
and a one followed by two $w$-bit indices for a Collection. For each judgment emit a one,
three indices and a two-bit answer (first, equal, second in that order). A final zero ends the stream. With $C$ Collections and $D$
judgments, the length in bits is

$$L=N+1+2wC+(3w+3)D.$$

The receiver reads the stream without the candidate menu or target list.
The Python prototype represents bits as characters. All lengths below count
bits before byte padding and exclude the shared dictionary. Under this format
a single new definition that saves one judgment always pays for itself.

### Search over definitions and evidence

Choose one option per name, including the primitive option. Discard cycles
and constructions with equivalent members. Test required questions and
selected rows for admissibility. Participants must have different contribution
profiles and collectively involve at least three primitive Entities.

For fixed definitions and selected evidence $E\subseteq F$, let $W(R)$ be
the set of drawings satisfying $E$ and $R\subseteq T$. Reject the branch if
$W(T)$ is empty or settles a protected question. This one check suffices
because $W(T)\subseteq W(R)$ and

$$R\text{ forces every target given }E\quad\Longleftrightarrow\quad W(R)=W(T).$$

Starting with all targets, visit each row once per branch. Always explore
keeping it. Explore deleting it exactly when the other remaining rows and
$E$ force it. If deletion fails, a counterexample drawing survives every
further deletion. If deletion succeeds, the drawing set stays unchanged.
Induction therefore gives a shortest sufficient subset. Keeping both branches
when deletion succeeds avoids settling for a locally irreducible subset.

Add the costs of the definitions and $E$, then take the cheapest surviving
branch. Stop a branch when the bits already committed cannot improve the best
code. With $r_i$ offered recipes per name the unpruned candidate count is
at most $2^{|F|+|T|}\prod_i(1+r_i)$. The guarantee is a global minimum for
this finite menu, contract and format. A different coding language can
change the winner.

The [general implementation](joint.py) uses the Space geometric checks.
The nonlinear fallback works in at most $s-1$ dimensions for $s$ participating
seeds. A solver timeout interrupts the search. It cannot certify a minimum.

## 3. How to check Euclidean consistency

### A constructive criterion for word files

A single drawing must satisfy every row simultaneously. For Entity-only rows,
create a vertex for every unordered pair of words that occurs as a distance.
Merge distances declared equal. Direct each strict comparison from shorter
to longer. A strict cycle after merging ties is impossible in any drawing.

Conversely, suppose there is no cycle. Give each class a nonnegative integer
rank that strictly increases along edges. Taking successive rounds of vertices
with no incoming edges suffices. Write $r_{ij}$ for the rank of the pair
$\{i,j\}$ and give unused pairs rank zero. Set

$$B=1+\max_i\sum_{j\ne i}r_{ij},\qquad
G_{ii}=B,\qquad G_{ij}=-r_{ij}\quad(i\ne j).$$

For each pair, give its endpoints opposite coordinates of magnitude
$\sqrt{r_{ij}}$ on a fresh axis. All other words have zero on that axis.
Give word $i$ a private coordinate $\sqrt{B-\sum_{j\ne i}r_{ij}}$.
Every private coordinate is positive, so the vectors are distinct. Their
inner products are exactly $G$. For distinct words,

$$\|p_i-p_j\|^2=2(B+r_{ij}).$$

This proves sufficiency and permits exact verification with integer arithmetic.
The [validator](../../validate_words.py) builds the sparse matrix and compares
both squared distances in each original row. It needs no floating point
tolerance. On [words.csv](../../words.csv) it found $B=321$ and verified
all 3,550 decisions on 329 words. The affine span has dimension at most 328.
A prescribed small dimension would require a separate test.

### Existence and implication

A drawing assigns answers even to open questions. For an Entity question,
a path forces a strict order and a shared class forces a tie. For two
incomparable classes, either orientation or a tie leaves an acyclic order.
The construction gives a witness for each choice. Thus the comparison graph
captures exactly what these Entity judgments force.

Arbitrary Collections introduce equations between positions. For instance,
$M(a,b)$ must be equally far from $a$ and $b$. Assigning a separate free
point to every name would lose those equations. The general search expands
midpoints before testing feasibility. The next section gives a family where
we can instead transform the questions and apply the graph criterion exactly.

## 4. A shared modifier changes the search

Let $p_i$ be $n$ base kinds and $y_i$ their corresponding modified senses.
Offer one recipe per sense, $y_i=M(p_i,m)$, for a shared primitive $m$.
Allow only questions entirely within one group and no additional evidence.
Choose any subset $S$ of recipes. Define auxiliary points

$$z_i=\begin{cases}p_i&i\in S,\\2y_i-m&i\notin S.\end{cases}$$

Then $y_i=M(z_i,m)$ for every $i$. All modified distances are half the
corresponding distances between the $z_i$. Replace each selected name by
its base name in the modified rows, retaining an independent name for each
unselected $z_i$. The Observer never has to construct these auxiliary points.

Every original drawing obeys the transformed orders. Conversely, draw the
transformed graph by §3, place $m$ on a fresh axis and take the indicated
midpoints. Free modified Entities are distinct from each other, the base
Entities and $m$. This construction extends every graph witness, including
witnesses for alternative answers. It establishes both feasibility and
forcing for the permitted questions.

For a fixed $S$, let $P$ count distance vertices, $c$ tie classes and $h$
strict covers in the transformed order. By the first paper the minimum is
$P-c+h$ rows. Keep a spanning tree of ties per class and one row per cover,
then restore the original word names for those rows. Test protected questions
against the resulting graph.

### When two candidates suffice

Suppose the two layers give identical complete comparisons under the pairing,
and one layer admits a basis of $H-1$ rows for $H=\binom n2$ distances.
A complete layer connects its distance vertices since adjacent pairs sharing
an endpoint are compared. Choosing no recipes requires $2(H-1)$ rows.
Choosing all requires $H-1$. One recipe merges no distances and costs extra.

For $k\ge2$ recipes, the layers share $\binom k2$ distance vertices. Their
union is connected, so any sufficient basis needs at least $2H-\binom k2-1$
rows. Put $r=2w$ and $d=3w+3$. Twice the excess over the all-primitive cost
is bounded below by $\Delta(k)=2rk-d(k(k-1)-2)$. Since

$$n\Delta(k)-k\Delta(n)=d(n-k)(nk+2)\ge0,$$

we have $\Delta(k)\ge\min(0,\Delta(n))$. Both endpoint costs are attainable,
so no mixture can improve on both. [The implementation](layers.py) checks
these hypotheses before skipping mixtures.

## 5. What the optimizer discovers

### Four names with no preferred definition

Take dictionary $(a,b,c,x)$. For each name offer all three unordered pairs of
the other names, giving $4^4$ plans before admissibility checks. Require

$$d(a,b)<d(a,c),\quad d(b,a)<d(b,c),\quad
d(a,x)<d(a,c),\quad d(b,x)<d(b,c).$$

With four primitives all four rows are necessary. The optimizer chooses
$b=M(a,x)$ and keeps only $d(a,x)<d(a,c)$. Indeed $d(a,b)=d(b,x)=d(a,x)/2$
and $d(b,c)\ge d(a,c)-d(a,b)>d(a,b)$. The complete stream is
`010011001001110000`, 18 bits instead of 41. This example discovers the
midpoint without a hint about which name to define.

### A vocabulary with conflicting evidence

From the demo Universe take *dog, wolf, lion, horse, goat, deer* and
*puppy, wolf pup, lion cub, foal, kid, fawn*. Offer the six corresponding
midpoints with *young*. Ask every within-group question once up to reversal.
The original answers 18 of 60 in the first group and 42 of 60 in the second.

All six recipes together are impossible. The lion is closer to the wolf
than to the dog, while the lion cub is equally close to the wolf pup and
the puppy. A common midpoint operation preserves that strict ordering.
Exhaustive enumeration of the 64 selections gives the following counts
and minimum bit lengths for each number $k$ of selected recipes.

| $k$ | Feasible | Bits | Feasible keeping open questions | Bits |
|---:|---:|---:|---:|---:|
| 0 | 1 | 344 | 1 | 344 |
| 1 | 6 | 352 | 6 | 352 |
| 2 | 15 | 360 | 15 | 360 |
| 3 | 19 | 338 | 6 | 338 |
| 4 | 12 | 301 | 0 | — |
| 5 | 3 | 294 | 0 | — |
| 6 | 0 | — | 0 | — |

One 294-bit winner defines every young animal except *lion cub*. It forces
33 new answers, including the choice for *wolf* between *dog* and *horse*.
Protecting all 60 open questions leaves a 338-bit winner defining *puppy*,
*kid* and *fawn*. Its six-bit saving disappears when each complete stream
is rounded up to bytes. Both take 43 bytes. Even one recipe reduces the
primitive count, yet the best one-recipe code costs eight extra bits.

## 6. Parallel search at a shared Entity

Choose a name $a$ that must remain primitive. Connect any two other names
appearing together in a target, protected question, optional judgment or
candidate recipe. Take connected components. Including even unused options
ensures that no legal choice can later introduce a dependency between blocks.

### Why the minima add

Every global drawing restricts to a drawing of each block. Conversely, choose
one drawing per block and translate its anchor to the origin. Give different
blocks mutually orthogonal coordinate subspaces. The resulting points preserve
every local distance and midpoint. Distinct primitives in different blocks
cannot coincide because the only shared point of the subspaces is the anchor,
and each local primitive other than the anchor has positive distance from it.
Unused names can take fresh private axes.

Whenever every block is feasible, any drawing of one block extends this way.
Hence a local counterexample to forcing is also a global counterexample.
Every possible answer to a protected question survives combination. Acyclicity
and admissibility also hold locally since all definitions share at most a
primitive root. Each block can therefore select its own minimum. Price every
index at the global width $w$, concatenate the winning recipes and rows, and
pay the common $N+1$ bits once.

This proof uses unrestricted dimension. With multiple shared points, separate
drawings could disagree about their distances. The implementation makes no
claim of independence for such separators.

### A benchmark with nested midpoints

For names $(a,b,c,u,v)$ offer $u=M(a,b)$ and $v=M(a,u)$. Require $a$ to be
closer to each of $b,u,v$ than to $c$. Keeping the judgment for $b$ and both
recipes suffices since the other two distances are half and a quarter of
$d(a,b)$. This reduces 42 bits to 30.

Replicate this example sixteen times, sharing only $a$. There are 65 names,
48 targets and 32 optional definitions. The raw product of $2^{32}$ choices
becomes sixteen independent searches over four plans each. The optimum has
33 primitives, 32 recipes and 16 judgments. With $w=7$ it costs

$$66+14\cdot32+24\cdot16=898\text{ bits}.$$

Serial decomposition took 251.388 ms. Eight warmed worker processes took
34.929 ms for the same optimum, a factor of 7.20. Partitioning removes the
combinatorial product even on one worker. Extra workers help when the
remaining blocks are large enough to outweigh process communication.

## 7. Measurements and reproducibility

All baselines use a minimum equivalent table with every name primitive, in
the same bit format. Repeated trees duplicate the first paper's ordering of
$n$ kinds under one modifier. The largest case asks 2,184 questions. The
endpoint test cuts its description by 45.3%.

| Workload | Method | Seeds | Recipes | Rows | Base bits | Bits | ms |
|:--|:--|--:|--:|--:|--:|--:|--:|
| Four names | General | 3 | 1 | 1 | 41 | 18 | 19.434 |
| Nested | General | 3 | 2 | 1 | 42 | 30 | 16.319 |
| Animals | Graph | 8 | 5 | 16 | 344 | 294 | 3.173 |
| Keep open | Graph | 10 | 3 | 20 | 344 | 338 | 15.389 |
| Tree 3 | General | 4 | 3 | 2 | 56 | 50 | 365.132 |
| Tree 3 | All subsets | 4 | 3 | 2 | 56 | 50 | 0.083 |
| Tree 3 | Endpoints | 4 | 3 | 2 | 56 | 50 | 0.029 |
| Tree 6 | All subsets | 7 | 6 | 14 | 434 | 272 | 6.261 |
| Tree 6 | Endpoints | 7 | 6 | 14 | 434 | 272 | 0.257 |
| Tree 9 | All subsets | 10 | 9 | 35 | 1,280 | 740 | 198.139 |
| Tree 9 | Endpoints | 10 | 9 | 35 | 1,280 | 740 | 1.003 |
| Tree 14 | Endpoints | 15 | 14 | 90 | 3,270 | 1,790 | 4.497 |
| 16 blocks | Serial | 33 | 32 | 16 | 1,218 | 898 | 251.388 |
| 16 blocks | 8 workers | 33 | 32 | 16 | 1,218 | 898 | 34.929 |

The [benchmark](joint_benchmark.py) reports [five trials](joint_benchmark.csv)
after one warm-up per case. Times are median wall milliseconds on a Ryzen 9
9950X with CPython 3.15. They include worker communication and exclude input
preparation, pool startup, encoding and replay.

Each trial decodes its stream and checks the answers. The four-name, nested
and block cases use the ordinary Space engine. Trees and animals use §4.
A separate ordinary replay of the protected animal code confirmed all 60
known answers but exceeded a 16-second limit during the open questions.
The transformed graph checked all 120. Tests also check both animal winners
by evaluating the actual midpoints in an integer Gram drawing.

### Reproduction and proof scope

Run from the repository root. The validator also accepts a CSV path after
`--` with columns `subject,first,second,similarity`.

```sh
bazelisk run //space:validate_words
bazelisk run //space/papers/vocabulary:joint_benchmark > timings.csv
bazelisk test //space/...
```

[Lean](joint.lean) proves the drawing-set and deletion criteria, soundness
and optimality of the recursive subset search, composition of minima and the
block implication given extension. [The geometric proofs](layers.lean) cover
the lifted midpoint, order preservation, the endpoint inequality and the
four-name implication. The component counts, extension construction and
Gram construction are mathematical arguments here. The Python implementation,
solver calls and timings lie outside the machine-checked claims.

import Mathlib.Basic.Real.Basic
import Mathlib.Data.Sym.Sym2
import Mathlib.Logic.Relation
import ReasonSpace.Certificates

/-! Collection comparisons reduce to comparisons of contribution differences.
Free choice applies when all vertices are distances between distinct Entities.
An edge goes from shorter to longer. A tie supplies both directions. -/
noncomputable section
namespace Space
open Relation ReasonSpace.Paper
open scoped Classical

section Collections
variable {I V : Type*} [Fintype I] [NormedAddCommGroup V] [InnerProductSpace ℝ V]
  {s : Laws I} {p : I → V} {z x y a b c d : W I} {k : ℝ}

private theorem scaled_distance (p : I → V) (hk : 0 < k) (h : z - x = k • (a - b)) :
    dist (mark p z) (mark p x) = k * dist (mark p a) (mark p b) := by
  have e : mark p z - mark p x = k • (mark p a - mark p b) := by
    have eq : mark p (z - x) = mark p (k • (a - b)) := congrArg (mark p) h
    simpa only [mark, Pi.sub_apply, Pi.smul_apply, smul_eq_mul, mul_smul, sub_smul,
      Finset.sum_sub_distrib, Finset.smul_sum, smul_sub] using eq
  rw [dist_eq_norm, e, norm_smul, Real.norm_eq_abs, abs_of_pos hk, dist_eq_norm]

/-- Cancel shared contributions and a common positive scale. The resulting
differences need not themselves form a permissible Observer question. -/
theorem compare_scaled (h : RepresentsAll p s) (q : Ask z x y) (hk : 0 < k)
    (first : z - x = k • (a - b)) (second : z - y = k • (c - d)) :
    s.r z x y ↔ dist (mark p a) (mark p b) ≤ dist (mark p c) (mark p d) := by
  rw [h.weak q, scaled_distance p hk first, scaled_distance p hk second,
    mul_le_mul_iff_right₀ hk]

end Collections

section Graph
variable {α : Type*} {edge : α → α → Prop} {rank : α → ℝ} {a b : α}

def Fits (edge : α → α → Prop) (rank : α → ℝ) : Prop :=
  ∀ ⦃u v⦄, edge u v → rank u ≤ rank v ∧ (rank v ≤ rank u → edge v u)

/-- A path forces a weak comparison. It forces equality exactly when
there is a return path. -/
theorem forced (h : Fits edge rank) (path : ReflTransGen edge a b) :
    rank a ≤ rank b ∧ (rank b ≤ rank a ↔ ReflTransGen edge b a) := by
  have along {u v} (p : ReflTransGen edge u v) : rank u ≤ rank v := by
    induction p with
    | refl => exact le_rfl
    | tail _ step ih => exact ih.trans (h step).1
  refine ⟨along path, ?_, along⟩
  induction path with
  | refl => exact fun _ => .refl
  | tail path step ih =>
    intro back
    exact .head ((h step).2 (back.trans (along path))) (ih ((h step).1.trans back))

/-- Raising a vertex and everything reachable from it preserves all decisions. -/
private theorem raise (h : Fits edge rank) (start : α) {amount : ℝ}
    (nonneg : 0 ≤ amount) :
    Fits edge (fun e => rank e + if ReflTransGen edge start e then amount else 0) := by
  intro u v step
  have mono : (if ReflTransGen edge start u then amount else 0) ≤
      (if ReflTransGen edge start v then amount else 0) := by
    by_cases p : ReflTransGen edge start u
    · simp [p, p.tail step]
    · by_cases q : ReflTransGen edge start v <;> simp [p, q, nonneg]
  exact ⟨add_le_add (h step).1 mono, fun back => (h step).2 (by linarith)⟩

end Graph

abbrev Pair (I : Type*) := {e : Sym2 I // ¬ e.IsDiag}

variable {I : Type*} {edge : Pair I → Pair I → Prop} {rank : Pair I → ℝ}
  {a b : Pair I}

def length {V : Type*} [MetricSpace V] (p : I → V) (e : Pair I) : ℝ :=
  Sym2.lift ⟨fun i j => dist (p i) (p j), fun _ _ => dist_comm _ _⟩ e.val

/-- T4 (§30) realizes a ranking of all unordered pairs in one drawing. -/
private theorem realize [Fintype I] (r : Pair I → ℝ) :
    ∃ (s : Laws I) (p : I → EuclideanSpace ℝ (I ⊕ I × I)),
      RepresentsAll p s ∧ ∀ u v, length p u ≤ length p v ↔ r u ≤ r v := by
  let score (e : Sym2 I) := if h : ¬ e.IsDiag then r ⟨e, h⟩ else 0
  obtain ⟨s, p, rep, _, order⟩ := full_order (fun i j => score s(i, j))
    (fun _ _ => congrArg score Sym2.eq_swap)
  refine ⟨s, p, rep, ?_⟩
  rintro ⟨u, hu⟩ ⟨v, hv⟩
  induction u, v using Sym2.inductionOn₂ with
  | _ i j k l =>
    have o := order i j k l (mt Sym2.mk_isDiag_iff.mpr hu) (mt Sym2.mk_isDiag_iff.mpr hv)
    simp only [score, dite_eq_left hu, dite_eq_left hv] at o
    exact o

/-- If neither pair reaches the other, either strict order or a tie can be
chosen by comparing arbitrary scores x and y. The new drawing preserves
every recorded comparison. -/
theorem free_choice [Fintype I] (h : Fits edge rank)
    (ab : ¬ ReflTransGen edge a b) (ba : ¬ ReflTransGen edge b a) (x y : ℝ) :
    ∃ (s : Laws I) (p : I → EuclideanSpace ℝ (I ⊕ I × I)),
      RepresentsAll p s ∧ Fits edge (length p) ∧
      (length p a ≤ length p b ↔ x ≤ y) ∧ (length p b ≤ length p a ↔ y ≤ x) := by
  -- A common offset lets us reach both target scores using only increases.
  let offset := max (rank a - x) (rank b - y)
  have left : 0 ≤ offset - (rank a - x) := sub_nonneg.mpr (le_max_left _ _)
  have right : 0 ≤ offset - (rank b - y) := sub_nonneg.mpr (le_max_right _ _)
  let r (e : Pair I) := rank e +
    (if ReflTransGen edge a e then offset - (rank a - x) else 0) +
    (if ReflTransGen edge b e then offset - (rank b - y) else 0)
  have fits : Fits edge r := raise (raise h a left) b right
  have ra : r a = offset + x := by simp [r, ba, ReflTransGen.refl]; ring
  have rb : r b = offset + y := by simp [r, ab, ReflTransGen.refl]; ring
  obtain ⟨s, p, rep, order⟩ := realize r
  refine ⟨s, p, rep, ?_, ?_, ?_⟩
  · intro u v step
    exact ⟨(order u v).mpr (fits step).1, fun back => (fits step).2 ((order v u).mp back)⟩
  · rw [order, ra, rb, add_le_add_iff_left]
  · rw [order, rb, ra, add_le_add_iff_left]

end Space

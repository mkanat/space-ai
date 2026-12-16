import ReasonSpace.Certificates
import Mathlib.Tactic.Linarith

noncomputable section
namespace Space.Vocabulary
open ReasonSpace ReasonSpace.Paper
variable {V : Type*} [NormedAddCommGroup V] [InnerProductSpace ℝ V]

/-- A shared modifier preserves the answer, including either direction of a tie. -/
theorem shared_modifier {I : Type*} [Fintype I] {s : Laws I} {p : I → V}
    {i j k a : W I} (rep : RepresentsAll p s) (base : Ask i j k)
    (derived : Ask (pair i a) (pair j a) (pair k a)) :
    s.r (pair i a) (pair j a) (pair k a) ↔ s.r i j k := by
  rw [rep.weak derived, rep.weak base, mark_pair, mark_pair, mark_pair,
    mid_dist, mid_dist, div_le_div_iff_of_pos_right (by norm_num : (0 : ℝ) < 2)]

/-- Expansion before imposing any ties. -/
theorem midpoint_expansion (i j a b : V) :
    4 * dist (midpoint ℝ i a) (midpoint ℝ j b) ^ 2 =
      dist i j ^ 2 + dist a b ^ 2 + dist i b ^ 2 + dist j a ^ 2 -
      dist i a ^ 2 - dist j b ^ 2 := by
  rw [median, dist_comm i (midpoint ℝ j b), dist_comm a (midpoint ℝ j b),
    median, median, dist_comm j i, dist_comm b i, dist_comm b a]
  ring

theorem mixed_modifiers {i j a b : V}
    (hi : dist i a = dist i b) (hj : dist j a = dist j b) :
    4 * dist (midpoint ℝ i a) (midpoint ℝ j b) ^ 2 =
      dist i j ^ 2 + dist a b ^ 2 := by
  rw [midpoint_expansion, hi, hj]
  ring

/-- Two comparisons put the modifier separation above a maximal kind distance.
The other candidate can have any kind, including the subject's. -/
theorem modifier_priority {i j k a b : V} {longest cross : ℝ}
    (hi : dist i a = dist i b) (hk : dist k a = dist k b)
    (bound : dist i j ≤ longest) (first : longest < cross) (second : cross < dist a b) :
    dist (midpoint ℝ i a) (midpoint ℝ j a) <
      dist (midpoint ℝ i a) (midpoint ℝ k b) := by
  have h := dist_sq_lt.mpr (bound.trans_lt (first.trans second))
  rw [← dist_sq_lt, mid_dist]
  linarith [mixed_modifiers hi hk, sq_nonneg (dist i k)]

end Space.Vocabulary

import ReasonSpace.Certificates
import Mathlib.Algebra.BigOperators.Ring.Finset
import Mathlib.Tactic.Ring

noncomputable section
namespace Space
open ReasonSpace.Paper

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

open scoped RealInnerProductSpace

/-- The double sum counts every unordered pair twice. Diagonal terms vanish. -/
theorem distance_sum {I V : Type*} [Fintype I] [NormedAddCommGroup V]
    [InnerProductSpace ℝ V] (p : I → V) (c : I → ℝ) (zero : ∑ i, c i = 0) :
    (∑ i, ∑ j, c i * c j * dist (p i) (p j) ^ 2) = -2 * ‖mark p c‖ ^ 2 := by
  have expand (i j : I) :
      c i * c j * dist (p i) (p j) ^ 2 =
      c i * ‖p i‖ ^ 2 * c j + c i * (c j * ‖p j‖ ^ 2) -
      2 * ⟪c i • p i, c j • p j⟫ := by
    rw [dist_eq_norm, norm_sub_sq_real, real_inner_smul_left, real_inner_smul_right]
    ring
  simp only [expand, Finset.sum_sub_distrib, Finset.sum_add_distrib,
    ← Finset.mul_sum, zero, mul_zero, zero_add,
    ← Finset.sum_mul, zero_mul, ← inner_sum, ← sum_inner, mark,
    real_inner_self_eq_norm_sq]
  ring

end Space

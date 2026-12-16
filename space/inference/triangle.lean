import Mathlib.Basic.Real.Basic
import Mathlib.Tactic.Ring

/-! Reduce a tie on the squared sides of a triangle to one real parameter.
Positivity of the three sides and the given comparisons are checked separately. -/
noncomputable section
namespace Space.Triangle

def scale (a b c : ℝ) := 3 * (a^2 + b^2 + c^2) - (a+b+c)^2

def side (a b c t : ℝ) := a^2 + b^2 + c^2 - (a+b+c)*a + (b-c)*t

/-- Every normalized tie lies on the proposed line. -/
theorem tie_line (a b c x y z : ℝ) (pos : 0 < scale a b c)
    (size : x+y+z = scale a b c) (tie : a*x+b*y+c*z = 0) :
    ∃ t, x = side a b c t ∧ y = side b c a t ∧ z = side c a b t := by
  let v := (b-c)*x + (c-a)*y + (a-b)*z
  let t := v / scale a b c
  have ht : scale a b c * t = v := mul_div_cancel₀ _ pos.ne'
  refine ⟨t, ?_, ?_, ?_⟩
  all_goals
    apply mul_left_cancel₀ pos.ne'
    unfold side
    rw [mul_add, mul_left_comm (scale a b c) _ t, ht]
    conv_rhs => rw [← size]
    unfold v scale
    apply sub_eq_zero.mp
  · calc
      _ = (2*a-b-c)*(a*x+b*y+c*z) := by ring
      _ = _ := by rw [tie]; ring
  · calc
      _ = (2*b-c-a)*(a*x+b*y+c*z) := by ring
      _ = _ := by rw [tie]; ring
  · calc
      _ = (2*c-a-b)*(a*x+b*y+c*z) := by ring
      _ = _ := by rw [tie]; ring

/-- On this line the two-vector Gram determinant is nonnegative precisely
inside the stated interval. Both endpoints are allowed. -/
theorem area_bound (a b c t : ℝ) (pos : 0 < scale a b c) :
    let x := side a b c t
    let y := side b c a t
    let z := side c a b t
    x+y+z = scale a b c ∧ a*x+b*y+c*z = 0 ∧
    (0 ≤ 4*x*y - (x+y-z)^2 ↔ t^2 ≤ -(a*b+b*c+c*a)) := by
  intro x y z
  have area : 4*x*y - (x+y-z)^2 = 2 * scale a b c * (-(a*b+b*c+c*a) - t^2) := by
    unfold x y z side scale
    ring
  rw [area, mul_nonneg_iff_of_pos_left (mul_pos zero_lt_two pos), sub_nonneg]
  refine ⟨?_, ?_, Iff.rfl⟩ <;> unfold x y z side <;> try unfold scale
  all_goals ring

end Space.Triangle

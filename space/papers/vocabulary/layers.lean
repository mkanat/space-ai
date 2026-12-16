import ReasonSpace.Certificates
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Module

noncomputable section
namespace Space.Joint
variable {V : Type*} [NormedAddCommGroup V] [InnerProductSpace ℝ V]

/-- A free sense in a partially constructed layer can also be written as
a midpoint using a virtual point. The Observer need never construct it. -/
theorem lift_free (x a : V) : midpoint ℝ ((2 : ℝ) • x - a) a = x := by
  rw [midpoint_eq_smul_add, invOf_eq_inv]
  module

theorem layer_order (x y z a : V) :
    dist (midpoint ℝ x a) (midpoint ℝ y a) ≤ dist (midpoint ℝ x a) (midpoint ℝ z a) ↔
    dist x y ≤ dist x z := by
  rw [ReasonSpace.mid_dist, ReasonSpace.mid_dist,
    div_le_div_iff_of_pos_right (by norm_num : (0 : ℝ) < 2)]

/-- Twice the extra bit cost above the all-primitive table using the
component bound, for at least two selected recipes. -/
def delta (recipe row k : ℤ) := 2 * recipe * k - row * (k * (k - 1) - 2)

/-- A mixture cannot improve both endpoint costs for the complete repeated tree. -/
theorem endpoints (recipe row n k : ℤ) (hr : 0 ≤ row) (hn : 0 < n)
    (hk : 0 ≤ k) (le : k ≤ n) :
    min 0 (delta recipe row n) ≤ delta recipe row k := by
  have bound : k * delta recipe row n ≤ n * delta recipe row k := by
    have h := mul_nonneg (mul_nonneg hr (sub_nonneg.mpr le))
      (show 0 ≤ n * k + 2 by nlinarith [mul_nonneg hn.le hk])
    unfold delta
    linarith only [h]
  apply le_of_mul_le_mul_left _ hn
  calc
    _ ≤ k * min 0 (delta recipe row n) :=
      mul_le_mul_of_nonpos_right le (min_le_left _ _)
    _ ≤ k * delta recipe row n := mul_le_mul_of_nonneg_left (min_le_right _ _) hk
    _ ≤ _ := bound

/-- One preference suffices for all four targets of the unrestricted four-name search. -/
theorem discovered_midpoint {a x c : V} (h : dist a x < dist a c) :
    let b := midpoint ℝ a x
    dist a b < dist a c ∧ dist b a < dist b c ∧ dist b x < dist b c := by
  have ab : dist (midpoint ℝ a x) a = dist a x / 2 := by
    rw [midpoint_comm]
    simpa [dist_comm x a] using ReasonSpace.mid_dist x a a
  have bx : dist (midpoint ℝ a x) x = dist a x / 2 := by
    simpa using ReasonSpace.mid_dist a x x
  have tri := dist_triangle a (midpoint ℝ a x) c
  rw [dist_comm a (midpoint ℝ a x)] at tri
  dsimp only
  rw [dist_comm a (midpoint ℝ a x)]
  refine ⟨?_, ?_, ?_⟩ <;> linarith [(dist_nonneg : 0 ≤ dist a x)]

end Space.Joint

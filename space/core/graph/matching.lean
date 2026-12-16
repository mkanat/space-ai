import ReasonSpace.Certificates
import Mathlib.Combinatorics.Hall.Finite
import Mathlib.Algebra.Order.BigOperators.Group.Finset
import Mathlib.Tactic.Linarith
import Mathlib.Algebra.BigOperators.Ring.Finset
import Mathlib.Tactic.Ring

/-! Each index stands for one unit of a coefficient. Balanced comparisons
have equally many units on both sides. The relation is graph
reachability, including ties. The shift theorem in test_utils/geometry.lean turns scores
into squared distances without changing the difference of the sums. -/
namespace Space
open Finset
variable {P I : Type*} [Fintype I] {r : P → P → Prop} {x y : I → P}

/-- The scores preserve the order and reflect ties on comparable pairs. -/
def Respects (r : P → P → Prop) (d : P → ℝ) : Prop :=
  ∀ ⦃a b⦄, r a b → d a ≤ d b ∧ (d b ≤ d a → r b a)

def Matches (r : P → P → Prop) (x y : I → P) : Prop :=
  ∃ f : I ≃ I, ∀ i, r (x i) (y (f i))

/-- Any unused positive term makes a full match strictly smaller. -/
theorem surplus {J : Type*} [Fintype J] {z : J → P} {d : P → ℝ}
    (hd : Respects r d) (pos : ∀ j, 0 < d (z j))
    (f : I ↪ J) (m : ∀ i, r (x i) (z (f i))) (unused : ∃ j, ∀ i, f i ≠ j) :
    ∑ i, d (x i) < ∑ j, d (z j) := by
  classical
  obtain ⟨j, hj⟩ := unused
  calc
    _ ≤ ∑ i, d (z (f i)) := sum_le_sum fun i _ => (hd (m i)).1
    _ = ∑ k ∈ univ.map f, d (z k) := (sum_map _ f (fun k => d (z k))).symm
    _ < _ := sum_lt_sum_of_subset (subset_univ _) (mem_univ j)
      (by simpa using hj) (pos j) (fun k _ _ => (pos k).le)

/-- A match in just one direction forces strict inequality. -/
theorem one_way {d : P → ℝ} (hd : Respects r d)
    (m : Matches r x y) (n : ¬Matches r y x) :
    ∑ i, d (x i) < ∑ i, d (y i) := by
  obtain ⟨f,h⟩ := m
  rw [← f.sum_comp (fun i => d (y i))]
  apply sum_lt_sum (fun i _ => (hd (h i)).1)
  by_contra! hn
  apply n
  refine ⟨f.symm, fun i => ?_⟩
  simpa using (hd (h (f.symm i))).2 (hn _ (mem_univ _))

/-- Hall's condition is necessary as well as sufficient for a weak inequality
to hold in every completion of a consistent distance order. -/
theorem matching_iff (refl : ∀ a, r a a)
    (trans : ∀ ⦃a b c⦄, r a b → r b c → r a c)
    {d : P → ℝ} (hd : Respects r d) :
    Matches r x y ↔ ∀ s : P → ℝ, Respects r s → ∑ i, s (x i) ≤ ∑ i, s (y i) := by
  classical
  constructor
  · rintro ⟨f,h⟩ s hs
    rw [← f.sum_comp (fun i => s (y i))]
    exact sum_le_sum fun i _ => (hs (h i)).1
  intro all
  let candidates (i : I) := univ.filter fun j => r (x i) (y j)
  suffices ∀ t : Finset I, t.card ≤ (t.biUnion candidates).card by
    obtain ⟨f, inj, hf⟩ := (all_card_le_biUnion_card_iff_existsInjective' candidates).mp this
    exact ⟨Equiv.ofBijective f inj.bijective_of_finite, fun i => (mem_filter.mp (hf i)).2⟩
  intro t
  -- Raise the upward closure of t until any deficit reverses the inequality.
  let up (p : P) := ∃ i ∈ t, r (x i) p
  let count (z : I → P) := (univ.filter fun i => up (z i)).card
  have left : t.card ≤ count x :=
    card_le_card fun i hi => mem_filter.mpr ⟨mem_univ _, i, hi, refl _⟩
  have right : (t.biUnion candidates).card = count y := by
    unfold count
    congr 1
    ext j
    simp [candidates, up]
  rw [right]
  by_contra! bad
  have gap : (count y : ℝ) + 1 ≤ count x := by exact_mod_cast (bad.trans_le left)
  let k := |(∑ i, d (y i)) - ∑ i, d (x i)| + 1
  have pos : 0 ≤ k := add_nonneg (abs_nonneg _) zero_le_one
  let s (p : P) := d p + if up p then k else 0
  have hs : Respects r s := by
    intro a b hab
    have mono {a b} (ab : r a b) : up a → up b := by
      rintro ⟨i,hi,ha⟩
      exact ⟨i, hi, trans ha ab⟩
    have inc : (if up a then k else 0) ≤ (if up b then k else 0) := by
      by_cases ha : up a
      · simp [ha, mono hab ha]
      · simp only [ha, ↓reduceIte]
        split <;> simp [pos]
    refine ⟨add_le_add (hd hab).1 inc, fun back => (hd hab).2 ?_⟩
    unfold s at back
    linarith
  have total (z : I → P) : ∑ i, s (z i) = (∑ i, d (z i)) + (count z : ℝ) * k := by
    simp only [s, sum_add_distrib, ← sum_filter, sum_const, nsmul_eq_mul, count]
  have le := all s hs
  rw [total, total] at le
  have big : (∑ i, d (y i)) - ∑ i, d (x i) < k :=
    lt_of_le_of_lt (le_abs_self _) (lt_add_of_pos_right _ zero_lt_one)
  linarith [mul_le_mul_of_nonneg_right gap pos]

/-- If neither side matches, both strict orders are possible by matching_iff.
A positive combination of their scores realizes the tie. -/
theorem unmatched_tie (refl : ∀ a, r a a)
    (trans : ∀ ⦃a b c⦄, r a b → r b c → r a c)
    {d : P → ℝ} (hd : Respects r d)
    (xy : ¬Matches r x y) (yx : ¬Matches r y x) :
    ∃ s : P → ℝ, Respects r s ∧ ∑ i, s (x i) = ∑ i, s (y i) := by
  rw [matching_iff refl trans hd] at xy yx
  push Not at xy yx
  obtain ⟨f,hf,lt⟩ := xy
  obtain ⟨g,hg,gt⟩ := yx
  let u := (∑ i, g (y i)) - ∑ i, g (x i)
  let v := (∑ i, f (x i)) - ∑ i, f (y i)
  have hu : 0 < u := sub_pos.mpr gt
  have hv : 0 < v := sub_pos.mpr lt
  refine ⟨fun p => u * f p + v * g p, ?_, ?_⟩
  · intro a b ab
    have h := mul_le_mul_of_nonneg_left (hg ab).1 hv.le
    refine ⟨add_le_add (mul_le_mul_of_nonneg_left (hf ab).1 hu.le) h, fun back => ?_⟩
    apply (hf ab).2
    apply le_of_mul_le_mul_left _ hu
    linarith
  · simp only [sum_add_distrib, ← mul_sum, u, v]
    ring

end Space

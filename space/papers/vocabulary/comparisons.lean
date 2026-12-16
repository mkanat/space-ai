import Mathlib.Data.Fintype.Card
import Mathlib.Basic.Real.Basic
import Mathlib.Algebra.BigOperators.Ring.Finset
import Mathlib.Logic.Relation
import Mathlib.Tactic.Linarith

/-! The graph and linear parts of the compression bounds. -/
namespace Space.Vocabulary
open Relation Finset
variable {P : Type*}

/-- It suffices to replay each deleted edge as a path in the retained graph.
A tie is entered in both directions. -/
theorem preserves_paths {full kept : P → P → Prop}
    (subset : ∀ x y, kept x y → full x y)
    (replay : ∀ x y, full x y → ReflTransGen kept x y) (x y : P) :
    ReflTransGen full x y ↔ ReflTransGen kept x y := by
  constructor
  · intro h
    induction h with
    | refl => exact .refl
    | tail _ edge ih => exact ih.trans (replay _ _ edge)
  · intro h
    induction h with
    | refl => exact .refl
    | tail _ edge ih => exact ih.tail (subset _ _ edge)

section Count
variable [Fintype P] [DecidableEq P]

/-- Each row can merge at most two previously distinct classes. -/
private theorem color_pairs (rows : List (P × P)) :
    ∃ color : P → P, (∀ e ∈ rows, color e.1 = color e.2) ∧
      Fintype.card P ≤ rows.length + (univ.image color).card := by
  induction rows with
  | nil => exact ⟨id, by simp, by simp⟩
  | cons e rows ih =>
    obtain ⟨f, fits, count⟩ := ih
    let g (x : P) := if f x = f e.1 then f e.2 else f x
    refine ⟨g, ?_, ?_⟩
    · intro edge h
      rcases List.mem_cons.mp h with rfl | mem
      · simp [g]
      · simp only [g, fits edge mem]
    · have subset : univ.image f ⊆ insert (f e.1) (univ.image g) := by
        intro x hx
        obtain ⟨w, hw, rfl⟩ := mem_image.mp hx
        by_cases eq : f w = f e.1
        · exact mem_insert.mpr (.inl eq)
        · exact mem_insert.mpr (.inr (mem_image.mpr ⟨w, hw, ite_eq_right eq⟩))
      have h := (card_le_card subset).trans (card_insert_le _ _)
      rw [List.length_cons]
      omega

/-- Any upper bound on the number of component colors gives a lower bound on rows. -/
theorem decision_bound (rows : List (P × P)) (k : ℕ)
    (bound : ∀ color : P → P, (∀ e ∈ rows, color e.1 = color e.2) →
      (univ.image color).card ≤ k) :
    Fintype.card P ≤ rows.length + k := by
  obtain ⟨f, fits, count⟩ := color_pairs rows
  exact count.trans (Nat.add_le_add_left (bound f fits) _)

end Count

/-- A balanced linear query with fixed weak sign under arbitrary shifts in direction
d must annihilate d. A common offset can depend on the shift. -/
theorem balanced_shift [Fintype P] (c r d : P → ℝ) (balanced : ∑ i, c i = 0)
    (fixed : ∀ t : ℝ, ∃ b : ℝ, 0 ≤ ∑ i, c i * (r i + t * d i + b)) :
    ∑ i, c i * d i = 0 := by
  by_contra ne
  let slope := ∑ i, c i * d i
  let start := ∑ i, c i * r i
  let t := (-1 - start) / slope
  obtain ⟨b, h⟩ := fixed t
  simp only [mul_add, sum_add_distrib, ← sum_mul, balanced, zero_mul, add_zero,
    mul_left_comm _ t, ← mul_sum] at h
  have eq : t * slope = -1 - start := div_mul_cancel₀ _ ne
  change 0 ≤ start + t * slope at h
  linarith

end Space.Vocabulary

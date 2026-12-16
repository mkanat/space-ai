import Mathlib.Data.List.Basic
import Mathlib.Data.Set.Basic

/-! Exact row selection for an arbitrary finite menu of definition forests. -/
namespace Space.Joint
variable {Fact World Plan : Type*}

/-- The world type can depend on the plan through the predicate "allowed".
It incorporates seed separation and any extra decisions fixed for this branch. -/
def drawings (allowed : World → Prop) (holds : World → Fact → Prop)
    (rows : List Fact) : Set World :=
  {w | allowed w ∧ ∀ r ∈ rows, holds w r}

/-- For a subset of the targets, forcing every target is exactly equality of
completion sets. This also preserves every designated open question. -/
theorem same_drawings {allowed : World → Prop} {holds : World → Fact → Prop}
    {rows targets : List Fact} (sub : rows ⊆ targets) :
    drawings allowed holds rows = drawings allowed holds targets ↔
    ∀ w ∈ drawings allowed holds rows, ∀ t ∈ targets, holds w t := by
  constructor
  · intro eq w hw
    rw [eq] at hw
    exact hw.2
  · intro h
    exact Set.Subset.antisymm (fun w hw => ⟨hw.1, h w hw⟩)
      (fun _ hw => ⟨hw.1, fun _ mem => hw.2 _ (sub mem)⟩)

/-- The local deletion test is sufficient: a row may be dropped exactly
when all remaining drawings satisfy it. -/
theorem drop_iff {allowed : World → Prop} {holds : World → Fact → Prop}
    (row : Fact) (rest : List Fact) :
    drawings allowed holds rest = drawings allowed holds (row :: rest) ↔
    ∀ w ∈ drawings allowed holds rest, holds w row := by
  rw [same_drawings (List.subset_cons_of_subset row (List.Subset.refl _))]
  constructor
  · exact fun h w hw => h w hw row List.mem_cons_self
  · intro h w hw r hr
    rcases List.mem_cons.mp hr with rfl | mem
    · exact h w hw
    · exact hw.2 r mem

/-- If each local drawing has a global extension, universal answers agree
under restriction. The same equivalence works for each of the three answers. -/
theorem block_forcing {Local : Type*} (restrict : World → Local)
    (whole : Set World) (part : Set Local) (answer : Local → Prop)
    (sound : ∀ w ∈ whole, restrict w ∈ part)
    (extend : ∀ v ∈ part, ∃ w ∈ whole, restrict w = v) :
    (∀ w ∈ whole, answer (restrict w)) ↔ ∀ v ∈ part, answer v := by
  constructor
  · intro h v hv
    obtain ⟨w, hw, rfl⟩ := extend v hv
    exact h w hw
  · exact fun h w hw => h _ (sound w hw)

section Search
variable (enough : List Fact → Prop) [DecidablePred enough]

/-- Try dropping the next row only when the remaining rows still suffice. -/
def minimize (kept : List Fact) : List Fact → List Fact
  | [] => kept
  | x :: xs =>
    let withRow := minimize (kept ++ [x]) xs
    if enough (kept ++ xs) then
      let without := minimize kept xs
      if without.length ≤ withRow.length then without else withRow
    else withRow

theorem minimize_sound (kept pending : List Fact)
    (h : enough (kept ++ pending)) :
    enough (minimize enough kept pending) ∧
    (minimize enough kept pending).Sublist (kept ++ pending) := by
  induction pending generalizing kept with
  | nil => simpa [minimize] using h
  | cons x xs ih =>
    have incl := ih (kept ++ [x]) (by simpa using h)
    simp only [List.append_assoc, List.singleton_append] at incl
    rw [minimize]
    dsimp only
    split
    next ok =>
      have drop := ih kept ok
      have sub : xs.Sublist (x :: xs) := List.Sublist.cons _ (List.Sublist.refl _)
      split
      · exact ⟨drop.1, drop.2.trans (sub.append_left kept)⟩
      · exact incl
    next => exact incl

/-- Every sufficient subsequence of pending rows costs at least the output length. -/
theorem minimize_optimal
    (mono : ∀ a b : List Fact, a.Sublist b → enough a → enough b)
    (kept : List Fact) {chosen pending : List Fact}
    (sub : chosen.Sublist pending) (ok : enough (kept ++ chosen)) :
    (minimize enough kept pending).length ≤ (kept ++ chosen).length := by
  induction sub generalizing kept with
  | slnil => simp [minimize]
  | cons x sub ih =>
    have canDrop := mono _ _ (sub.append_left kept) ok
    rw [minimize]
    simp only [ite_eq_left canDrop]
    have bound := ih kept ok
    split <;> omega
  | cons_cons x sub ih =>
    have bound := ih (kept ++ [x]) (by simpa using ok)
    simp only [List.append_assoc, List.singleton_append] at bound
    rw [minimize]
    dsimp only
    split
    · split <;> omega
    · exact bound

end Search

/-- Minimize over legal plans after minimizing the number of rows in each plan.
The plan cost includes its forest and the extra facts fixed by its branch. -/
theorem joint_minimum (legal : Plan → Prop) (fits : Plan → List Fact → Prop)
    (price : Plan → ℕ) (rate : ℕ) (best : Plan → List Fact)
    (valid : ∀ p, legal p → fits p (best p))
    (inner : ∀ p, legal p → ∀ rows, fits p rows → (best p).length ≤ rows.length)
    (winner : Plan) (hw : legal winner)
    (outer : ∀ p, legal p → price winner + rate * (best winner).length ≤
      price p + rate * (best p).length) :
    fits winner (best winner) ∧ ∀ p, legal p → ∀ rows, fits p rows →
      price winner + rate * (best winner).length ≤ price p + rate * rows.length :=
  ⟨valid winner hw, fun p hp rows hr => (outer p hp).trans
    (Nat.add_le_add_left (Nat.mul_le_mul_left rate (inner p hp rows hr)) _)⟩

end Space.Joint

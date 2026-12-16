import Mathlib.Data.Nat.Basic

namespace Space.Vocabulary

/-- A prerequisite must finish a round before the sense using it. -/
def Feasible {V : Type*} (edge : V → V → Prop) (time : V → ℕ) :=
  ∀ u v, edge u v → time u < time v

/-- If every positive round has a prerequisite in the preceding round, no
feasible schedule for these dependencies can advance any sense. -/
theorem earliest_rounds {V : Type*} {edge : V → V → Prop} {time : V → ℕ}
    (valid : Feasible edge time)
    (tight : ∀ v, time v = 0 ∨ ∃ u, edge u v ∧ time v = time u + 1) :
    Feasible edge time ∧ ∀ other, Feasible edge other → ∀ v, time v ≤ other v := by
  refine ⟨valid, ?_⟩
  intro other ok v
  induction v using (measure time).wf.induction with
  | h v ih =>
    rcases tight v with zero | ⟨u, e, step⟩
    · rw [zero]; exact Nat.zero_le _
    · have earlier := ih u (valid u v e)
      have later := ok u v e
      omega

end Space.Vocabulary

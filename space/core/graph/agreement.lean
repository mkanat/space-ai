import ReasonSpace.Certificates

noncomputable section
namespace Space
open ReasonSpace.Paper

section Agreement
variable {I : Type*} [Fintype I] {s : Laws I} {p q x y : W I}

/-- A tied member leaves both directions of the other member's answer unchanged. -/
theorem tied_member (ask : Ask q x y) (whole : Ask (pair p q) x y)
    (tie : s.tie p x y) : s.r q x y ↔ s.r (pair p q) x y := by
  refine ⟨fun h => (s.agree tie.1 h whole).1, ?_⟩
  intro h
  by_contra no
  have rev : Ask (pair q p) y x := by rw [pair_comm]; exact whole.rev
  have other : s.r q y x := by simpa [no] using s.total ask
  have strict := (s.agree other tie.2 rev).2 no
  rw [pair_comm] at strict
  exact strict h

/-- When the whole ties or favors X despite P favoring Y, Q must favor X. -/
theorem reverse_agreement (ask : Ask q x y) (whole : s.r (pair p q) x y)
    (member : s.favors p y x) : s.favors q x y := by
  have no : ¬s.r q y x := fun hy =>
    (s.agree member.1 hy (s.domain whole).rev).2 member.2 whole
  exact ⟨by simpa [no] using s.total ask, no⟩

end Agreement

end Space

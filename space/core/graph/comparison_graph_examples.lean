import Mathlib.Analysis.Normed.Affine.AddTorsor
import Mathlib.Tactic.Linarith
import ReasonSpace.Certificates

/-! Consistent records and answers forced in every completion. -/
noncomputable section
namespace Space.MidpointExample
open ReasonSpace.Paper

abbrev A := atom (0 : Fin 3)
abbrev C := atom (1 : Fin 3)
abbrev B := atom (2 : Fin 3)
abbrev M := pair A B
abbrev N := pair A M

private theorem ask_third {t : W (Fin 3)} (valid : Valid t) (hb : 0 < t 2) :
    Ask A C t := by
  refine ⟨atom_valid _, atom_valid _, valid, atom_inj.ne (by decide), ?_, ?_,
    0, 1, 2, ?_⟩
  · intro h
    rw [← h] at hb
    norm_num [A] at hb
  · intro h
    rw [← h] at hb
    norm_num [C] at hb
  · norm_num [A, C, hb]

private theorem ask_half : Ask A C M :=
  ask_third ((atom_valid _).pairing (atom_valid _)) (by norm_num [M, A, B])

private theorem ask_quarter : Ask A N C :=
  (ask_third ((atom_valid _).pairing ask_half.second) (by norm_num [M, N, A, B])).rev

/-- The same drawing witnesses the two records, which are used separately below. -/
theorem consistent : ∃ s : Laws (Fin 3), s.tie A C M ∧ s.tie C A B ∧ s.favors A C B := by
  let p : Fin 3 → ℝ := fun i => i.val
  have inj : Function.Injective p := fun _ _ h => Fin.ext (Nat.cast_injective (R := ℝ) h)
  have rep := converse p inj
  have ca : Ask C A B := ask_atoms (by decide) (by decide) (by decide)
  refine ⟨ofDrawing p inj, (rep.tie ask_half).mpr ?_, (rep.tie ca).mpr ?_,
    (rep.favors ca.turn.rev).mpr ?_⟩
  all_goals norm_num [M, mark_pair, A, B, C, p, Real.dist_eq,
    midpoint_eq_smul_add, smul_eq_mul, invOf_eq_inv]

/-- AC = AB/2 and AB > 0 force AC < AB. -/
theorem half_forces_preference (s : Laws (Fin 3)) (tie : s.tie A C M) :
    s.favors A C B := by
  obtain ⟨V, gr, ip, _, _, p, rep⟩ := s.representation
  have ask : Ask A C B := ask_atoms (by decide) (by decide) (by decide)
  rw [rep.tie ask_half] at tie
  rw [rep.favors ask]
  norm_num [A, B, C, M, mark_pair, dist_left_midpoint] at tie ⊢
  have pos : 0 < dist (p 0) (p 2) := dist_pos.mpr (rep.1.ne (by decide))
  linarith

/-- AC = BC implies AB ≤ 2 AC, hence AB/4 < AC even for a collinear drawing. -/
theorem quarter_forces_preference (s : Laws (Fin 3)) (tie : s.tie C A B) :
    s.favors A N C := by
  obtain ⟨V, gr, ip, _, _, p, rep⟩ := s.representation
  have ask : Ask C A B := ask_atoms (by decide) (by decide) (by decide)
  rw [rep.tie ask] at tie
  rw [rep.favors ask_quarter]
  norm_num [A, B, C, M, N, mark_pair, dist_left_midpoint] at tie ⊢
  have pos : 0 < dist (p 0) (p 1) := dist_pos.mpr (rep.1.ne (by decide))
  linarith [dist_triangle (p 0) (p 1) (p 2), dist_comm (p 0) (p 1)]

end Space.MidpointExample

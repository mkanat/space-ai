import Mathlib.Analysis.Normed.Affine.AddTorsor
import Mathlib.Data.Sym.Sym2
import Mathlib.Logic.Relation
import Mathlib.Tactic.Linarith
import ReasonSpace.Certificates

/-! Consistent records and answers forced in every completion. -/
noncomputable section
namespace Space.AgreementExample
open Relation ReasonSpace.Paper

-- The labels double as coordinates in one witness on the real line.
abbrev B := atom (0 : Fin 4)
abbrev X := atom (1 : Fin 4)
abbrev Y := atom (2 : Fin 4)
abbrev A := atom (3 : Fin 4)
abbrev M := pair A B

def given (s : Laws (Fin 4)) := s.favors A Y X ∧ s.tie M X Y

private theorem permitted : Ask M X Y := by
  refine ⟨(atom_valid _).pairing (atom_valid _), atom_valid _, atom_valid _,
    ?_, ?_, atom_inj.ne (by decide), 3, 1, 2, ?_⟩
  · intro h
    have := congrFun h 3
    norm_num [M, A, B, X] at this
  · intro h
    have := congrFun h 3
    norm_num [M, A, B, Y] at this
  · norm_num [M, A, B, X, Y]

theorem consistent : ∃ s, given s := by
  let p : Fin 4 → ℝ := fun i => i.val
  have inj : Function.Injective p := by
    intro i j h
    exact Fin.ext (Nat.cast_injective (R := ℝ) h)
  have rep := converse p inj
  have ask : Ask A Y X := ask_atoms (by decide) (by decide) (by decide)
  refine ⟨ofDrawing p inj, (rep.favors ask).mpr ?_, (rep.tie permitted).mpr ?_⟩
  all_goals norm_num [M, mark_pair, A, B, X, Y, p, Real.dist_eq,
    midpoint_eq_smul_add, smul_eq_mul, invOf_eq_inv]

/-- If B even weakly favored Y, Agreement would make M strictly favor Y. -/
theorem forced (s : Laws (Fin 4)) (h : given s) : s.favors B X Y := by
  have ask : Ask B X Y := ask_atoms (by decide) (by decide) (by decide)
  have no : ¬s.r B Y X := fun hy =>
    (s.agree h.1.1 hy permitted.rev).2 h.1.2 h.2.1
  exact ⟨by simpa [no] using s.total ask, no⟩

-- All pairs here have disjoint supports and unit scale, so their graph
-- keys are just unordered pairs of participants. The tie adds both edges.
def edge (u v : Sym2 (W (Fin 4))) : Prop :=
  (u = s(A,Y) ∧ v = s(A,X)) ∨ (u = s(M,X) ∧ v = s(M,Y)) ∨
  (u = s(M,Y) ∧ v = s(M,X))

/-- Before reverse Agreement adds BX → BY, neither path can start. -/
theorem no_initial_path :
    ¬ReflTransGen edge s(B,X) s(B,Y) ∧ ¬ReflTransGen edge s(B,Y) s(B,X) := by
  have bm : B ≠ M := by
    intro h
    have := congrFun h 3
    norm_num [M, A, B] at this
  have ba : B ≠ A := atom_inj.ne (by decide)
  have bx : B ≠ X := atom_inj.ne (by decide)
  have by' : B ≠ Y := atom_inj.ne (by decide)
  have xy : X ≠ Y := atom_inj.ne (by decide)
  rw [ReflTransGen.cases_head_iff, ReflTransGen.cases_head_iff (a := s(B,Y))]
  simp [edge, bm, ba, bx, by', xy, xy.symm]

-- Replace the recorded tie by two ties with a shared alternative.
abbrev Z := pair A X

def chain (s : Laws (Fin 4)) := s.favors A Y X ∧ s.tie M X Z ∧ s.tie M Z Y

theorem chain_consistent : ∃ s, chain s := by
  have mz : M ≠ Z := by
    intro h
    have := congrFun h 0
    norm_num [M, Z, A, B, X] at this
  have xz : X ≠ Z := by
    intro h
    have := congrFun h 3
    norm_num [Z, A, X] at this
  have zy : Z ≠ Y := by
    intro h
    have := congrFun h 3
    norm_num [Z, A, X, Y] at this
  have valid : Valid Z := (atom_valid _).pairing (atom_valid _)
  have left : Ask M X Z :=
    ⟨permitted.subject, permitted.first, valid, permitted.px, mz, xz,
      0, 1, 3, by norm_num [M, Z, A, B, X]⟩
  have right : Ask M Z Y :=
    ⟨permitted.subject, valid, permitted.second, mz, permitted.py, zy,
      0, 3, 2, by norm_num [M, Z, A, B, X, Y]⟩
  let p : Fin 4 → ℝ := fun i => i.val
  have inj : Function.Injective p := fun _ _ h => Fin.ext (Nat.cast_injective (R := ℝ) h)
  have rep := converse p inj
  have ask : Ask A Y X := ask_atoms (by decide) (by decide) (by decide)
  refine ⟨ofDrawing p inj, (rep.favors ask).mpr ?_, (rep.tie left).mpr ?_,
    (rep.tie right).mpr ?_⟩
  all_goals norm_num [M, Z, mark_pair, A, B, X, Y, p, Real.dist_eq,
    midpoint_eq_smul_add, smul_eq_mul, invOf_eq_inv]

theorem chain_forces_member (s : Laws (Fin 4)) (h : chain s) : s.favors B X Y :=
  forced s ⟨h.1, s.trans h.2.1.1 h.2.2.1 permitted, s.trans h.2.2.2 h.2.1.2 permitted.rev⟩

end Space.AgreementExample

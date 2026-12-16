import ReasonSpace.Certificates

noncomputable section
namespace Space.Inference
open ReasonSpace.Paper
variable {I : Type*} [Fintype I] {subject first second : W I}

/-- A finite system of quadratic comparisons in at most |I|² real coordinates.
Only distinct Entities must be separated. Collections may coincide. -/
def hasDrawing (record : List (Entry I)) : Prop :=
  ∃ p : I → EuclideanSpace ℝ I,
    (∀ i j, i ≠ j → 0 < quad (Matrix.gram ℝ p) (atom i) (atom j)) ∧
    Fits (bits (Matrix.gram ℝ p)) record

theorem drawing_iff (record : List (Entry I)) :
    hasDrawing record ↔ ∃ s : Laws I, Fits s.r record := by
  rw [certificate]
  constructor
  · rintro ⟨p, sep, facts⟩
    exact ⟨_, Matrix.posSemidef_gram ℝ p, sep, facts⟩
  · rintro ⟨G, pos, sep, facts⟩
    obtain ⟨p, rfl⟩ := ReasonSpace.vectors pos
    exact ⟨p, sep, facts⟩

variable (q : Ask subject first second)

/-- Order the two squared distances in the question's original orientation. -/
def hypothesize : Ordering → Entry I
  | .lt => ⟨subject, first, second, q, true, false, by simp⟩
  | .eq => ⟨subject, first, second, q, true, true, by simp⟩
  | .gt => ⟨subject, first, second, q, false, true, by simp⟩

def answer (s : Laws I) (a b c : W I) : Ordering := by
  classical
  exact if s.r a b c then (if s.r a c b then .eq else .lt) else .gt

private theorem holds_iff (s : Laws I) (a : Ordering) :
    (hypothesize q a).holds s.r ↔ answer s subject first second = a := by
  have total := s.total q
  cases a <;> simp [hypothesize, Entry.holds, answer] <;> split_ifs <;> simp_all

variable (check : List (Entry I) → Bool) (record : List (Entry I))

/-- Evaluate all three extensions against the same record. -/
def possibleAnswers : Finset Ordering :=
  ({.lt, .eq, .gt} : Finset Ordering).filter fun a =>
    check (hypothesize q a :: record) = true

variable (exactCheck : ∀ l, check l = true ↔ hasDrawing l)
include exactCheck

theorem possible_iff (a : Ordering) :
    a ∈ possibleAnswers q check record ↔
      ∃ s : Laws I, Fits s.r record ∧ answer s subject first second = a := by
  have mem : a ∈ ({.lt, .eq, .gt} : Finset Ordering) := by cases a <;> simp
  rw [possibleAnswers, Finset.mem_filter, and_iff_right mem, exactCheck, drawing_iff]
  apply exists_congr
  intro s
  rw [← holds_iff q s a]
  simp [Fits, and_comm]

/-- A singleton means exactly that the record has a completion and that every
completion gives the same answer. The empty set flags inconsistent premises. -/
theorem forced_iff (a : Ordering) :
    possibleAnswers q check record = {a} ↔
      (∃ s : Laws I, Fits s.r record) ∧
      ∀ s : Laws I, Fits s.r record → answer s subject first second = a := by
  have possible := possible_iff q check record exactCheck
  rw [Finset.eq_singleton_iff_unique_mem]
  constructor
  · rintro ⟨mem, unique⟩
    obtain ⟨s, fits, _⟩ := (possible a).mp mem
    exact ⟨⟨s, fits⟩, fun t ht => unique _ ((possible _).mpr ⟨t, ht, rfl⟩)⟩
  · rintro ⟨⟨s, fits⟩, all⟩
    refine ⟨(possible a).mpr ⟨s, fits, all s fits⟩, ?_⟩
    intro b mem
    obtain ⟨t, ht, rfl⟩ := (possible b).mp mem
    exact all t ht

end Space.Inference

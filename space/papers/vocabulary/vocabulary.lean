import Mathlib.Data.Fintype.Card
import Mathlib.Logic.Relation

/-! Two finite selection problems in vocabulary compression. -/
namespace Space.Vocabulary
open Relation

section Definitions
variable {V : Type*}

/-- A recipe names all prerequisites of one way to obtain a sense. -/
abbrev Recipes (V : Type*) := V → Set (Set V)

/-- Only finite derivations from seeds count. -/
inductive Built (recipes : Recipes V) (seeds : Set V) : V → Prop
  | seed {v} (h : v ∈ seeds) : Built recipes seeds v
  | step {v deps} (h : deps ∈ recipes v)
      (inputs : ∀ w ∈ deps, Built recipes seeds w) : Built recipes seeds v

def Blocked (recipes : Recipes V) (s : Set V) : Prop :=
  s.Nonempty ∧ ∀ v ∈ s, ∀ deps ∈ recipes v, ∃ w ∈ deps, w ∈ s

/-- Each seed set that fails leaves a specific missed constraint, its unbuilt senses. -/
theorem builds_iff_hits (recipes : Recipes V) (seeds : Set V) :
    (∀ v, Built recipes seeds v) ↔
    ∀ s, Blocked recipes s → ∃ v ∈ s, v ∈ seeds := by
  constructor
  · rintro all s ⟨⟨v, hv⟩, blocked⟩
    have built := all v
    induction built with
    | seed h => exact ⟨_, hv, h⟩
    | step h _ ih =>
      obtain ⟨w, hw, mem⟩ := blocked _ hv _ h
      exact ih w hw mem
  · intro hits v
    by_contra missing
    have blocked : Blocked recipes {x | ¬ Built recipes seeds x} := by
      refine ⟨⟨v, missing⟩, ?_⟩
      intro x hx deps recipe
      by_contra! none
      exact hx (.step recipe (fun w hw => by
        by_contra no
        exact none w hw no))
    obtain ⟨_, no, seed⟩ := hits _ blocked
    exact no (.seed seed)

/-- Orient edges from a prerequisite to the sense using it. Seeds need no inputs. -/
def requires (deps : V → Set V) (seeds : Set V) (x y : V) : Prop :=
  y ∉ seeds ∧ x ∈ deps y

/-- With one recipe per sense, removing incoming edges to seeds must break every cycle.
A missing definition can be represented by a recipe requiring the sense itself. -/
theorem builds_iff_acyclic [Finite V] (deps : V → Set V) (seeds : Set V) :
    (∀ v, Built (fun x => {deps x}) seeds v) ↔
    ∀ v, ¬ TransGen (requires deps seeds) v v := by
  constructor
  · intro all v
    have built := all v
    induction built with
    | seed h =>
      intro cycle
      obtain ⟨_, _, edge⟩ := TransGen.tail'_iff.mp cycle
      exact edge.1 h
    | step h _ ih =>
      intro cycle
      obtain ⟨w, path, edge⟩ := TransGen.tail'_iff.mp cycle
      exact ih w ((Set.mem_singleton_iff.mp h).symm ▸ edge.2) (.head' edge path)
  · intro acyclic v
    let reach := TransGen (requires deps seeds)
    have : Std.Irrefl reach := ⟨acyclic⟩
    induction v using (Finite.wellFounded_of_trans_of_irrefl reach).induction with
    | h v ih =>
      by_cases h : v ∈ seeds
      · exact .seed h
      · exact .step (Set.mem_singleton _) fun w hw => ih w (.single ⟨h, hw⟩)

end Definitions

section Decisions
variable {World Fact : Type*}

/-- Facts all come from a common witness. Good worlds give all target answers. -/
def Sufficient (holds : World → Fact → Prop) (good : World → Prop) (chosen : Set Fact) :=
  ∀ world, (∀ f ∈ chosen, holds world f) → good world

theorem sufficient_iff_hits (holds : World → Fact → Prop) (good : World → Prop)
    (chosen : Set Fact) :
    Sufficient holds good chosen ↔
    ∀ world, ¬ good world → ∃ f ∈ chosen, ¬ holds world f := by
  constructor
  · intro enough world bad
    by_contra! none
    exact bad (enough world none)
  · intro hits world fits
    by_contra bad
    obtain ⟨f, mem, no⟩ := hits world bad
    exact no (fits f mem)

/-- A cheapest solution for sampled counterexamples is globally cheapest as soon
as the full sufficiency check succeeds. -/
theorem optimal_of_sample {holds : World → Fact → Prop} {good : World → Prop}
    (cost : Set Fact → ℕ) (sample : Set World) (bad : ∀ w ∈ sample, ¬ good w)
    {chosen : Set Fact} (enough : Sufficient holds good chosen)
    (lower : ∀ s, (∀ w ∈ sample, ∃ f ∈ s, ¬ holds w f) → cost chosen ≤ cost s) :
    Sufficient holds good chosen ∧
    ∀ s, Sufficient holds good s → cost chosen ≤ cost s :=
  ⟨enough, fun s hs => lower s fun w hw =>
    (sufficient_iff_hits holds good s).mp hs w (bad w hw)⟩

end Decisions
end Space.Vocabulary

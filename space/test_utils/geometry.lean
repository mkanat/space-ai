import ReasonSpace.Certificates

/-! Algebra underlying the finite Euclidean comparison test (§§29 and 30). -/
noncomputable section
namespace Space
open scoped RealInnerProductSpace

/-- A common shift of every squared separation cancels from a comparison
whose coefficients sum to zero. -/
theorem balanced {P : Type*} [Fintype P] (c d : P → ℝ) (k : ℝ)
    (h : ∑ i, c i = 0) :
    ∑ i, c i * (k + d i) = ∑ i, c i * d i := by
  simp only [mul_add, Finset.sum_add_distrib, ← Finset.sum_mul, h, zero_mul, zero_add]

/-- Realize arbitrary symmetric scores as squared distances plus one common
constant. Use an axis for each ordered pair, shared by its two endpoints,
and a private axis per Entity to equalize the norms (§30). -/
theorem shifted {I : Type*} [Fintype I] (d : I → I → ℝ) (sym : ∀ i j, d i j = d j i) :
    ∃ (p : I → EuclideanSpace ℝ (I ⊕ (I × I))) (k : ℝ), Function.Injective p ∧
      ∀ i j, i ≠ j → dist (p i) (p j) ^ 2 = k + d i j := by
  classical
  let cap := ∑ e : I × I, |d e.1 e.2|
  have bound (i j : I) : d i j ≤ cap :=
    (le_abs_self _).trans (Finset.single_le_sum
      (f := fun e : I × I => |d e.1 e.2|) (fun _ _ => abs_nonneg _)
      (Finset.mem_univ (i,j)))
  let w (e : I × I) := Real.sqrt ((cap - d e.1 e.2) / 4)
  let edge (i : I) (e : I × I) := if i = e.1 ∨ i = e.2 then w e else 0
  let C := 1 + ∑ e, w e ^ 2
  let rest (i : I) := C - ∑ e, edge i e ^ 2
  have pos (i : I) : 0 < rest i := by
    have h : ∑ e, edge i e ^ 2 ≤ ∑ e, w e ^ 2 := by
      apply Finset.sum_le_sum
      intro e _
      unfold edge
      split <;> simp [sq_nonneg]
    exact sub_pos.mpr (lt_of_le_of_lt h (lt_add_of_pos_left _ zero_lt_one))
  let p (i : I) : EuclideanSpace ℝ (I ⊕ I × I) :=
    WithLp.toLp 2 (Sum.elim (fun j => if i = j then Real.sqrt (rest i) else 0) (edge i))
  have coord (i j : I) : p i (.inl j) = if i = j then Real.sqrt (rest i) else 0 := rfl
  have dot (i j : I) : ⟪p i,p j⟫ =
      (∑ a, p i (.inl a) * p j (.inl a)) + ∑ e, edge i e * edge j e := by
    rw [PiLp.inner_apply, Fintype.sum_sum_type]
    simp only [Real.inner_apply, p, Sum.elim_inl, Sum.elim_inr]
  have norm (i : I) : ‖p i‖ ^ 2 = C := by
    rw [← real_inner_self_eq_norm_sq, dot]
    have a (u : I) : p i (.inl u) * p i (.inl u) = if i = u then rest i else 0 := by
      rw [coord, ← sq]
      split <;> simp [Real.sq_sqrt (pos i).le]
    simp only [a, Finset.sum_ite_eq, Finset.mem_univ, ite_true, ← sq, rest, sub_add_cancel]
  refine ⟨p, 2*C - cap, ?_, ?_⟩
  · intro i j h
    by_contra ne
    have e := congrArg (fun v : EuclideanSpace ℝ (I ⊕ I × I) => v (.inl j)) h
    simp only [coord, ite_eq_right ne, ite_true] at e
    exact (Real.sqrt_pos.2 (pos j)).ne' e.symm
  intro i j ne
  have cross : ⟪p i, p j⟫ = 2 * w (i,j) ^ 2 := by
    rw [dot]
    have a (u : I) : p i (.inl u) * p j (.inl u) = 0 := by
      by_cases eq : i = u
      · subst u; simp [coord, Ne.symm ne]
      · simp [coord, eq]
    have b (e : I × I) : edge i e * edge j e =
        (if e = (i,j) then w e ^ 2 else 0) + (if e = (j,i) then w e ^ 2 else 0) := by
      obtain ⟨x,y⟩ := e
      simp only [edge, Prod.mk.injEq, sq]
      split_ifs <;> grind
    simp only [a, b, Finset.sum_const_zero, zero_add, Finset.sum_add_distrib]
    simp [w, sym j i, two_mul]
  rw [dist_eq_norm, norm_sub_sq_real, norm, norm, cross]
  have e : w (i,j) ^ 2 = (cap - d i j) / 4 :=
    Real.sq_sqrt (div_nonneg (sub_nonneg.mpr (bound i j)) (by norm_num))
  rw [e]
  ring

end Space

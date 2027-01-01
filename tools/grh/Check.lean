import GRH

/-! Downstream examples stated directly in Mathlib's language. -/

example : RiemannHypothesis := riemannHypothesis

example (N : ℕ) [NeZero N] (χ : DirichletCharacter ℂ N) (s : ℂ)
    (h₀ : 0 < s.re) (h₁ : s.re < 1)
    (hz : DirichletCharacter.LFunction χ s = 0) : s.re = 1 / 2 :=
  LFunction_eq_zero_re N χ s h₀ h₁ hz

#print axioms riemannHypothesis
#print axioms riemannZeta_eq_zero_re
#print axioms LFunction_ne_zero_of_half_lt_re
#print axioms LFunction_eq_zero_re
#print axioms LFunction_eq_zero_re_of_isPrimitive

import TotientAsymptotic

#check OAI.TotientAsymptotic.totient_asymptotic_formula
#print axioms OAI.TotientAsymptotic.totient_asymptotic_formula

#check OAI.TotientAsymptotic.weighted_totient_asymptotic
#print axioms OAI.TotientAsymptotic.weighted_totient_asymptotic

#check OAI.TotientAsymptotic.weighted_totient_one_two
#print axioms OAI.TotientAsymptotic.weighted_totient_one_two

#check OAI.TotientAsymptotic.coefficient_nonnegative
#print axioms OAI.TotientAsymptotic.coefficient_nonnegative

#check OAI.TotientAsymptotic.companion_zero_case
#print axioms OAI.TotientAsymptotic.companion_zero_case

example (k : ℕ) (hk : k ∈ ({1, 2} : Finset ℕ)) :
    ∃ c : ℝ, 0 < c ∧
      ∀ s ∈ Set.Ico (0 : ℝ) 1, c ≤ OAI.TotientAsymptotic.A (OAI.TotientAsymptotic.fk k) s :=
  OAI.TotientAsymptotic.weighted_totient_one_two k hk

example (k : ℕ) (hk : 0 < k)
    (hno : ¬ ∃ d : ℕ, OAI.TotientAsymptotic.IsTotient d ∧ k * d < OAI.TotientAsymptotic.ell d) :
    (∀ x : ℝ, 0 < x → OAI.TotientAsymptotic.N k x = 0) ∧
    (∀ s ∈ Set.Ico (0 : ℝ) 1,
      OAI.TotientAsymptotic.A (OAI.TotientAsymptotic.fk k) s = 0) :=
  OAI.TotientAsymptotic.companion_zero_case k hk hno

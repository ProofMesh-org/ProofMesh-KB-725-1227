import ZeroFree

#check OAI.riemannZeta_ne_zero_of_seven_eighths_lt_re
#print axioms OAI.riemannZeta_ne_zero_of_seven_eighths_lt_re

#check OAI.DirichletCharacter.LFunction_ne_zero_of_seven_eighths_lt_re
#print axioms OAI.DirichletCharacter.LFunction_ne_zero_of_seven_eighths_lt_re

#check OAI.SevenEighths.HeckeFamily.LFunction_ne_zero_of_seven_eighths_lt_re
#print axioms OAI.SevenEighths.HeckeFamily.LFunction_ne_zero_of_seven_eighths_lt_re

#check OAI.SiegelZeros.WeightedTorusJets.exists_absolute_real_zero_gap
#print axioms OAI.SiegelZeros.WeightedTorusJets.exists_absolute_real_zero_gap

#check OAI.SiegelZeros.WeightedTorusJets.dirichletRealZeroBound_proof
#print axioms OAI.SiegelZeros.WeightedTorusJets.dirichletRealZeroBound_proof

example {s : ℂ} (hs : (7 / 8 : ℝ) < s.re) : riemannZeta s ≠ 0 :=
  OAI.riemannZeta_ne_zero_of_seven_eighths_lt_re hs

example {q : ℕ} [NeZero q] (χ : DirichletCharacter ℂ q) {s : ℂ}
    (hs : (7 / 8 : ℝ) < s.re) (hpole : ¬ (χ = 1 ∧ s = 1)) :
    χ.LFunction s ≠ 0 :=
  OAI.DirichletCharacter.LFunction_ne_zero_of_seven_eighths_lt_re χ hs hpole

open OAI.SevenEighths.HeckeFamily in
example (χ : Character) {s : ℂ} (hs : (7 / 8 : ℝ) < s.re)
    (hpole : ¬ (χ.residue = 1 ∧ s = 1)) : LFunction χ s ≠ 0 :=
  LFunction_ne_zero_of_seven_eighths_lt_re χ hs hpole

example :
    ∃ c : ℝ, 0 < c ∧
      ∀ (q : ℕ) [NeZero q], 3 ≤ q →
        ∀ χ : DirichletCharacter ℂ q,
          χ.IsPrimitive → χ ≠ 1 → (∀ a : ZMod q, (χ a).im = 0) →
            ∀ β : ℝ, 0 < β → β < 1 → χ.LFunction (β : ℂ) = 0 →
              c ≤ (1 - β) * Real.log (q : ℝ) :=
  OAI.SiegelZeros.WeightedTorusJets.exists_absolute_real_zero_gap

example :
    ∃ c : ℝ, 0 < c ∧
      ∀ (q : ℕ) [NeZero q], 3 ≤ q →
        ∀ χ : DirichletCharacter ℂ q,
          χ.IsPrimitive → χ ≠ 1 → (∀ a : ZMod q, (χ a).im = 0) →
            ∀ β : ℝ,
              (0 < β ∧ β < 1 ∧ DirichletCharacter.LFunction χ (β : ℂ) = 0) →
                c ≤ (1 - β) * Real.log (q : ℝ) :=
  OAI.SiegelZeros.WeightedTorusJets.dirichletRealZeroBound_proof

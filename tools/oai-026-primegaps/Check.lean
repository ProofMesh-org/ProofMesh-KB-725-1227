import PrimeGaps

#check OAI.Problem344.large_gaps_and_ratio_density
#print axioms OAI.Problem344.large_gaps_and_ratio_density

example (C : ℝ) (hC : 0 < C) :
    ∃ c : ℝ, 0 < c ∧ ∃ N₀ : ℕ, ∀ N : ℕ, N₀ ≤ N →
      c * (N : ℝ) ≤
        ((OAI.LargePrimeGaps.largeGapIndices C N).card : ℝ) :=
  OAI.Problem344.large_gaps_and_ratio_density.1 C hC

example :
    0 < OAI.Problem344.lowerAsymptoticDensity
      OAI.Problem344.ratioIncreaseIndices :=
  OAI.Problem344.large_gaps_and_ratio_density.2

example {n : ℕ} (hn : n ∈ OAI.Problem344.ratioIncreaseIndices) :
    1 ≤ n ∧
      (OAI.Problem344.primeAt n : ℝ) / (n : ℝ) <
        (OAI.Problem344.primeAt (n + 1) : ℝ) / ((n + 1 : ℕ) : ℝ) :=
  hn

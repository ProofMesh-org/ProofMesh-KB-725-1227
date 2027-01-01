import VanDerWaerden

example :
    ∃ K : ℕ, ∀ k ≥ K, ∀ r ≥ 2,
      (k : ℝ) ^ ((1 / 100000 : ℝ) * k * (Nat.log 2 r : ℝ)) <
        (OAI.QuantitativeVanDerWaerden.W r k : ℝ) :=
  OAI.QuantitativeVanDerWaerden.uniform_lower_bound

example :
    ∃ K : ℕ, ∀ k ≥ K,
      (k : ℝ) ^ ((1 / 100000 : ℝ) * k) <
        (OAI.QuantitativeVanDerWaerden.W 2 k : ℝ) := by
  obtain ⟨K, hK⟩ := OAI.QuantitativeVanDerWaerden.uniform_lower_bound
  refine ⟨K, ?_⟩
  intro k hk
  have h := hK k hk 2 le_rfl
  have hlog : Nat.log 2 (2 : ℕ) = 1 := by norm_num
  simpa [hlog] using h

#check OAI.QuantitativeVanDerWaerden.uniform_lower_bound
#print axioms OAI.QuantitativeVanDerWaerden.uniform_lower_bound

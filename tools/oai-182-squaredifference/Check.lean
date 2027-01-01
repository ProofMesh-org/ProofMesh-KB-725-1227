import SquareDifference

#check OAI.SquareDifference.power_saving
#print axioms OAI.SquareDifference.power_saving

example :
    ∃ c C : ℝ, 0 < c ∧ ∀ N : ℕ, 1 ≤ N → ∀ A : Finset ℤ,
      A ⊆ Finset.Icc 1 (N : ℤ) → OAI.SquareDifference.IsSquareDifferenceFree A →
        (A.card : ℝ) ≤ C * (N : ℝ) ^ (1 - c) :=
  OAI.SquareDifference.power_saving

theorem power_saving_at_fixed_N (N : ℕ) (hN : 1 ≤ N) (A : Finset ℤ)
    (hA : A ⊆ Finset.Icc 1 (N : ℤ))
    (hfree : OAI.SquareDifference.IsSquareDifferenceFree A) :
    ∃ c C : ℝ, 0 < c ∧ (A.card : ℝ) ≤ C * (N : ℝ) ^ (1 - c) := by
  obtain ⟨c, C, hc, hbound⟩ := OAI.SquareDifference.power_saving
  exact ⟨c, C, hc, hbound N hN A hA hfree⟩

#print axioms power_saving_at_fixed_N

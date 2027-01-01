import OAI.NumberTheory.Jacobsthal.Main
import OAI.NumberTheory.Ostmann.FiniteCRT

#print axioms OAI.Erdos970.Erdos970Final.erdos_970_quadratic
#print axioms OAI.Ostmann.shifted_difference_coprime

example :
    ∃ C : ℝ, 0 < C ∧ ∀ k : ℕ, 0 < k →
      ∃ m : ℕ, (m : ℝ) ≤ C * (k : ℝ) ^ 2 ∧
        ∀ n : ℕ, 0 < n → n.primeFactors.card ≤ k →
          ∀ a : ℤ, ∃ i : ℕ, i < m ∧ (a + i).natAbs.Coprime n := by
  obtain ⟨C, hC, hbound⟩ := OAI.Erdos970.Erdos970Final.erdos_970_quadratic
  refine ⟨C, hC, ?_⟩
  intro k hk
  obtain ⟨m, hsize, hcoprime⟩ := hbound k hk
  exact ⟨m, hcoprime, hsize⟩

example {q a b : ℕ} (hq : q.Prime) (ha : a < q) (hb : b < q) (hab : a ≠ b) :
    (q + a - b).Coprime q :=
  OAI.Ostmann.shifted_difference_coprime hq ha hb hab

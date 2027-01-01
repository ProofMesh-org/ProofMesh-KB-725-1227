import Jacobsthal

#check OAI.Erdos970.Erdos970Final.erdos_970_quadratic
#print axioms OAI.Erdos970.Erdos970Final.erdos_970_quadratic

#check OAI.Erdos970.Erdos970Final.erdos_970_iterated_log
#print axioms OAI.Erdos970.Erdos970Final.erdos_970_iterated_log

/- Each expanded type keeps one absolute C outside the k quantifier. For every
positive modulus with at most k distinct prime factors and every signed start,
it exhibits a coprime integer among the first m forward offsets. -/
example :
    ∃ C : ℝ, 0 < C ∧ ∀ k : ℕ, 0 < k →
      ∃ m : ℕ, (m : ℝ) ≤ C * (k : ℝ) ^ 2 ∧
        ∀ n : ℕ, 0 < n → n.primeFactors.card ≤ k →
          ∀ a : ℤ, ∃ i : ℕ, i < m ∧ (a + i).natAbs.Coprime n := by
  obtain ⟨C, hC, hForall⟩ := OAI.Erdos970.Erdos970Final.erdos_970_quadratic
  refine ⟨C, hC, ?_⟩
  intro k hk
  obtain ⟨m, hBound, hSize⟩ := hForall k hk
  refine ⟨m, hSize, ?_⟩
  intro n hn hcard a
  exact hBound n hn hcard a

example :
    ∃ C : ℝ, 0 < C ∧ ∀ k : ℕ, 0 < k →
      ∃ m : ℕ,
        (m : ℝ) ≤
          C * (k : ℝ) ^ 2 / (Real.log (Real.log (3 * (k : ℝ)))) ^ 2 ∧
        ∀ n : ℕ, 0 < n → n.primeFactors.card ≤ k →
          ∀ a : ℤ, ∃ i : ℕ, i < m ∧ (a + i).natAbs.Coprime n := by
  obtain ⟨C, hC, hForall⟩ := OAI.Erdos970.Erdos970Final.erdos_970_iterated_log
  refine ⟨C, hC, ?_⟩
  intro k hk
  obtain ⟨m, hBound, hSize⟩ := hForall k hk
  refine ⟨m, hSize, ?_⟩
  intro n hn hcard a
  exact hBound n hn hcard a

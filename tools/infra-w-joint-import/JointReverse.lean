import OAI.NumberTheory.Ostmann.Main
import OAI.NumberTheory.Jacobsthal.Main

open scoped Pointwise symmDiff

#print axioms OAI.Erdos970.Erdos970Final.erdos_970_quadratic
#print axioms OAI.Ostmann.main

example :
    ∃ C : ℝ, 0 < C ∧ ∀ k : ℕ, 0 < k →
      ∃ m : ℕ, (m : ℝ) ≤ C * (k : ℝ) ^ 2 ∧
        ∀ n : ℕ, 0 < n → n.primeFactors.card ≤ k →
          ∀ a : ℤ, ∃ i : ℕ, i < m ∧ (a + i).natAbs.Coprime n := by
  obtain ⟨C, hC, hbound⟩ := OAI.Erdos970.Erdos970Final.erdos_970_quadratic
  refine ⟨C, hC, ?_⟩
  intro k hk
  obtain ⟨m, hsize, hcoprime⟩ := hbound k hk
  exact ⟨m, hsize, hcoprime⟩

example (A B : Set ℕ) (hA : A.Nontrivial) (hB : B.Nontrivial) :
    Set.Infinite ((A + B) ∆ {n : ℕ | Nat.Prime n}) :=
  OAI.Ostmann.main A B hA hB

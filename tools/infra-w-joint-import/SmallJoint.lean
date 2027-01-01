import OAI.NumberTheory.Jacobsthal.Conclusions.JacobsthalFinite
import OAI.NumberTheory.Ostmann.FiniteCRT

#print axioms OAI.Erdos970.NumberTheoryLean.JacobsthalFinite.exists_offset_one
#print axioms OAI.Ostmann.shifted_difference_coprime

example (M : ℕ) (hM : 0 < M) (a : ℤ) :
    ∃ r : ℕ, r < M ∧ (M : ℤ) ∣ a + r - 1 :=
  OAI.Erdos970.NumberTheoryLean.JacobsthalFinite.exists_offset_one M hM a

example {q a b : ℕ} (hq : q.Prime) (ha : a < q) (hb : b < q) (hab : a ≠ b) :
    (q + a - b).Coprime q :=
  OAI.Ostmann.shifted_difference_coprime hq ha hb hab

import OAI.NumberTheory.Ostmann.FiniteCRT

#print axioms OAI.Ostmann.shifted_difference_coprime

example {q a b : ℕ} (hq : q.Prime) (ha : a < q) (hb : b < q) (hab : a ≠ b) :
    (q + a - b).Coprime q :=
  OAI.Ostmann.shifted_difference_coprime hq ha hb hab

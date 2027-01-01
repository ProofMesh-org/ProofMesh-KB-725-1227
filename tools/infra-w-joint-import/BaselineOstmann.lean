import OAI.NumberTheory.Ostmann.Main

open scoped Pointwise symmDiff

#print axioms OAI.Ostmann.main

example (A B : Set ℕ) (hA : A.Nontrivial) (hB : B.Nontrivial) :
    Set.Infinite ((A + B) ∆ {n : ℕ | Nat.Prime n}) :=
  OAI.Ostmann.main A B hA hB

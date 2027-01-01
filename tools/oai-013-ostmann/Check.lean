import Ostmann

open scoped Pointwise symmDiff

#check OAI.Ostmann.inverseGoldbach
#print axioms OAI.Ostmann.inverseGoldbach

#check OAI.Ostmann.twoInfiniteSummandsImpossible
#print axioms OAI.Ostmann.twoInfiniteSummandsImpossible

#check OAI.Ostmann.main
#print axioms OAI.Ostmann.main

example (A B : Set ℕ) (hA : A.Nontrivial) (hB : B.Nontrivial) :
    Set.Infinite ((A + B) ∆ {n : ℕ | Nat.Prime n}) :=
  OAI.Ostmann.inverseGoldbach A B hA hB

example (A B : Set ℕ) (hA : A.Infinite) (hB : B.Infinite) :
    ¬ ∃ N : ℕ, ∀ n : ℕ, N ≤ n → (n ∈ A + B ↔ n.Prime) :=
  OAI.Ostmann.twoInfiniteSummandsImpossible A B hA hB

example (A B : Set ℕ) (hA : A.Nontrivial) (hB : B.Nontrivial) :
    Set.Infinite ((A + B) ∆ {n : ℕ | Nat.Prime n}) :=
  OAI.Ostmann.main A B hA hB

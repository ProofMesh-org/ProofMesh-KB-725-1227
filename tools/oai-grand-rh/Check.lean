import GrandRH

open OAI.NumberTheory.Langlands.Challenges

-- Specialize the standard L-function part of the upstream theorem.
example (F : Type) [Field F] [NumberField F] :
    ∃ (C : Completions F) (A : ∀ n, Atlas C n),
      (∀ n, n ≠ 0 → (A n).Sound ∧ ∃ π, (A n).Cusp π) ∧
      (∀ n, n ≠ 0 → ∀ π S α, (A n).Cusp π → (A n).SatakeAway π S α → IncompleteRH S α) := by
  obtain ⟨C, A, sound, _, standard, _⟩ := grandRiemannHypothesis F
  exact ⟨C, A, sound, standard⟩

#print axioms OAI.NumberTheory.Langlands.Challenges.grandRiemannHypothesis
#print axioms OAI.NumberTheory.Langlands.Challenges.generalizedRamanujan
#print axioms OAI.NumberTheory.Langlands.HeckeLFunctions.HeckeFront.heckeRiemannHypothesis

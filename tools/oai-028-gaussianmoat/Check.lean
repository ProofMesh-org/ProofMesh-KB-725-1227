import GaussianMoat

#check OAI.GaussianMoat.fullMain
#print axioms OAI.GaussianMoat.fullMain

example : OAI.GaussianMoat.MainEndpoint ∧ OAI.GaussianMoat.UniformEndpoint :=
  OAI.GaussianMoat.fullMain

example (D : ℝ) :
    ∃ B : ℕ,
      (∀ p : OAI.GaussianMoat.PrimeVertex,
        (OAI.GaussianMoat.component D p).Finite ∧
          (OAI.GaussianMoat.component D p).ncard ≤ B) ∧
      (∀ (n : ℕ) (z : Fin n → GaussianInt),
        (∀ i, Irreducible (z i)) → Function.Injective z →
        (∀ i j : Fin n, j.val = i.val + 1 →
          dist (z j : ℂ) (z i : ℂ) ≤ D) →
        n ≤ B) :=
  OAI.GaussianMoat.fullMain.2 D

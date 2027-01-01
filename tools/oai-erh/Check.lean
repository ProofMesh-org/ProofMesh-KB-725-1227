import ERH

open OAI.NumberTheory

example : RiemannHypothesis := ExtendedRiemannHypothesis.riemannHypothesis

example (q : ℕ) [NeZero q] (χ : DirichletCharacter ℂ q) (hp : χ.IsPrimitive)
    (s : ℂ) (hz : χ.LFunction s = 0) (hnt : s ∉ Int.cast '' GRH.trivialZeros χ) :
    s.re = 1 / 2 :=
  GRH.generalized_riemann_hypothesis q χ hp s hz hnt

example (K : Type*) [Field K] [NumberField K] (Z : ℂ → ℂ)
    (hZ : ERH.IsDedekindZeta K Z) (s : ℂ) (h0 : 0 < s.re) (h1 : s.re < 1)
    (hz : Z s = 0) : s.re = 1 / 2 :=
  ERH.extended_riemann_hypothesis K Z hZ s h0 h1 hz

#print axioms OAI.NumberTheory.ExtendedRiemannHypothesis.riemannHypothesis
#print axioms OAI.NumberTheory.GRH.generalized_riemann_hypothesis
#print axioms OAI.NumberTheory.ERH.extended_riemann_hypothesis
#print axioms OAI.NumberTheory.ExtendedRiemannHypothesis.exists_heckeLFunction
#print axioms OAI.NumberTheory.ExtendedRiemannHypothesis.exists_artinLFunction

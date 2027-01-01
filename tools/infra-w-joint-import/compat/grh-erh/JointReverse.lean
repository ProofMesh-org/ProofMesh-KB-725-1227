import ERH
import GRH

#print axioms riemannHypothesis
#print axioms OAI.NumberTheory.ERH.extended_riemann_hypothesis

example : RiemannHypothesis := riemannHypothesis

example (K : Type*) [Field K] [NumberField K] (Z : ℂ → ℂ)
    (hZ : OAI.NumberTheory.ERH.IsDedekindZeta K Z) (s : ℂ)
    (h0 : 0 < s.re) (h1 : s.re < 1) (hz : Z s = 0) : s.re = 1 / 2 :=
  OAI.NumberTheory.ERH.extended_riemann_hypothesis K Z hZ s h0 h1 hz

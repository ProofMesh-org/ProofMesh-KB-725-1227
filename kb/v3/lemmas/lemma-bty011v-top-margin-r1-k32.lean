namespace Formal

def topQuarter (u g1 g2 g3 e : Int) : Int := u + 2 * (g2 - g1 - g3) + 4 * e

theorem TopMargin : (∀ u g1 g2 g3 e d k : Int, 0 ≤ g1 + g3 → e ≤ d → 4 * k ≤ Formal.topQuarter u g1 g2 g3 e → 2 * (g1 + g3) + (4 * k - u - 4 * d) ≤ 2 * g2 ∧ (u + 4 * d < 4 * k → 0 < g2)) := by
  intro u g1 g2 g3 e d k h1 h2 h3
  simp only [topQuarter] at *
  omega
example : (∀ u g1 g2 g3 e d k : Int, 0 ≤ g1 + g3 → e ≤ d → 4 * k ≤ Formal.topQuarter u g1 g2 g3 e → 2 * (g1 + g3) + (4 * k - u - 4 * d) ≤ 2 * g2 ∧ (u + 4 * d < 4 * k → 0 < g2)) := TopMargin

end Formal
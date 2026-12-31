namespace Formal

def modGap (N n p q : Int) : Int := p*(N-q)*(N-n)^2 - q*(N-p)*n^2

theorem GapFactor : (∀ N n p q : Int, Formal.modGap N n p q = N * (p*(N-n)^2 - q*n^2 + (2*n-N)*p*q)) := by
  intro N n p q
  simp only [modGap]
  grind
example : (∀ N n p q : Int, Formal.modGap N n p q = N * (p*(N-n)^2 - q*n^2 + (2*n-N)*p*q)) := GapFactor

end Formal
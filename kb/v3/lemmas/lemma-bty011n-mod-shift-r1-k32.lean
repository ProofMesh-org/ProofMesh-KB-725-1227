namespace Formal

def modGap (N n p q : Int) : Int := p*(N-q)*(N-n)^2 - q*(N-p)*n^2

theorem GapShift : (∀ N n s : Int, Formal.modGap N n (n+s) (N-n+s) = N * (2*n-N) * s^2) := by
  intro N n s
  simp only [modGap]
  grind
example : (∀ N n s : Int, Formal.modGap N n (n+s) (N-n+s) = N * (2*n-N) * s^2) := GapShift

end Formal
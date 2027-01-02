namespace Formal

def cubePrice (a b c d e f : Int) : Int := a+b+c+d+e+f

theorem CubePrice : (∀ a b c d e f t r : Int, t ≤ a+r → t ≤ b+r → t ≤ c+r → t ≤ Formal.cubePrice a b c d e f+r → a+b+d ≤ t+r → a+c+e ≤ t+r → b+c+f ≤ t+r → t ≤ 7*r) := by
  intro a b c d e f t r h1 h2 h3 h4 h5 h6 h7
  simp only [cubePrice] at *
  omega
example : (∀ a b c d e f t r : Int, t ≤ a+r → t ≤ b+r → t ≤ c+r → t ≤ Formal.cubePrice a b c d e f+r → a+b+d ≤ t+r → a+c+e ≤ t+r → b+c+f ≤ t+r → t ≤ 7*r) := CubePrice

end Formal
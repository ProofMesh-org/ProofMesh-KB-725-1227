namespace Formal

def cubePrice (a b c d e f : Int) : Int := a+b+c+d+e+f

theorem CubeSigns : (∀ a b c d e f g : Int, a+b+c+d+e+f+g = 1 → a+d+e+g = 0 → b+d+f+g = 0 → c+e+f+g = 0 → d+g = 0 → e+g = 0 → f+g = 0 → a = 1 ∧ b = 1 ∧ c = 1 ∧ d = -1 ∧ e = -1 ∧ f = -1 ∧ g = 1) := by
  intro a b c d e f g h1 h2 h3 h4 h5 h6 h7
  omega
example : (∀ a b c d e f g : Int, a+b+c+d+e+f+g = 1 → a+d+e+g = 0 → b+d+f+g = 0 → c+e+f+g = 0 → d+g = 0 → e+g = 0 → f+g = 0 → a = 1 ∧ b = 1 ∧ c = 1 ∧ d = -1 ∧ e = -1 ∧ f = -1 ∧ g = 1) := CubeSigns

end Formal
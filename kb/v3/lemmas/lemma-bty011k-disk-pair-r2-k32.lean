namespace Formal

def diskEnergy (a b c d : Int) : Int := a*a + b*b + c*c + d*d

theorem DiskPair : (∀ a b c d : Int, (Formal.diskEnergy a b c d)^2 - (a*a - b*b + c*c - d*d)^2 - (2 * (a*b + c*d))^2 = 4 * (a*d - b*c)^2) := by
  intro a b c d
  simp only [diskEnergy]
  grind
example : (∀ a b c d : Int, (Formal.diskEnergy a b c d)^2 - (a*a - b*b + c*c - d*d)^2 - (2 * (a*b + c*d))^2 = 4 * (a*d - b*c)^2) := DiskPair

end Formal
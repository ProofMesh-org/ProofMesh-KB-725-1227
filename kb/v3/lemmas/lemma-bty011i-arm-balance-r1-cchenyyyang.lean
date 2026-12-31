namespace Formal

def twiceError (q a s : Int) : Int := 2 * (a - q * s)

theorem ArmBalance : (∀ t g u v a b c : Int, v = t - g + u → (t * a - v * b - u * c = 0 ↔ (a - b) * t + b * g = (b + c) * u)) := by
  intro t g u v a b c h
  subst h
  simp only [Int.mul_sub, Int.mul_add, Int.mul_comm]
  omega

end Formal
namespace Formal

def wMinus (s : Int) : Int := 1 + s

theorem ArmGap : (∀ s h : Int, (s = 1 ∨ s = -1) → wMinus s * (s * h) - s * h = h) := by
  intro s h hs
  rcases hs with rfl | rfl <;> simp [wMinus] <;> omega

end Formal
namespace Formal

def wMinus (s : Int) : Int := 1 + s

theorem ArmOverlap : (∀ e o : Int, 0 ≤ e → 0 ≤ o → (e + o) - max (e - o) (o - e) = 2 * min e o) := by
  intro e o _ _
  omega
example : (∀ e o : Int, 0 ≤ e → 0 ≤ o → (e + o) - max (e - o) (o - e) = 2 * min e o) := ArmOverlap

end Formal
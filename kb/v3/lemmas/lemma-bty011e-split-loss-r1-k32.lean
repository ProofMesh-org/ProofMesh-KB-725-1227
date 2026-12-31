namespace Formal

def partPos (x : Int) : Int := max x 0

theorem SplitLoss : (∀ u v : Int, partPos u + partPos v - partPos (u + v) = min (partPos u + partPos v) (partPos (-u) + partPos (-v))) := by
  intro u v
  simp only [partPos]
  omega
example : (∀ u v : Int, partPos u + partPos v - partPos (u + v) = min (partPos u + partPos v) (partPos (-u) + partPos (-v))) := SplitLoss

end Formal
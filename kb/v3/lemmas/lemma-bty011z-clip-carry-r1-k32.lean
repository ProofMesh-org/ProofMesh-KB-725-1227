namespace Formal

def clipGap (z u w : Nat) : Nat := (z - u) - (z - w)

theorem ClipCarry : (∀ z u v w : Nat, u + v ≤ w → w ≤ u + v + 1 → Formal.clipGap z u w = min v (z - u) + (if w = u + v + 1 ∧ u + v < z then 1 else 0)) := by
  intro z u v w h1 h2
  unfold clipGap
  by_cases hc : w = u + v + 1 ∧ u + v < z
  · simp only [ite_eq_left hc]
    omega
  · simp only [ite_eq_right hc]
    omega
example : (∀ z u v w : Nat, u + v ≤ w → w ≤ u + v + 1 → Formal.clipGap z u w = min v (z - u) + (if w = u + v + 1 ∧ u + v < z then 1 else 0)) := ClipCarry

end Formal
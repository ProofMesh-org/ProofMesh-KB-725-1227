namespace Formal

def clipGap (z u w : Nat) : Nat := (z - u) - (z - w)

theorem BinCarry : (∀ a b u v w : Nat, 2^u ≤ a → a < 2^(u+1) → 2^v ≤ b → b < 2^(v+1) → 2^w ≤ a*b → a*b < 2^(w+1) → u + v ≤ w ∧ w ≤ u + v + 1) := by
  intro a b u v w h1 h2 h3 h4 h5 h6
  have hbp : 0 < b := by
    have hp2 : 0 < 2 ^ v := Nat.pow_pos (by decide : 0 < 2)
    omega
  have hmul_lo : 2 ^ (u + v) ≤ a * b := by
    rw [Nat.pow_add]
    exact Nat.mul_le_mul h1 h3
  have hmul_hi : a * b < 2 ^ (u + v + 2) := by
    have hstep1 : a * b < 2 ^ (u + 1) * b := Nat.mul_lt_mul_of_pos_right h2 hbp
    have hstep2 : 2 ^ (u + 1) * b ≤ 2 ^ (u + 1) * 2 ^ (v + 1) := Nat.mul_le_mul (by omega) (by omega)
    have heq : 2 ^ (u + 1) * 2 ^ (v + 1) = 2 ^ (u + v + 2) := by
      rw [← Nat.pow_add]
      congr 1
      omega
    omega
  have hor1 : u + v ≤ w ∨ w < u + v := by omega
  have hor2 : w ≤ u + v + 1 ∨ u + v + 2 ≤ w := by omega
  constructor
  · rcases hor1 with h | h
    · exact h
    · have hple : 2 ^ (w + 1) ≤ 2 ^ (u + v) := Nat.pow_le_pow_right (by decide : 0 < 2) (by omega)
      omega
  · rcases hor2 with h | h
    · exact h
    · have hple : 2 ^ (u + v + 2) ≤ 2 ^ w := Nat.pow_le_pow_right (by decide : 0 < 2) (by omega)
      omega
example : (∀ a b u v w : Nat, 2^u ≤ a → a < 2^(u+1) → 2^v ≤ b → b < 2^(v+1) → 2^w ≤ a*b → a*b < 2^(w+1) → u + v ≤ w ∧ w ≤ u + v + 1) := BinCarry

end Formal
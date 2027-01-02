namespace Formal

def topQuarter (u g1 g2 g3 e : Int) : Int := u + 2 * (g2 - g1 - g3) + 4 * e

theorem NoThirdPair : (∀ a b t : Nat, 3 ^ a + 3 ^ b ≠ 8 * t) := by
  have hpow : ∀ n : Nat, 3 ^ n % 8 = 1 ∨ 3 ^ n % 8 = 3 := by
    intro n
    induction n with
    | zero => decide
    | succ k ih =>
      rw [Nat.pow_succ, Nat.mul_mod]
      rcases ih with h | h
      · rw [h]
        decide
      · rw [h]
        decide
  intro a b t h
  have ha := hpow a
  have hb := hpow b
  omega
example : (∀ a b t : Nat, 3 ^ a + 3 ^ b ≠ 8 * t) := NoThirdPair

end Formal
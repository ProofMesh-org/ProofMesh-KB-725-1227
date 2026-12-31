namespace Formal

def twiceError (q a s : Int) : Int := 2 * (a - q * s)

theorem StrictRound : (∀ q a s t : Int, 0 < q → -q < twiceError q a s → twiceError q a s < q → -q < twiceError q a t → twiceError q a t < q → s = t) := by
  intro q a s t hq hs1 hs2 ht1 ht2
  have hdiff : twiceError q a t - twiceError q a s = 2 * q * (s - t) := by
    simp only [twiceError]
    rw [Int.mul_sub, Int.mul_sub, Int.mul_sub, Int.mul_assoc, Int.mul_assoc]
    omega
  have hw1 : 2 * q * (s - t) < 2 * q * 1 := by
    have hb : twiceError q a t - twiceError q a s < 2 * q := by omega
    rw [hdiff] at hb
    omega
  have hst : s ≤ t := by
    have hc := Int.lt_of_mul_lt_mul_left hw1 (by omega : (0 : Int) ≤ 2 * q)
    omega
  have hw2 : 2 * q * (-1) < 2 * q * (s - t) := by
    have hb : -2 * q < twiceError q a t - twiceError q a s := by omega
    rw [hdiff] at hb
    have hneg : 2 * q * (-1) = -2 * q := by omega
    omega
  have hts : t ≤ s := by
    have hc := Int.lt_of_mul_lt_mul_left hw2 (by omega : (0 : Int) ≤ 2 * q)
    omega
  exact Int.le_antisymm hst hts

end Formal
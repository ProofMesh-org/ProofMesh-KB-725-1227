namespace Formal

def diskEnergy (a b c d : Int) : Int := a*a + b*b + c*c + d*d

theorem DiskGap : (∀ e r k m : Int, 0 < m → r*r + k*k ≤ e*e → e*e < m*m + k*k → -m < r ∧ r < m) := by
  intro e r k m hm h1 h2
  have hrr : r * r < m * m := by omega
  constructor
  · have hc : r ≤ -m ∨ -m < r := by omega
    rcases hc with hle | hgt
    · have hge : m ≤ -r := by omega
      have hnn : 0 ≤ m := by omega
      have hnn2 : 0 ≤ -r := by omega
      have s1 : m * m ≤ (-r) * m := Int.mul_le_mul_of_nonneg_right hge hnn
      have s2 : (-r) * m ≤ (-r) * (-r) := Int.mul_le_mul_of_nonneg_left hge hnn2
      have heq : (-r) * (-r) = r * r := Int.neg_mul_neg r r
      omega
    · omega
  · have hc : m ≤ r ∨ r < m := by omega
    rcases hc with hle | hgt
    · have hnn : 0 ≤ m := by omega
      have s1 : m * m ≤ r * m := Int.mul_le_mul_of_nonneg_right hle hnn
      have s2 : r * m ≤ r * r := Int.mul_le_mul_of_nonneg_left hle (by omega)
      omega
    · omega
example : (∀ e r k m : Int, 0 < m → r*r + k*k ≤ e*e → e*e < m*m + k*k → -m < r ∧ r < m) := DiskGap

end Formal
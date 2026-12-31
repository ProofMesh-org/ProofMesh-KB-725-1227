namespace Formal

def covNum (n b k t : Int) : Int := n * t - b * k

theorem MissBudget : ∀ n b k t : Int, 0 ≤ k → 2 * b ≤ n → 4 * (n * (k - t)) ≤ n * k → n * k ≤ 4 * covNum n b k t := by
  intro n b k t hk hb hm
  have h := Int.mul_le_mul_of_nonneg_right hb hk
  rw [Int.mul_assoc] at h
  rw [Int.mul_sub] at hm
  unfold covNum
  omega

end Formal

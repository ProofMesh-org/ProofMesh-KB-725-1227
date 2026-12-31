namespace Formal

def covNum (n b k t : Int) : Int := n * t - b * k

theorem CovSplit : (∀ n b k t : Int, covNum n b k t = (n - b) * k - n * (k - t)) := by
  intro n b k t
  unfold covNum
  simp only [Int.sub_mul, Int.mul_sub]
  omega
example : (∀ n b k t : Int, covNum n b k t = (n - b) * k - n * (k - t)) := CovSplit

theorem HalfGap : (∀ n b k : Int, 0 ≤ k → 2 * b ≤ n → n * k ≤ 2 * covNum n b k k) := by
  have h_CovSplit : (∀ n b k t : Int, covNum n b k t = (n - b) * k - n * (k - t)) := CovSplit
  intro n b k hk hbn
  have h := h_CovSplit n b k k
  simp only [Int.sub_self, Int.mul_zero, Int.sub_zero] at h
  rw [h, Int.sub_mul]
  have h2 : 2 * (b * k) ≤ n * k := by
    have h3 := Int.mul_le_mul_of_nonneg_right hbn hk
    rw [Int.mul_assoc] at h3
    exact h3
  rw [Int.mul_sub]
  omega
example : (∀ n b k : Int, 0 ≤ k → 2 * b ≤ n → n * k ≤ 2 * covNum n b k k) := HalfGap

end Formal

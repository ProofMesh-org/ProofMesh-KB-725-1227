namespace Formal

def covNum (n b k t : Int) : Int := n * t - b * k

theorem CenteredBins : (∀ n b k t : Int, t * ((n - b) * (n - k)) - (b - t) * ((n - b) * k) - (k - t) * (b * (n - k)) + (n - b - k + t) * (b * k) = n * covNum n b k t) := by
  intro n b k t
  unfold covNum
  simp only [Int.sub_mul, Int.add_mul, Int.mul_sub]
  simp only [Int.mul_comm, Int.mul_left_comm]
  omega
example : (∀ n b k t : Int, t * ((n - b) * (n - k)) - (b - t) * ((n - b) * k) - (k - t) * (b * (n - k)) + (n - b - k + t) * (b * k) = n * covNum n b k t) := CenteredBins

end Formal
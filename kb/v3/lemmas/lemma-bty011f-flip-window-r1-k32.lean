namespace Formal

def partPos (x : Int) : Int := max x 0

theorem FlipWindow : (∀ n b k a d : Int, 0 ≤ k → d * b ≤ a * n → 2 * (d - a) * (n * k) ≤ d * (2 * (n * k - b * k))) := by
  intro n b k a d hk hdb
  have hm : (2 * k) * (d * b) ≤ (2 * k) * (a * n) := Int.mul_le_mul_of_nonneg_left hdb (by omega)
  grind
example : (∀ n b k a d : Int, 0 ≤ k → d * b ≤ a * n → 2 * (d - a) * (n * k) ≤ d * (2 * (n * k - b * k))) := FlipWindow

end Formal
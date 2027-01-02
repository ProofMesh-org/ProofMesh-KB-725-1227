namespace Formal

def chainCost (a b c n e : Nat) : Nat := a + n + b + c + e

theorem ChainCharge : (∀ a b c n e q u v w : Nat, q ≤ n → q ≤ e → v ≤ c → u + 2*v + 2*w ≤ 2*(a + b + q) → (4*v + e) + (2*w + u + n) ≤ 2 * Formal.chainCost a b c n e) := by
  intro a b c n e q u v w h1 h2 h3 h4
  simp only [chainCost] at *
  omega
example : (∀ a b c n e q u v w : Nat, q ≤ n → q ≤ e → v ≤ c → u + 2*v + 2*w ≤ 2*(a + b + q) → (4*v + e) + (2*w + u + n) ≤ 2 * Formal.chainCost a b c n e) := ChainCharge

end Formal
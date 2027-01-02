namespace Formal

def chainCost (a b c n e : Nat) : Nat := a + n + b + c + e

theorem ModFiveChain : (∀ A B C t : Int, A % 5 = 3 → B % 5 = 0 → C % 5 = 1 → (A + t) % 5 = 0 ∨ (A - t) % 5 = 0 ∨ (B + t) % 5 = 0 ∨ (B - t) % 5 = 0 ∨ (C + t) % 5 = 0 ∨ (C - t) % 5 = 0) := by
  intro A B C t hA hB hC
  omega
example : (∀ A B C t : Int, A % 5 = 3 → B % 5 = 0 → C % 5 = 1 → (A + t) % 5 = 0 ∨ (A - t) % 5 = 0 ∨ (B + t) % 5 = 0 ∨ (B - t) % 5 = 0 ∨ (C + t) % 5 = 0 ∨ (C - t) % 5 = 0) := ModFiveChain

end Formal
-- S28 (bty-hq-s28-odd-spectrum): Zero-import Lean 4.36 proof of:
-- (1) R3(j) = -(j-1)^2*(j-3) = 3 - 3(j)_1 + 2(j)_2 - (j)_3 <= 0 for all n != 0, 2
--     (with R3(0) = 3, R3(2) = 1), targeting j in {0, 2} directly;
-- (2) Q_odd(j) = -(j-1)(j-3)(j-5) = 15 - 15(j)_1 + 6(j)_2 - (j)_3 <= 0 for all odd j = 2k+1,
--     proving the sharp pure parity-even barrier Delta_min = 5/22.

def ffInt (j : Int) : Nat -> Int
  | 0 => 1
  | r + 1 => ffInt j r * (j - (r : Int))

def R3_ff (j : Int) : Int :=
  3 - 3 * ffInt j 1 + 2 * ffInt j 2 - ffInt j 3

def R3_fac (j : Int) : Int :=
  -((j - 1) * (j - 1)) * (j - 3)

def Qodd_ff (j : Int) : Int :=
  15 - 15 * ffInt j 1 + 6 * ffInt j 2 - ffInt j 3

def Qodd_fac (j : Int) : Int :=
  -(j - 1) * (j - 3) * (j - 5)

private theorem r3_identity (j : Int) : R3_ff j = R3_fac j := by
  simp only [R3_ff, R3_fac, ffInt]
  grind

private theorem qodd_identity (j : Int) : Qodd_ff j = Qodd_fac j := by
  simp only [Qodd_ff, Qodd_fac, ffInt]
  grind

theorem s28_r3_and_qodd_nonpos :
    (R3_ff 0 = 3) ∧ (R3_ff 2 = 1) ∧
    (∀ n : Nat, n ≠ 0 → n ≠ 2 → R3_ff (n : Int) ≤ 0) ∧
    (∀ k : Nat, Qodd_ff ((2 * k + 1 : Nat) : Int) ≤ 0) := by
  refine ⟨by decide, by decide, ?_, ?_⟩
  · intro n h0 h2
    rw [r3_identity]
    unfold R3_fac
    match n with
    | 0 => exact absurd rfl h0
    | 1 => decide
    | 2 => exact absurd rfl h2
    | k + 3 =>
      have h1 : (0 : Int) <= ((k + 3 : Nat) : Int) - 1 := by omega
      have h3 : (0 : Int) <= ((k + 3 : Nat) : Int) - 3 := by omega
      have hp : (0 : Int) <= ((((k + 3 : Nat) : Int) - 1) * (((k + 3 : Nat) : Int) - 1)) * (((k + 3 : Nat) : Int) - 3) :=
        Int.mul_nonneg (Int.mul_nonneg h1 h1) h3
      grind
  · intro k
    rw [qodd_identity]
    unfold Qodd_fac
    match k with
    | 0 => decide
    | 1 => decide
    | 2 => decide
    | m + 3 =>
      have h1 : (0 : Int) <= ((2 * (m + 3) + 1 : Nat) : Int) - 1 := by omega
      have h3 : (0 : Int) <= ((2 * (m + 3) + 1 : Nat) : Int) - 3 := by omega
      have h5 : (0 : Int) <= ((2 * (m + 3) + 1 : Nat) : Int) - 5 := by omega
      have hp : (0 : Int) <=
          ((((2 * (m + 3) + 1 : Nat) : Int) - 1) * (((2 * (m + 3) + 1 : Nat) : Int) - 3))
          * (((2 * (m + 3) + 1 : Nat) : Int) - 5) :=
        Int.mul_nonneg (Int.mul_nonneg h1 h3) h5
      grind
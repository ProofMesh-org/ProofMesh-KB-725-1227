namespace Formal

/-! L8 next grid: exact integer certificates at m = 10000 for
R = 5, 10, 20, 100.  Pure core Lean 4.36.0, no imports. -/

def primeBounded (p : Nat) : Bool :=
  p >= 2 && (List.range p).all (fun d => d < 2 || p % d != 0)

def primeFactors (q : Nat) : List Nat :=
  (List.range (q + 1)).filter (fun p => p >= 2 && q % p == 0 && primeBounded p)

def ramMu (q : Nat) : Int :=
  if q == 0 then 0
  else if (primeFactors q).any (fun p => q % (p * p) == 0) then 0
  else if (primeFactors q).length % 2 == 1 then -1 else 1

def ramSqfree (q : Nat) : Bool :=
  q >= 1 && (primeFactors q).all (fun p => q % (p * p) != 0)

def ramQs (Q : Nat) : List Nat :=
  (List.range (Q + 1)).filter ramSqfree

def ramPhi (q : Nat) : Nat :=
  ((List.range q).filter (fun k => Nat.gcd (k + 1) q == 1)).length

def ramL (Q : Nat) : Nat :=
  (ramQs Q).foldl (fun acc q => Nat.lcm acc (ramPhi q)) 1

/-- Integer coefficient z_r in Z(n) = sum_{r | n, r <= R} z_r. -/
def ramZcoef (R r : Nat) : Int :=
  let D := ramL R
  Int.ofNat r *
    (((List.range (R / r)).map (fun k =>
      let q := r * (k + 1)
      ramMu q * ramMu (q / r) * Int.ofNat (D / ramPhi q))).sum)

/-- List z_1, ..., z_R. -/
def ramZs (R : Nat) : List Int :=
  (List.range R).map (fun k => ramZcoef R (k + 1))

/-- Natural lcm by Euclid. -/
def ramLcm (a b : Nat) : Nat := a / Nat.gcd a b * b

/-- List lookup with zero fallback, by structural recursion on the index. -/
def ramNth : List Int → Nat → Int
  | [], _ => 0
  | a :: _, 0 => a
  | _ :: t, k + 1 => ramNth t k

/-- Norm squared by the exact pair-correlation formula. -/
def ramPair (R m : Nat) : Int :=
  let zs := ramZs R
  ((List.range R).map (fun i =>
    let zi := ramNth zs i
    ((List.range R).map (fun j =>
      let zj := ramNth zs j
      zi * zj * Int.ofNat (m / ramLcm (i + 1) (j + 1)))).sum)).sum

set_option maxRecDepth 1000000

/-- Public certificate: common denominators and exact squared norms at m=10000. -/
theorem normGrid10000_all :
    ramL 5 = 4 ∧ ramL 10 = 12 ∧ ramL 20 = 720 ∧ ramL 100 = 78838119360 ∧
      ramPair 5 10000 = 439928 ∧ ramPair 10 10000 = 5278936 ∧
      ramPair 20 10000 = 22075087044 ∧
      ramPair 100 10000 = 367256907397604542725196433 := by
  decide

end Formal
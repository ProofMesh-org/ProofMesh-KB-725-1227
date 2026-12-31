namespace Formal

/-! L8: exact integer certificates for the joint Ramanujan weight norm.
This file uses only Lean core (no imports).  All functions below are
executable on Nat/Int and every theorem is closed by kernel reduction. -/

/-- p is prime, by trial division over 0,...,p. -/
def primeBounded (p : Nat) : Bool :=
  p >= 2 && (List.range p).all (fun d => d < 2 || p % d != 0)

/-- Distinct prime divisors of q (q >= 1). -/
def primeFactors (q : Nat) : List Nat :=
  (List.range (q + 1)).filter (fun p => p >= 2 && q % p == 0 && primeBounded p)

/-- Integer Mobius function. -/
def ramMu (q : Nat) : Int :=
  if q == 0 then 0
  else if (primeFactors q).any (fun p => q % (p * p) == 0) then 0
  else if (primeFactors q).length % 2 == 1 then -1 else 1

/-- q is squarefree and positive. -/
def ramSqfree (q : Nat) : Bool :=
  q >= 1 && (primeFactors q).all (fun p => q % (p * p) != 0)

/-- Squarefree integers in [1,Q]. -/
def ramQs (Q : Nat) : List Nat :=
  (List.range (Q + 1)).filter ramSqfree

/-- Euler phi by counting reduced residues in {1,...,q}. -/
def ramPhi (q : Nat) : Nat :=
  ((List.range q).filter (fun k => Nat.gcd (k + 1) q == 1)).length

/-- Common denominator L_Q = lcm_{q<=Q, q squarefree} phi(q). -/
def ramL (Q : Nat) : Nat :=
  (ramQs Q).foldl (fun acc q => Nat.lcm acc (ramPhi q)) 1

/-- Ramanujan sum c_q(n) = sum_{d | gcd(q,n)} d * mu(q/d). -/
def ramC (q n : Nat) : Int :=
  let g := Nat.gcd q n
  let ds := (List.range (g + 1)).filter (fun d => d >= 1 && g % d == 0)
  (ds.map (fun d => (Int.ofNat d) * ramMu (q / d))).sum

/-- Scaled weights (q, mu(q) * L_Q / phi(q)); integral by construction. -/
def ramWeighted (Q : Nat) : List (Nat × Int) :=
  let L := ramL Q
  (ramQs Q).map (fun q => (q, ramMu q * ((L / ramPhi q : Nat) : Int)))


/-- Executable floor square root: count of r in [0,m] with r^2 <= m, minus one.
    (Avoids the opaque well-founded Nat.sqrt in kernel reduction.) -/
def ramIsqrt (m : Nat) : Nat :=
  ((List.range (m + 1)).filter (fun r => r * r <= m)).length - 1

/-- Z_m(n) = L_Q * W_m(n), an integer. -/
def ramZ (m n : Nat) : Int :=
  let ws := ramWeighted (ramIsqrt m)
  (ws.map (fun t => t.2 * ramC t.1 n)).sum

/-- S_m = sum_{n=1}^m Z_m(n)^2 = L_Q^2 * ||W_m||^2. -/
def ramS (m : Nat) : Int :=
  let ws := ramWeighted (ramIsqrt m)
  ((List.range m).map (fun i =>
    let z := (ws.map (fun t => t.2 * ramC t.1 (i + 1))).sum
    z * z)).sum

/-- Squared common denominator L_Q^2. -/
def ramDen (m : Nat) : Nat :=
  let L := ramL (ramIsqrt m)
  L * L

/-- First grid: m = 10, 100, 1000. -/
def certGrid : Bool :=
  (ramL (ramIsqrt 10) == 2) && (ramS 10 == 91) &&
  (ramL (ramIsqrt 100) == 12) && (ramS 100 == 50840) &&
  (ramL (ramIsqrt 1000) == 55440) && (ramS 1000 == 14552090303982)

set_option maxRecDepth 1000000

/-- Kernel-checked certificate for the first grid. -/
theorem certGrid_true : certGrid = true := by decide

/-- Exact norms for the three grid points, extracted from the certificate. -/
theorem norm_10 : ramS 10 = 91 := by
  have h := certGrid_true
  simp [certGrid] at h
  simp_all

theorem norm_100 : ramS 100 = 50840 := by
  have h := certGrid_true
  simp [certGrid] at h
  simp_all

theorem norm_1000 : ramS 1000 = 14552090303982 := by
  have h := certGrid_true
  simp [certGrid] at h
  simp_all

/-- Public certificate: exact joint norms and common denominators on the grid. -/
theorem normGrid_all :
    ramS 10 = 91 ∧ ramS 100 = 50840 ∧ ramS 1000 = 14552090303982 ∧
      ramL (ramIsqrt 10) = 2 ∧ ramL (ramIsqrt 100) = 12 ∧
      ramL (ramIsqrt 1000) = 55440 := by
  have h := certGrid_true
  simp [certGrid] at h
  simp_all

end Formal

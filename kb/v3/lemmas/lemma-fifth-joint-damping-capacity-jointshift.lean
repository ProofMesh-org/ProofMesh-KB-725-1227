namespace Fifth
set_option maxHeartbeats 3000000
set_option maxRecDepth 8192

theorem quadratic (d t : Int) (h : 2*t ≤ d) :
    98*t*t*t ≤ d*(9*d*d - 60*d*t + 133*t*t) := by
  have hi : 0 ≤ (d-2*t)*((3*d-7*t)*(3*d-7*t)) :=
    Int.mul_nonneg (by omega) (by
      rcases Int.le_total 0 (3*d-7*t) with a|a
      · exact Int.mul_nonneg a a
      · exact Int.mul_nonneg_of_nonpos_of_nonpos a a)
  have he : d*(9*d*d - 60*d*t + 133*t*t) =
      98*t*t*t + (d-2*t)*((3*d-7*t)*(3*d-7*t)) := by grind
  rw [he]
  omega

-- All quantities multiplied by a common positive scale.
def Live (a p b c f : Int) : Prop :=
  0 < a ∧ 0 ≤ p ∧ 0 ≤ b ∧ 0 ≤ c ∧ 0 ≤ f ∧
  1621840*a < 1000000*(p+b+c+f) ∧ 1000000*f < 59553*a
def J (p b c f : Int) := -p+b-c+f
def H (p b c f : Int) := -8*p+4*b-2*c+f
def Goal (p b c f : Int) : Prop :=
  let M := p+b+c+f
  let W := H p b c f - 3 * J p b c f
  M-W = 6*p+3*f ∧ 100000*f < 3672*M ∧ 1000*f < 37*M ∧
  (25*W ≤ 22*M → 100000*p > 164*M) ∧
  (p=0 → 100000*W > 88984*M)
theorem ratio (a p b c f : Int) (h : Live a p b c f) : Goal p b c f := by
  unfold Live at h
  simp only [Goal,H,J]
  omega

-- Extra capacities for B and C are u and v. Loss of P is x.
def Switch (p b c f u v x y z : Int) : Prop :=
  0 ≤ x ∧ x ≤ p ∧ 0 ≤ y ∧ y ≤ b+u ∧ 0 ≤ z ∧ z ≤ c+v ∧
  (p-x)+y+z+f=p+b+c+f
def Test (p b c f u v x : Int) : Prop :=
  ((∃ y z, Switch p b c f u v x y z ∧ J (p-x) y z f=J p b c f) ↔ x ≤ v) ∧
  ((∃ y z, Switch p b c f u v x y z ∧ H (p-x) y z f=H p b c f) ↔
    x ≤ b ∧ 2*x ≤ v) ∧
  ((∃ y z, Switch p b c f u v x y z ∧ J (p-x) y z f=J p b c f ∧
    H (p-x) y z f=H p b c f) ↔ x=0)
theorem capacities (p b c f u v x : Int) (hh : 0 ≤ b ∧ 0 ≤ c ∧ 0 ≤ u ∧
    0 ≤ v ∧ 0 ≤ x ∧ x ≤ p) : Test p b c f u v x := by
  unfold Test Switch J H
  refine ⟨⟨?_,?_⟩,⟨?_,?_⟩,⟨?_,?_⟩⟩
  · rintro ⟨y,z,hy⟩; omega
  · intro h; exact ⟨b,c+x,by omega⟩
  · rintro ⟨y,z,hy⟩; omega
  · intro h; exact ⟨b-x,c+2*x,by omega⟩
  · rintro ⟨y,z,hy⟩; omega
  · intro h; exact ⟨b,c,by omega⟩

-- One length-4 exponent vector contributes with weight
-- prod n!/(n-k_i)! times 6/(3+sum k_i)!.
def fac : Nat → Nat
  | 0 => 1
  | k+1 => (k+1)*fac k
def den := fac 11
def moment (n : Nat) :=
  let r := List.range (n+1)
  let w := fun k => fac n / fac (n-k)
  (r.map fun a => (r.map fun b => (r.map fun c => (r.map fun d =>
    w a*w b*w c*w d*6*(den / fac (3+a+b+c+d))).sum).sum).sum).sum

def checks : Bool :=
  let a := moment 1
  let b := moment 2
  let x := 99999
  let y := 499999
  let lognum := 2 * ([1,3,5,7,9].map (fun i => x^i*y^(9-i)*(315/i))).sum
  (a*840 == den*1961) && (b*16632 == den*90721) &&
  (26078976*5*(9*b+133*den) == 26078976*5*60*a + 388265*144*98*den) &&
  (1000000*lognum > 405461*315*y^9) &&
  (2*405461*1000000 > 1621840*499999) &&
  (2*388265*1000000*1000000 < 59553*499999*26078976) &&
  (59553*100000 < 3672*1621840) &&
  (25*5 > 2*62) && (2*472 < 1125) &&
  (J 23 33 11 2 == J 0 33 34 2) && (H 23 33 11 2 == H 0 10 57 2) &&
  (5*11 ≥ 2*23) && (4*11 < 2*23) &&
  (25*63 > 22*69)
-- For a common tolerance r on H and 3*J, integer moves need
-- r >= 6 ceil(p/2). The floor split achieves it if the two
-- indicated capacities are available.
def Noise (p b c f u v r : Int) : Prop :=
  ∃ y z, Switch p b c f u v p y z ∧
    -r ≤ H 0 y z f - H p b c f ∧ H 0 y z f - H p b c f ≤ r ∧
    -r ≤ 3*(J 0 y z f - J p b c f) ∧ 3*(J 0 y z f - J p b c f) ≤ r
theorem joint (p b c f u v r : Int)
    (h : 0 ≤ p ∧ p/2 ≤ b ∧ 0 ≤ c ∧ 0 ≤ u ∧ p+p/2 ≤ v) :
    Noise p b c f u v r ↔ 6*((p+1)/2) ≤ r := by
  unfold Noise Switch H J
  constructor
  · rintro ⟨y,z,hz⟩
    by_cases a : 2*(b-y) ≤ p <;> omega
  · intro hr
    exact ⟨b-p/2,c+p+p/2,by omega⟩
-- Trial division over the full open middle third of 3118.
def spf (x : Nat) : Nat := loop x 2 46
where
  loop (x d : Nat) : Nat → Nat
  | 0 => x
  | n+1 => if d*d > x then x else if x % d = 0 then d else loop x (d+1) n

def bigOmega (x : Nat) : Nat → Nat
| 0 => 0
| k+1 => if x < 2 then 0 else 1 + bigOmega (x / spf x) k

def classify (p : Nat) : Nat :=
  if spf p != p then 0 else
  let x := 3118-p
  if (spf x)^5 > 3118 then bigOmega x 5 else 0

def tally (n : Nat) : Nat × Nat × Nat × Nat :=
  (List.range n).foldl (fun (a,b,c,d) i =>
     match classify (1040+i) with
     | 1 => (a+1,b,c,d)
     | 2 => (a,b+1,c,d)
     | 3 => (a,b,c+1,d)
     | 4 => (a,b,c,d+1)
     | _ => (a,b,c,d)) (0,0,0,0)

theorem certificate : (∀ d t : Int, 2*t ≤ d → 98*t*t*t ≤ d*(9*d*d - 60*d*t + 133*t*t)) ∧ (∀ a p b c f : Int, Live a p b c f → Goal p b c f) ∧ (∀ p b c f u v x : Int, 0 ≤ b ∧ 0 ≤ c ∧ 0 ≤ u ∧ 0 ≤ v ∧ 0 ≤ x ∧ x ≤ p → Test p b c f u v x) ∧ (∀ p b c f u v r : Int, 0 ≤ p ∧ p/2 ≤ b ∧ 0 ≤ c ∧ 0 ≤ u ∧ p+p/2 ≤ v → (Noise p b c f u v r ↔ 6*((p+1)/2) ≤ r)) ∧ checks = true ∧ tally 1039 = (23,33,11,2) :=
  ⟨quadratic,ratio,capacities,joint,by decide +kernel,by decide +kernel⟩
end Fifth
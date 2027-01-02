namespace Lpf
set_option maxHeartbeats 2500000

-- bound on paired hits after grouping complementary products
theorem clash (a b t x : Nat) (h : a ≤ t ∧ b ≤ t ∧ t*t < x ∧ x ≤ a*b) : False := by
  exact Nat.not_le_of_lt h.2.2.1 (Nat.le_trans h.2.2.2 (Nat.mul_le_mul h.1 h.2.1))

def casesOK (n e : Nat) : Prop :=
  1 ≤ n ∧ n ≤ 4 ∧ (n = 1 → e = 0) ∧ (n = 2 → e ≤ 1) ∧
  (n = 3 → e ≤ 2) ∧ (n = 4 → e ≤ 3)
theorem score (n e : Nat) (h : casesOK n e) : 1+e ≤ n := by
  unfold casesOK at h
  omega

-- p = prime mass, f = fourth layer, b = missed balanced semiprimes,
-- t = covered score, z = non-survivor sum, w = damping statistic
def Data (m p f b t z w : Int) : Prop :=
  0 < m ∧ 0 ≤ f ∧ m ≤ p+b+t ∧ w=m-6*p-3*f ∧
  1000*(t-z) ≤ 871*m ∧ 1000*(t-z) ≥ 866*m
def Result (m p b z w : Int) : Prop :=
  (1000*b ≤ 5*m → 1000*z ≤ 104*m → 25*w ≤ 22*m) ∧
  (1000*b ≤ 5*m → 1000*z ≤ 78*m → 1000*w ≤ 724*m) ∧
  (1000*b ≤ 30*m → 1000*z ≤ 78*m → 1000*w ≤ 874*m) ∧
  (p=0 → 1000*b ≤ 30*m → 1000*z ≥ 99*m)
theorem transfer (m p f b t z w : Int) (h : Data m p f b t z w) : Result m p b z w := by
  unfold Data at h
  unfold Result
  omega

-- Near the minimum joint radius on a zero model.
def Near (a m p c s g b t r z : Int) : Prop :=
  0 < a ∧ 0 < m ∧ 100*m ≤ 283*a ∧ 999*a ≤ 1000*p ∧ 402*a ≤ 1000*c ∧
  1000*g ≤ 624*a ∧ 10000*b ≤ 126*a ∧
  6*(p-s) ≤ r ∧ -6*(p-s) ≤ r ∧ 6*s ≤ r ∧ -6*s ≤ r ∧
  10*r ≤ 31*p ∧ m-b+c+p+s-g ≤ t ∧ 1000*z ≤ 50*m

def Separate (m p t r z : Int) : Prop :=
  3*p ≤ r ∧ 100*t > 143*m ∧ 100*(t-z) > 138*m ∧
  (∀ v : Int, 1000*(t-v) ≤ 871*m → 100*v > 55*m)
theorem separation (a m p c s g b t r z : Int)
    (h : Near a m p c s g b t r z) : Separate m p t r z := by
  unfold Near at h
  unfold Separate
  have ht : 100*t > 143*m := by omega
  refine ⟨by omega,ht,by omega,?_⟩
  intro v hv
  omega

-- At one coordinate, the absent and present values of a product test.
abbrev Axis := Int × Int
def alternating : List Axis → Int
  | [] => -1
  | (a,b)::v => a * alternating v - b * alternating v

theorem vanish (v : List Axis) (a : Int) (h : (a,a) ∈ v) : alternating v = 0 := by
  induction v with
  | nil => simp at h
  | cons i v ih =>
    rcases List.mem_cons.mp h with eq|rest
    · rw [←eq, alternating]; omega
    · obtain ⟨x,y⟩ := i
      simp [alternating,ih rest]

theorem contrast (v : List Axis) :
    alternating ((0,1)::v) = -alternating v ∧
    alternating ((1,1)::v) = 0 := by
  simp [alternating]

theorem unitShift (n : Nat) :
    alternating ((0,1)::List.replicate n (1,0)) = 1 ∧
    alternating ((1,0)::List.replicate n (1,0)) = -1 := by
  have aux : alternating (List.replicate n (1,0)) = -1 := by
    induction n with
    | zero => rfl
    | succ n ih => simp [List.replicate_succ, alternating, ih]
  simp [alternating,aux]
-- Coupling to the nonrough corridor, without changing the presifted sum.
theorem flow (t m z e t' z' e' p : Int)
    (h : t=m+z+e ∧ t'=m+z'+e' ∧ t'=t+p ∧ e'=e) : z'=z+p := by omega

-- Initial planned loads and capacities of nonempty cells.
def excess : List (Nat × Nat) → Nat
  | [] => 0
  | (a,b)::s => (a-b)+excess s
def removed (s : List (Nat × Nat)) (counts : List Nat) : Prop :=
  match s, counts with
  | [], [] => True
  | (a,b)::s', c::cs => c ≤ a-b ∧ removed s' cs
  | _, _ => False
theorem trim (s : List (Nat × Nat)) (cs : List Nat) (h : removed s cs) :
    cs.sum ≤ excess s := by
  induction s generalizing cs with
  | nil => cases cs <;> simp_all [removed]
  | cons pair s ih =>
    obtain ⟨a,b⟩ := pair
    cases cs with
    | nil => simp
    | cons c cs =>
      simp only [removed] at h
      have := ih cs h.2
      simp only [List.sum_cons,excess]
      omega

-- Each pair (n,d) represents one axis mass H=n/d.
-- For nonempty S set a/b = (1-U_S) without Q, or
-- a/b = (1-U_S)/(1-u_q) with Q. In either case a <= b.
def goodH (v : List (Nat × Nat)) : Prop :=
  ∀ z ∈ v, 0 < z.2 ∧ 102*z.2 ≤ 100*z.1

theorem mass (v : List (Nat × Nat)) (h : goodH v) :
    (v.map Prod.snd).prod ≤ (v.map Prod.fst).prod := by
  induction v with
  | nil => simp
  | cons z v ih =>
    have hz := h z (by simp)
    have hh : goodH v := fun t ht => h t (List.mem_cons_of_mem z ht)
    simp only [List.map_cons, List.prod_cons]
    exact Nat.mul_le_mul (by omega) (ih hh)

theorem pool (v : List (Nat × Nat)) (a b : Nat)
    (h : goodH v) (ne : v ≠ []) (ha : a ≤ b) :
    102*a*(v.map Prod.snd).prod ≤ 100*b*(v.map Prod.fst).prod := by
  cases v with
  | nil => contradiction
  | cons z v =>
    have hz := (h z (by simp)).2
    have ht := mass v (fun t ht => h t (List.mem_cons_of_mem z ht))
    have hb := Nat.mul_le_mul (Nat.mul_le_mul hz ha) ht
    simp only [List.map_cons, List.prod_cons]
    simpa only [Nat.mul_assoc, Nat.mul_comm, Nat.mul_left_comm] using hb

-- Floor losses and deletions together must leave the empty-pool count.
theorem emptyPool (target scheduled loss dropped p : Nat)
    (h : target ≤ scheduled+loss ∧ loss+dropped+p ≤ target) :
    p ≤ scheduled-dropped := by omega

def numbers : Bool :=
  ([(32000,1400),(42000,600),(48000,150),(49800,15),(49950,3)] : List (Nat × Nat)).all
    (fun (b,h) => b+12*h ≤ 49986 && 3 ≤ h && h ≤ 1400) &&
  (200000*100000 < 14*36*39916800) &&
  (410+81 < 1000-500) &&
  (1000*801 < 5*162184) &&
  (1000*2549 < 916*2789) &&
  (3*1000*3672 < 111*100000) &&
  ((List.range 12).all (fun i => alternating (List.replicate (i+1) (1,1)) == 0))

theorem budget (m o a b c d : Int) (h : 0 < m ∧ 1000*o < 916*m ∧ 1000*a ≥ 970*m ∧
    1000*b < m ∧ a-o ≤ b+c+d) :
    1000*(c+d) > 53*m ∧ (100*a > 143*m → 1000*(c+d) > 513*m) := by omega

theorem certificate : (∀ a b t x : Nat, a ≤ t ∧ b ≤ t ∧ t*t < x ∧ x ≤ a*b → False) ∧ (∀ n e : Nat, casesOK n e → 1+e ≤ n) ∧ (∀ m p f b t z w : Int, Data m p f b t z w → Result m p b z w) ∧ (∀ a m p c s g b t r z : Int, Near a m p c s g b t r z → Separate m p t r z) ∧ (∀ v : List Axis, ∀ a : Int, (a,a) ∈ v → alternating v = 0) ∧ (∀ n : Nat, alternating ((0,1)::List.replicate n (1,0)) = 1 ∧ alternating ((1,0)::List.replicate n (1,0)) = -1) ∧ (∀ t m z e t' z' e' p : Int, t=m+z+e ∧ t'=m+z'+e' ∧ t'=t+p ∧ e'=e → z'=z+p) ∧ (∀ s : List (Nat × Nat), ∀ cs : List Nat, removed s cs → cs.sum ≤ excess s) ∧ (∀ m o a b c d : Int, 0 < m ∧ 1000*o < 916*m ∧ 1000*a ≥ 970*m ∧ 1000*b < m ∧ a-o ≤ b+c+d → 1000*(c+d) > 53*m ∧ (100*a > 143*m → 1000*(c+d) > 513*m)) ∧ (∀ v : List (Nat × Nat), ∀ a b : Nat, goodH v → v ≠ [] → a ≤ b → 102*a*(v.map Prod.snd).prod ≤ 100*b*(v.map Prod.fst).prod) ∧ (∀ target scheduled loss dropped p : Nat, target ≤ scheduled+loss ∧ loss+dropped+p ≤ target → p ≤ scheduled-dropped) ∧ numbers = true :=
  ⟨clash,score,transfer,separation,vanish,unitShift,flow,trim,budget,pool,emptyPool,by decide +kernel⟩
end Lpf
def subsets : List Nat → List (Nat × Int)
  | [] => [(1, 1)]
  | p :: l =>
      let r := subsets l
      r ++ r.map (fun x => (p * x.1, -x.2))

def muSum (l : List Nat) : Int :=
  ((subsets l).map (fun x => x.2)).sum

def totalW (w : Nat → Int) (l : List Nat) : Int :=
  ((subsets l).map (fun x => x.2 * w x.1)).sum

-- sum of mapped negatives
theorem sum_map_neg_int (l : List Int) (f : Int → Int) :
    (l.map (fun x => - f x)).sum = - (l.map f).sum := by
  induction l with
  | nil => rfl
  | cons a t ih =>
      simp only [List.map_cons, List.sum_cons, ih]
      omega

theorem muSum_nil : muSum [] = 1 := rfl

theorem muSum_cons_zero (p : Nat) (l : List Nat) : muSum (p :: l) = 0 := by
  have hsub : subsets (p :: l) = subsets l ++ (subsets l).map (fun x => (p * x.1, -x.2)) := rfl
  unfold muSum
  rw [hsub, List.map_append, List.sum_append]
  have h2 : ((subsets l).map (fun x => (p * x.1, -x.2))).map (fun x => x.2)
      = ((subsets l).map (fun x => x.2)).map (fun y => -y) := by
    rw [List.map_map, List.map_map]
    congr 1
  rw [h2, sum_map_neg_int]
  have hid : (List.map (fun y : Int => y) (List.map (fun x => x.2) (subsets l))) = (List.map (fun x => x.2) (subsets l)) := by
    induction (List.map (fun x => x.2) (subsets l)) with
    | nil => rfl
    | cons a t ih => simp [ih]
  rw [hid]
  omega

def upperMu (l : List Nat) : Int :=
  ((subsets l).map (fun x => if l.prod < x.1 * x.1 then x.2 else 0)).sum

def upperW (w : Nat → Int) (l : List Nat) : Int :=
  ((subsets l).map (fun x => if l.prod < x.1 * x.1 then x.2 * w x.1 else 0)).sum

def kernel2 (w : Nat → Int) (l : List Nat) : Int :=
  2 * upperW w l - w l.prod * upperMu l

-- Every subset-product of a positive list is positive.  This is needed because
-- the additive law for weights is only imposed on strictly positive arguments.
private theorem subsets_fst_pos (l : List Nat) (hl : ∀ x ∈ l, 0 < x) :
    ∀ x ∈ subsets l, 0 < x.1 := by
  induction l with
  | nil =>
      intro x hx
      simp only [subsets, List.mem_singleton] at hx
      subst hx
      omega
  | cons p t ih =>
      intro x hx
      have hp : 0 < p := hl p (by simp)
      have ht : ∀ y ∈ t, 0 < y := fun y hy => hl y (by simp [hy])
      simp only [subsets, List.mem_append, List.mem_map] at hx
      rcases hx with hx | ⟨y, hy, rfl⟩
      · exact ih ht x hx
      · exact Nat.mul_pos hp (ih ht y hy)

private theorem sum_map_congr_on {α : Type} (l : List α) (f g : α → Int)
    (h : ∀ x ∈ l, f x = g x) :
    (l.map f).sum = (l.map g).sum := by
  induction l with
  | nil => rfl
  | cons a t ih =>
      simp only [List.map_cons, List.sum_cons]
      rw [h a (by simp)]
      rw [ih (fun x hx => h x (by simp [hx]))]

-- ===== k = 1 =====
theorem kernel2_single (w : Nat → Int) (q : Nat) (hq : 2 ≤ q) :
    kernel2 w [q] = - w q := by
  have hqq : q < q * q := by
    have h := Nat.mul_lt_mul_of_pos_left (n:=1) (m:=q) (k:=q) (show 1 < q by omega) (show 0 < q by omega)
    simpa using h
  simp only [kernel2, upperW, upperMu, subsets, List.prod, List.foldr_cons, List.foldr_nil, List.map_cons, List.map_nil, List.cons_append, List.nil_append, Nat.mul_one]
  have h1 : ¬ q < 1 := by omega
  simp only [List.sum_cons, List.sum_nil, hqq, h1, ite_true, ite_false, Int.neg_mul, Int.one_mul]
  omega

-- ===== k = 2 =====
private theorem upperMu_pair (q1 q2 : Nat) (h1 : 2 ≤ q1) (h12 : q1 < q2) :
    upperMu [q1, q2] = 0 := by
  have hq1 : ¬ q1 * q2 < q1 * q1 := by
    have hlt : q1 * q1 < q1 * q2 := Nat.mul_lt_mul_of_pos_left (n:=q1) (m:=q2) (k:=q1) h12 (show 0 < q1 by omega)
    intro h; omega
  have hq2 : q1 * q2 < q2 * q2 := Nat.mul_lt_mul_of_pos_right (n:=q1) (m:=q2) (k:=q2) h12 (show 0 < q2 by omega)
  have hmul2 : 2 * 2 ≤ q1 * q2 := Nat.mul_le_mul h1 (show 2 ≤ q2 by omega)
  have hbig : ¬ q1 * q2 < 1 := by omega
  have hq12 : q1 * q2 < (q1 * q2) * (q1 * q2) := by
    have hgt : 1 < q1 * q2 := by omega
    have h := Nat.mul_lt_mul_of_pos_left (n:=1) (m:=q1*q2) (k:=q1*q2) hgt (show 0 < q1*q2 by omega)
    simpa using h
  simp only [upperMu, subsets, List.prod, List.foldr_cons, List.foldr_nil, List.map_cons, List.map_nil, List.cons_append, List.nil_append, Nat.mul_one]
  simp only [List.sum_cons, List.sum_nil, hbig, hq1, hq2, hq12, ite_true, ite_false]
  omega

theorem upperW_pair (w : Nat → Int) (q1 q2 : Nat) (h1 : 2 ≤ q1) (h12 : q1 < q2)
    (hw : ∀ a b, 0 < a → 0 < b → w (a * b) = w a + w b) : upperW w [q1, q2] = w q1 := by
  have hq1 : ¬ q1 * q2 < q1 * q1 := by
    have hlt : q1 * q1 < q1 * q2 := Nat.mul_lt_mul_of_pos_left (n:=q1) (m:=q2) (k:=q1) h12 (show 0 < q1 by omega)
    intro h; omega
  have hq2 : q1 * q2 < q2 * q2 := Nat.mul_lt_mul_of_pos_right (n:=q1) (m:=q2) (k:=q2) h12 (show 0 < q2 by omega)
  have hmul2 : 2 * 2 ≤ q1 * q2 := Nat.mul_le_mul h1 (show 2 ≤ q2 by omega)
  have hbig : ¬ q1 * q2 < 1 := by omega
  have hq12 : q1 * q2 < (q1 * q2) * (q1 * q2) := by
    have hgt : 1 < q1 * q2 := by omega
    have h := Nat.mul_lt_mul_of_pos_left (n:=1) (m:=q1*q2) (k:=q1*q2) hgt (show 0 < q1*q2 by omega)
    simpa using h
  have hqadd : w (q1 * q2) = w q1 + w q2 := hw q1 q2 (by omega) (by omega)
  simp only [upperW, subsets, List.prod, List.foldr_cons, List.foldr_nil, List.map_cons, List.map_nil, List.cons_append, List.nil_append, Nat.mul_one, hqadd]
  simp only [List.sum_cons, List.sum_nil, hbig, hq1, hq2, hq12, ite_true, ite_false, Int.neg_neg, Int.neg_mul, Int.one_mul]
  omega

theorem kernel2_pair (w : Nat → Int) (q1 q2 : Nat) (h1 : 2 ≤ q1) (h12 : q1 < q2)
    (hw : ∀ a b, 0 < a → 0 < b → w (a * b) = w a + w b) : kernel2 w [q1, q2] = 2 * w q1 := by
  have hW := upperW_pair w q1 q2 h1 h12 hw
  have hM := upperMu_pair q1 q2 h1 h12
  have hqadd : w (q1 * q2) = w q1 + w q2 := hw q1 q2 (by omega) (by omega)
  unfold kernel2
  rw [hW, hM]
  simp only [List.prod, List.foldr_cons, List.foldr_nil, Nat.mul_one, hqadd]
  omega

-- generic sum helpers
private theorem sum_map_neg_gen {α : Type} (l : List α) (f : α → Int) :
    (l.map (fun x => - f x)).sum = - (l.map f).sum := by
  induction l with
  | nil => rfl
  | cons a t ih =>
      simp only [List.map_cons, List.sum_cons, ih]
      omega

private theorem sum_map_add_gen {α : Type} (l : List α) (f g : α → Int) :
    (l.map (fun x => f x + g x)).sum = (l.map f).sum + (l.map g).sum := by
  induction l with
  | nil => rfl
  | cons a t ih =>
      simp only [List.map_cons, List.sum_cons, ih]
      omega

private theorem sum_map_const_mul_gen {α : Type} (c : Int) (l : List α) (f : α → Int) :
    (l.map (fun x => c * f x)).sum = c * (l.map f).sum := by
  induction l with
  | nil => simp
  | cons a t ih =>
      simp only [List.map_cons, List.sum_cons, ih, Int.mul_add]


theorem totalW_cons (w : Nat → Int) (p : Nat) (l : List Nat)
    (hp : 0 < p) (hl : ∀ x ∈ l, 0 < x)
    (hw : ∀ a b, 0 < a → 0 < b → w (a * b) = w a + w b) :
    totalW w (p :: l) = - w p * muSum l := by
  have hsub : subsets (p :: l) = subsets l ++ (subsets l).map (fun x => (p * x.1, -x.2)) := rfl
  unfold totalW muSum
  rw [hsub, List.map_append, List.sum_append]
  have hmap : ((subsets l).map (fun x => (p * x.1, -x.2))).map (fun x => x.2 * w x.1)
      = (subsets l).map (fun x : Nat × Int => (-x.2) * w (p * x.1)) := by
    rw [List.map_map]
    congr 1
  rw [hmap]
  have hpos : ∀ x ∈ subsets l, 0 < x.1 := subsets_fst_pos l hl
  have hpt : ((subsets l).map (fun x : Nat × Int => (-x.2) * w (p * x.1))).sum
      = ((subsets l).map (fun x : Nat × Int => (-x.2) * w p + (-x.2) * w x.1)).sum := by
    apply sum_map_congr_on
    intro x hx
    rw [hw p x.1 hp (hpos x hx), Int.mul_add]
  rw [hpt]
  rw [sum_map_add_gen]
  have hA : ((subsets l).map (fun x : Nat × Int => (-x.2) * w p)).sum
      = - (w p * ((subsets l).map (fun x => x.2)).sum) := by
    have hfun : (fun x : Nat × Int => (-x.2) * w p) = (fun x : Nat × Int => - (x.2 * w p)) := by
      funext x; rw [Int.neg_mul]
    rw [hfun, sum_map_neg_gen]
    have hcomm : (fun x : Nat × Int => x.2 * w p) = (fun x : Nat × Int => w p * x.2) := by
      funext x; rw [Int.mul_comm]
    rw [hcomm, sum_map_const_mul_gen]
  have hB : ((subsets l).map (fun x : Nat × Int => (-x.2) * w x.1)).sum
      = - ((subsets l).map (fun x => x.2 * w x.1)).sum := by
    have hfun : (fun x : Nat × Int => (-x.2) * w x.1) = (fun x : Nat × Int => - (x.2 * w x.1)) := by
      funext x; rw [Int.neg_mul]
    rw [hfun, sum_map_neg_gen]
  rw [hA, hB]
  simp only [Int.neg_mul]
  omega

-- Corollaries: the signed total log-sum vanishes for rank >= 2.
theorem totalW_single (w : Nat → Int) (p : Nat) (hp : 0 < p)
    (hw : ∀ a b, 0 < a → 0 < b → w (a * b) = w a + w b) : totalW w [p] = - w p := by
  have h := totalW_cons w p [] hp (by simp) hw
  have hm : muSum [] = 1 := rfl
  rw [hm, Int.mul_one] at h
  exact h

theorem totalW_zero_of_rank_ge_two (w : Nat → Int)
    (hw : ∀ a b, 0 < a → 0 < b → w (a * b) = w a + w b)
    (p q : Nat) (t : List Nat) (hp : 0 < p) (hq : 0 < q) (ht : ∀ x ∈ t, 0 < x) :
    totalW w (p :: q :: t) = 0 := by
  have htail : ∀ x ∈ q :: t, 0 < x := by
    intro x hx
    simp only [List.mem_cons] at hx
    rcases hx with rfl | hx
    · exact hq
    · exact ht x hx
  rw [totalW_cons w p (q :: t) hp htail hw, muSum_cons_zero q t]
  simp

def v2 (n : Nat) : Int :=
  if h : n = 0 then 0
  else if n % 2 = 0 then v2 (n / 2) + 1
  else 0
termination_by n
decreasing_by {
  omega
}

theorem v2_double (a : Nat) (ha : 0 < a) : v2 (2 * a) = v2 a + 1 := by
  have hne : 2 * a ≠ 0 := by omega
  have hmod : (2 * a) % 2 = 0 := Nat.mul_mod_right 2 a
  rw [v2]
  simp [hne, hmod]

theorem v2_odd (a : Nat) (ha : a % 2 = 1) : v2 a = 0 := by
  by_cases h0 : a = 0
  · subst a
    simp at ha
  · rw [v2]
    simp [h0, ha]

theorem v2_even_pos (a : Nat) (ha : 0 < a) (heven : a % 2 = 0) : v2 a = v2 (a / 2) + 1 := by
  have hne : a ≠ 0 := by omega
  rw [v2]
  simp [hne, heven]

theorem v2_mul_pos (a b : Nat) (ha : 0 < a) (hb : 0 < b) :
    v2 (a * b) = v2 a + v2 b := by
  have main : ∀ n a b, a + b = n → 0 < a → 0 < b →
      v2 (a * b) = v2 a + v2 b := by
    intro n
    induction n using Nat.strongRecOn with
    | ind n ih =>
      intro a b hn ha hb
      by_cases hea : a % 2 = 0
      · rcases Nat.dvd_of_mod_eq_zero hea with ⟨a', ha'⟩
        have ha'pos : 0 < a' := by omega
        have hsum : a' + b < n := by omega
        have hrec := ih (a' + b) hsum a' b rfl ha'pos hb
        have hab : a * b = 2 * (a' * b) := by rw [ha']; exact Nat.mul_assoc 2 a' b
        have hva : v2 a = v2 a' + 1 := by rw [ha']; exact v2_double a' ha'pos
        rw [hva, hab, v2_double (a' * b) (Nat.mul_pos ha'pos hb), hrec]
        omega
      · have haodd : a % 2 = 1 := by have := Nat.mod_two_eq_zero_or_one a; omega
        have hvA : v2 a = 0 := v2_odd a haodd
        by_cases heb : b % 2 = 0
        · rcases Nat.dvd_of_mod_eq_zero heb with ⟨b', hb'⟩
          have hb'pos : 0 < b' := by omega
          have hsum : a + b' < n := by omega
          have hrec := ih (a + b') hsum a b' rfl ha hb'pos
          have hab : a * b = 2 * (a * b') := by
            rw [hb']
            rw [← Nat.mul_assoc a 2 b', Nat.mul_comm a 2, Nat.mul_assoc]
          have hvb : v2 b = v2 b' + 1 := by rw [hb']; exact v2_double b' hb'pos
          rw [hvA, hvb, hab, v2_double (a * b') (Nat.mul_pos ha hb'pos), hrec]
          omega
        · have hbodd : b % 2 = 1 := by have := Nat.mod_two_eq_zero_or_one b; omega
          have hvB : v2 b = 0 := v2_odd b hbodd
          have hmod : (a * b) % 2 = 1 := by
            rw [Nat.mul_mod, haodd, hbodd]
          have hvAB : v2 (a * b) = 0 := v2_odd (a * b) hmod
          rw [hvAB, hvA, hvB]
          omega
  exact main (a + b) a b rfl ha hb

-- Nonzero instance: the 2-adic valuation is positive-additive and not identically zero.
theorem v2_two : v2 2 = 1 := by
  have h : (2 : Nat) = 2 * 1 := by omega
  rw [h, v2_double 1 (by omega), v2_odd 1 (by decide)]
  omega

theorem v2_three : v2 3 = 0 := by
  exact v2_odd 3 (by decide)

theorem kernel2_v2_pair : kernel2 v2 [2, 3] = 2 := by
  have hadd : ∀ a b : Nat, 0 < a → 0 < b → v2 (a * b) = v2 a + v2 b :=
    fun a b ha hb => v2_mul_pos a b ha hb
  have h := kernel2_pair v2 2 3 (by omega) (by omega) hadd
  rw [h, v2_two]
  omega

-- ===== Rank 3: exact vanishing of the second-order signed kernel =====

theorem rank3_A (w : Nat → Int) (q1 q2 q3 : Nat)
    (h1 : 2 ≤ q1) (h12 : q1 < q2) (h23 : q2 < q3) (hA : q1 * q2 < q3)
    (hw : ∀ a b, 0 < a → 0 < b → w (a * b) = w a + w b) :
    kernel2 w [q1, q2, q3] = 0 := by
  simp only [kernel2, upperW, upperMu, subsets, List.prod, List.foldr_cons, List.foldr_nil,
    List.map_cons, List.map_nil, List.cons_append, List.nil_append, Nat.mul_one]
  have hq1 : 0 < q1 := by omega
  have hq2 : 0 < q2 := by omega
  have hq3 : 0 < q3 := by omega
  have h23pos : 0 < q2 * q3 := Nat.mul_pos hq2 hq3
  have hPpos : 0 < q1 * (q2 * q3) := Nat.mul_pos hq1 h23pos
  have hPgt1 : 1 < q1 * (q2 * q3) := by
    have hle : q1 ≤ q1 * (q2 * q3) := Nat.le_mul_of_pos_right q1 h23pos
    omega
  have c1 : ¬ q1 * (q2 * q3) < 1 := by omega
  have c2 : q1 * (q2 * q3) < q3 * q3 := by
    have hm := Nat.mul_lt_mul_of_pos_right hA hq3
    calc q1 * (q2 * q3) = q1 * q2 * q3 := by rw [Nat.mul_assoc]
      _ < q3 * q3 := hm
  have c3 : ¬ q1 * (q2 * q3) < q2 * q2 := by
    have hp1 : q2 * q2 < q2 * q3 := Nat.mul_lt_mul_of_pos_left h23 hq2
    have hq1ge : 1 ≤ q1 := by omega
    have hp2 : q2 * q3 ≤ q1 * (q2 * q3) := by
      have h := Nat.mul_le_mul_right (q2 * q3) hq1ge
      simpa using h
    omega
  have c4 : q1 * (q2 * q3) < q2 * q3 * (q2 * q3) := by
    have hq1lt : q1 < q2 * q3 := by
      have hle : q2 ≤ q2 * q3 := Nat.le_mul_of_pos_right q2 hq3
      omega
    have hm := Nat.mul_lt_mul_of_pos_right hq1lt h23pos
    exact hm
  have c5 : ¬ q1 * (q2 * q3) < q1 * q1 := by
    have hq1sq : q1 * q1 < q1 * q2 := Nat.mul_lt_mul_of_pos_left h12 hq1
    have hq1q2pos : 0 < q1 * q2 := Nat.mul_pos hq1 hq2
    have hq3gt1 : 1 < q3 := by omega
    have hlt : q1 * q2 < q1 * q2 * q3 := by
      have h := Nat.mul_lt_mul_of_pos_left hq3gt1 hq1q2pos
      simpa using h
    have heq : q1 * q2 * q3 = q1 * (q2 * q3) := by rw [Nat.mul_assoc]
    omega
  have c6 : q1 * (q2 * q3) < q1 * q3 * (q1 * q3) := by
    have hq1q3pos : 0 < q1 * q3 := Nat.mul_pos hq1 hq3
    have hq2lt : q2 < q1 * q3 := by
      have hge1 : 1 ≤ q1 := by omega
      have hle : q3 ≤ q1 * q3 := by
        have h := Nat.mul_le_mul_right q3 hge1
        simpa using h
      omega
    have hm := Nat.mul_lt_mul_of_pos_right hq2lt hq1q3pos
    have heq : q1 * (q2 * q3) = q2 * (q1 * q3) := by ac_rfl
    rw [heq]
    exact hm
  have c7 : ¬ q1 * (q2 * q3) < q1 * q2 * (q1 * q2) := by
    have hq1q2pos : 0 < q1 * q2 := Nat.mul_pos hq1 hq2
    have hm : q1 * q2 * (q1 * q2) < q3 * (q1 * q2) :=
      Nat.mul_lt_mul_of_pos_right hA hq1q2pos
    rw [Nat.mul_comm q3 (q1 * q2)] at hm
    have heq : q1 * (q2 * q3) = q1 * q2 * q3 := by rw [Nat.mul_assoc]
    rw [heq]
    omega
  have c8 : q1 * (q2 * q3) < q1 * (q2 * q3) * (q1 * (q2 * q3)) := by
    have hm := Nat.mul_lt_mul_of_pos_right hPgt1 hPpos
    simpa using hm
  simp only [c1, c2, c3, c4, c5, c6, c7, c8, ite_true, ite_false]
  simp only [hw q2 q3 (by omega) (by omega), hw q1 q3 (by omega) (by omega),
    hw q1 (q2 * q3) (by omega) (by omega)]
  simp
  omega

theorem rank3_B (w : Nat → Int) (q1 q2 q3 : Nat)
    (h1 : 2 ≤ q1) (h12 : q1 < q2) (h23 : q2 < q3) (hB : q3 < q1 * q2)
    (hw : ∀ a b, 0 < a → 0 < b → w (a * b) = w a + w b) :
    kernel2 w [q1, q2, q3] = 0 := by
  simp only [kernel2, upperW, upperMu, subsets, List.prod, List.foldr_cons, List.foldr_nil,
    List.map_cons, List.map_nil, List.cons_append, List.nil_append, Nat.mul_one]
  have hq1 : 0 < q1 := by omega
  have hq2 : 0 < q2 := by omega
  have hq3 : 0 < q3 := by omega
  have h23pos : 0 < q2 * q3 := Nat.mul_pos hq2 hq3
  have hPpos : 0 < q1 * (q2 * q3) := Nat.mul_pos hq1 h23pos
  have hPgt1 : 1 < q1 * (q2 * q3) := by
    have hle : q1 ≤ q1 * (q2 * q3) := Nat.le_mul_of_pos_right q1 h23pos
    omega
  have c1 : ¬ q1 * (q2 * q3) < 1 := by omega
  have c2 : ¬ q1 * (q2 * q3) < q3 * q3 := by
    have hm : q3 * q3 < q3 * (q1 * q2) := Nat.mul_lt_mul_of_pos_left hB hq3
    have heq : q1 * (q2 * q3) = q3 * (q1 * q2) := by ac_rfl
    omega
  have c3 : ¬ q1 * (q2 * q3) < q2 * q2 := by
    have hp1 : q2 * q2 < q2 * q3 := Nat.mul_lt_mul_of_pos_left h23 hq2
    have hq1ge : 1 ≤ q1 := by omega
    have hp2 : q2 * q3 ≤ q1 * (q2 * q3) := by
      have h := Nat.mul_le_mul_right (q2 * q3) hq1ge
      simpa using h
    omega
  have c4 : q1 * (q2 * q3) < q2 * q3 * (q2 * q3) := by
    have hq1lt : q1 < q2 * q3 := by
      have hle : q2 ≤ q2 * q3 := Nat.le_mul_of_pos_right q2 hq3
      omega
    exact Nat.mul_lt_mul_of_pos_right hq1lt h23pos
  have c5 : ¬ q1 * (q2 * q3) < q1 * q1 := by
    have hq1sq : q1 * q1 < q1 * q2 := Nat.mul_lt_mul_of_pos_left h12 hq1
    have hq1q2pos : 0 < q1 * q2 := Nat.mul_pos hq1 hq2
    have hq3gt1 : 1 < q3 := by omega
    have hlt : q1 * q2 < q1 * q2 * q3 := by
      have h := Nat.mul_lt_mul_of_pos_left hq3gt1 hq1q2pos
      simpa using h
    have heq : q1 * q2 * q3 = q1 * (q2 * q3) := by rw [Nat.mul_assoc]
    omega
  have c6 : q1 * (q2 * q3) < q1 * q3 * (q1 * q3) := by
    have hq1q3pos : 0 < q1 * q3 := Nat.mul_pos hq1 hq3
    have hq2lt : q2 < q1 * q3 := by
      have hge1 : 1 ≤ q1 := by omega
      have hle : q3 ≤ q1 * q3 := by
        have h := Nat.mul_le_mul_right q3 hge1
        simpa using h
      omega
    have hm := Nat.mul_lt_mul_of_pos_right hq2lt hq1q3pos
    have heq : q1 * (q2 * q3) = q2 * (q1 * q3) := by ac_rfl
    rw [heq]
    exact hm
  have c7 : q1 * (q2 * q3) < q1 * q2 * (q1 * q2) := by
    have hq1q2pos : 0 < q1 * q2 := Nat.mul_pos hq1 hq2
    have hm : q3 * (q1 * q2) < q1 * q2 * (q1 * q2) :=
      Nat.mul_lt_mul_of_pos_right hB hq1q2pos
    have heq : q1 * (q2 * q3) = q3 * (q1 * q2) := by ac_rfl
    rw [heq]
    exact hm
  have c8 : q1 * (q2 * q3) < q1 * (q2 * q3) * (q1 * (q2 * q3)) := by
    have hm := Nat.mul_lt_mul_of_pos_right hPgt1 hPpos
    simpa using hm
  simp only [c1, c2, c3, c4, c5, c6, c7, c8, ite_true, ite_false]
  simp only [hw q2 q3 (by omega) (by omega), hw q1 q3 (by omega) (by omega),
    hw q1 q2 (by omega) (by omega), hw q1 (q2 * q3) (by omega) (by omega)]
  simp
  omega

theorem rank3_C (w : Nat → Int) (q1 q2 q3 : Nat)
    (h1 : 2 ≤ q1) (h12 : q1 < q2) (h23 : q2 < q3) (hE : q3 = q1 * q2)
    (hw : ∀ a b, 0 < a → 0 < b → w (a * b) = w a + w b) :
    kernel2 w [q1, q2, q3] = 0 := by
  simp only [kernel2, upperW, upperMu, subsets, List.prod, List.foldr_cons, List.foldr_nil,
    List.map_cons, List.map_nil, List.cons_append, List.nil_append, Nat.mul_one]
  have hq1 : 0 < q1 := by omega
  have hq2 : 0 < q2 := by omega
  have hq3 : 0 < q3 := by omega
  have h23pos : 0 < q2 * q3 := Nat.mul_pos hq2 hq3
  have hPpos : 0 < q1 * (q2 * q3) := Nat.mul_pos hq1 h23pos
  have hPgt1 : 1 < q1 * (q2 * q3) := by
    have hle : q1 ≤ q1 * (q2 * q3) := Nat.le_mul_of_pos_right q1 h23pos
    omega
  have hPq3 : q1 * (q2 * q3) = q3 * q3 := by
    calc q1 * (q2 * q3) = q1 * q2 * q3 := by rw [Nat.mul_assoc]
      _ = q3 * q3 := by rw [hE]
  have c1 : ¬ q1 * (q2 * q3) < 1 := by omega
  have c2 : ¬ q1 * (q2 * q3) < q3 * q3 := by omega
  have c3 : ¬ q1 * (q2 * q3) < q2 * q2 := by
    have hp1 : q2 * q2 < q2 * q3 := Nat.mul_lt_mul_of_pos_left h23 hq2
    have hq1ge : 1 ≤ q1 := by omega
    have hp2 : q2 * q3 ≤ q1 * (q2 * q3) := by
      have h := Nat.mul_le_mul_right (q2 * q3) hq1ge
      simpa using h
    omega
  have c4 : q1 * (q2 * q3) < q2 * q3 * (q2 * q3) := by
    have hq1lt : q1 < q2 * q3 := by
      have hle : q2 ≤ q2 * q3 := Nat.le_mul_of_pos_right q2 hq3
      omega
    exact Nat.mul_lt_mul_of_pos_right hq1lt h23pos
  have c5 : ¬ q1 * (q2 * q3) < q1 * q1 := by
    have hq1sq : q1 * q1 < q1 * q2 := Nat.mul_lt_mul_of_pos_left h12 hq1
    have hq1q2pos : 0 < q1 * q2 := Nat.mul_pos hq1 hq2
    have hq3gt1 : 1 < q3 := by omega
    have hlt : q1 * q2 < q1 * q2 * q3 := by
      have h := Nat.mul_lt_mul_of_pos_left hq3gt1 hq1q2pos
      simpa using h
    have heq : q1 * q2 * q3 = q1 * (q2 * q3) := by rw [Nat.mul_assoc]
    omega
  have c6 : q1 * (q2 * q3) < q1 * q3 * (q1 * q3) := by
    have hq1q3pos : 0 < q1 * q3 := Nat.mul_pos hq1 hq3
    have hq2lt : q2 < q1 * q3 := by
      have hge1 : 1 ≤ q1 := by omega
      have hle : q3 ≤ q1 * q3 := by
        have h := Nat.mul_le_mul_right q3 hge1
        simpa using h
      omega
    have hm := Nat.mul_lt_mul_of_pos_right hq2lt hq1q3pos
    have heq : q1 * (q2 * q3) = q2 * (q1 * q3) := by ac_rfl
    rw [heq]
    exact hm
  have c7 : ¬ q1 * (q2 * q3) < q1 * q2 * (q1 * q2) := by
    rw [← hE]
    omega
  have c8 : q1 * (q2 * q3) < q1 * (q2 * q3) * (q1 * (q2 * q3)) := by
    have hm := Nat.mul_lt_mul_of_pos_right hPgt1 hPpos
    simpa using hm
  have hw3 : w q3 = w q1 + w q2 := by
    rw [hE]
    exact hw q1 q2 (by omega) (by omega)
  simp only [c1, c2, c3, c4, c5, c6, c7, c8, ite_true, ite_false]
  simp only [hw q2 q3 (by omega) (by omega), hw q1 q3 (by omega) (by omega),
    hw q1 (q2 * q3) (by omega) (by omega), hw3]
  simp
  omega

theorem kernel2_rank3 (w : Nat → Int) (q1 q2 q3 : Nat)
    (h1 : 2 ≤ q1) (h12 : q1 < q2) (h23 : q2 < q3)
    (hw : ∀ a b, 0 < a → 0 < b → w (a * b) = w a + w b) :
    kernel2 w [q1, q2, q3] = 0 := by
  by_cases hlt : q3 < q1 * q2
  · exact rank3_B w q1 q2 q3 h1 h12 h23 hlt hw
  · by_cases heq : q3 = q1 * q2
    · exact rank3_C w q1 q2 q3 h1 h12 h23 heq hw
    · exact rank3_A w q1 q2 q3 h1 h12 h23 (by omega) hw

theorem rank4_diff (w : Nat → Int) (q1 q2 q3 q4 : Nat)
    (h1 : 2 ≤ q1) (h12 : q1 < q2) (h23 : q2 < q3) (h34 : q3 < q4)
    (hw : ∀ a b, 0 < a → 0 < b → w (a * b) = w a + w b)
    (hq4 : q4 < q1 * (q2 * q3)) (hgt : q2 * q3 < q1 * q4) :
    kernel2 w [q1, q2, q3, q4] = 2 * w q4 - 2 * w (q1 * (q2 * q3)) := by
  simp only [kernel2, upperW, upperMu, subsets, List.prod, List.foldr_cons, List.foldr_nil,
    List.map_cons, List.map_nil, List.cons_append, List.nil_append, Nat.mul_one]
  have hq1 : 0 < q1 := by omega
  have hq2 : 0 < q2 := by omega
  have hq3 : 0 < q3 := by omega
  have hq4p : 0 < q4 := by omega
  have h24 : q2 < q4 := by omega
  have h13 : q1 < q3 := by omega
  have h23p : 0 < q2 * q3 := Nat.mul_pos hq2 hq3
  have h34p : 0 < q3 * q4 := Nat.mul_pos hq3 hq4p
  have hQp : 0 < q1 * (q2 * q3) := Nat.mul_pos hq1 h23p
  have hq1q4p : 0 < q1 * q4 := Nat.mul_pos hq1 hq4p
  have hq1q3p : 0 < q1 * q3 := Nat.mul_pos hq1 hq3
  have h24p : 0 < q2 * q4 := Nat.mul_pos hq2 hq4p
  have hq2q4p : 0 < q2 * q4 := h24p
  have hPp : 0 < q1 * (q2 * (q3 * q4)) :=
    Nat.mul_pos hq1 (Nat.mul_pos hq2 h34p)
  have hd_right_pos : 0 < q2 * (q3 * q4) := Nat.mul_pos hq2 h34p
  have hPge2 : 2 ≤ q1 * (q2 * (q3 * q4)) := by
    have hle : q1 ≤ q1 * (q2 * (q3 * q4)) := Nat.le_mul_of_pos_right q1 hd_right_pos
    omega
  have hPgt1 : 1 < q1 * (q2 * (q3 * q4)) := by omega
  -- 1: d = 1
  have c1 : ¬ q1 * (q2 * (q3 * q4)) < 1 := by omega
  -- 2: d = q4, kept iff q1*q2*q3 < q4
  have hc2 : (q1 * (q2 * (q3 * q4)) < q4 * q4) ↔ q1 * (q2 * q3) < q4 := by
    rw [show q1 * (q2 * (q3 * q4)) = (q1 * (q2 * q3)) * q4 by ac_rfl]
    exact Nat.mul_lt_mul_right hq4p
  have c2 : ¬ q1 * (q2 * (q3 * q4)) < q4 * q4 := by rw [hc2]; omega
  -- 3: d = q3, never kept
  have hc3 : (q1 * (q2 * (q3 * q4)) < q3 * q3) ↔ q1 * (q2 * q4) < q3 := by
    rw [show q1 * (q2 * (q3 * q4)) = (q1 * (q2 * q4)) * q3 by ac_rfl]
    exact Nat.mul_lt_mul_right hq3
  have c3 : ¬ q1 * (q2 * (q3 * q4)) < q3 * q3 := by
    rw [hc3]
    have hle : q4 ≤ q2 * q4 := Nat.le_mul_of_pos_left q4 hq2
    have hle2 : q4 ≤ q1 * (q2 * q4) := by
      have h := Nat.le_mul_of_pos_left (q2 * q4) hq1
      omega
    omega
  -- 4: d = q3*q4, always kept
  have hc4 : (q1 * (q2 * (q3 * q4)) < (q3 * q4) * (q3 * q4)) ↔ q1 * q2 < q3 * q4 := by
    rw [show q1 * (q2 * (q3 * q4)) = (q1 * q2) * (q3 * q4) by ac_rfl]
    exact Nat.mul_lt_mul_right h34p
  have hprod14 : q1 * q2 < q3 * q4 := by
    have hA : q1 * q2 < q3 * q2 := Nat.mul_lt_mul_of_pos_right h13 hq2
    have hB : q3 * q2 < q3 * q4 := by
      simpa [Nat.mul_comm] using Nat.mul_lt_mul_of_pos_left h24 hq3
    exact Nat.lt_trans hA hB
  have c4 : q1 * (q2 * (q3 * q4)) < (q3 * q4) * (q3 * q4) := by rw [hc4]; exact hprod14
  -- 5: d = q2, never kept
  have hc5 : (q1 * (q2 * (q3 * q4)) < q2 * q2) ↔ q1 * (q3 * q4) < q2 := by
    rw [show q1 * (q2 * (q3 * q4)) = (q1 * (q3 * q4)) * q2 by ac_rfl]
    exact Nat.mul_lt_mul_right hq2
  have c5 : ¬ q1 * (q2 * (q3 * q4)) < q2 * q2 := by
    rw [hc5]
    have hle : q2 ≤ q2 * (q3 * q4) := Nat.le_mul_of_pos_right q2 h34p
    have hle3 : q4 ≤ q3 * q4 := Nat.le_mul_of_pos_left q4 hq3
    have hle2 : q3 * q4 ≤ q1 * (q3 * q4) := Nat.le_mul_of_pos_left (q3 * q4) hq1
    omega
  -- 6: d = q2*q4, always kept
  have hc6 : (q1 * (q2 * (q3 * q4)) < (q2 * q4) * (q2 * q4)) ↔ q1 * q3 < q2 * q4 := by
    rw [show q1 * (q2 * (q3 * q4)) = (q1 * q3) * (q2 * q4) by ac_rfl]
    exact Nat.mul_lt_mul_right hq2q4p
  have hprod13 : q1 * q3 < q2 * q4 := by
    have hA : q1 * q3 < q2 * q3 := Nat.mul_lt_mul_of_pos_right h12 hq3
    have hB : q2 * q3 < q2 * q4 := Nat.mul_lt_mul_of_pos_left h34 hq2
    exact Nat.lt_trans hA hB
  have c6 : q1 * (q2 * (q3 * q4)) < (q2 * q4) * (q2 * q4) := by rw [hc6]; exact hprod13
  -- 7: d = q2*q3, kept iff q1*q4 < q2*q3 (false here)
  have hc7 : (q1 * (q2 * (q3 * q4)) < (q2 * q3) * (q2 * q3)) ↔ q1 * q4 < q2 * q3 := by
    rw [show q1 * (q2 * (q3 * q4)) = (q1 * q4) * (q2 * q3) by ac_rfl]
    exact Nat.mul_lt_mul_right h23p
  have c7 : ¬ q1 * (q2 * (q3 * q4)) < (q2 * q3) * (q2 * q3) := by rw [hc7]; omega
  -- 8: d = q2*(q3*q4), always kept
  have hc8 : (q1 * (q2 * (q3 * q4)) < (q2 * (q3 * q4)) * (q2 * (q3 * q4))) ↔
      q1 < q2 * (q3 * q4) := by
    rw [show q1 * (q2 * (q3 * q4)) = q1 * (q2 * (q3 * q4)) by rfl]
    exact Nat.mul_lt_mul_right hd_right_pos
  have c8 : q1 * (q2 * (q3 * q4)) < (q2 * (q3 * q4)) * (q2 * (q3 * q4)) := by
    rw [hc8]
    have hle : q2 ≤ q2 * (q3 * q4) := Nat.le_mul_of_pos_right q2 h34p
    omega
  -- 9: d = q1, never kept
  have hc9 : (q1 * (q2 * (q3 * q4)) < q1 * q1) ↔ q2 * (q3 * q4) < q1 := by
    rw [show q1 * (q2 * (q3 * q4)) = (q2 * (q3 * q4)) * q1 by ac_rfl]
    exact Nat.mul_lt_mul_right hq1
  have c9 : ¬ q1 * (q2 * (q3 * q4)) < q1 * q1 := by
    rw [hc9]
    have hle : q2 ≤ q2 * (q3 * q4) := Nat.le_mul_of_pos_right q2 h34p
    omega
  -- 10: d = q1*q4, kept iff q2*q3 < q1*q4 (true here)
  have hc10 : (q1 * (q2 * (q3 * q4)) < (q1 * q4) * (q1 * q4)) ↔ q2 * q3 < q1 * q4 := by
    rw [show q1 * (q2 * (q3 * q4)) = (q2 * q3) * (q1 * q4) by ac_rfl]
    exact Nat.mul_lt_mul_right hq1q4p
  have c10 : q1 * (q2 * (q3 * q4)) < (q1 * q4) * (q1 * q4) := by rw [hc10]; exact hgt
  -- 11: d = q1*q3, never kept
  have hc11 : (q1 * (q2 * (q3 * q4)) < (q1 * q3) * (q1 * q3)) ↔ q2 * q4 < q1 * q3 := by
    rw [show q1 * (q2 * (q3 * q4)) = (q2 * q4) * (q1 * q3) by ac_rfl]
    exact Nat.mul_lt_mul_right hq1q3p
  have c11 : ¬ q1 * (q2 * (q3 * q4)) < (q1 * q3) * (q1 * q3) := by rw [hc11]; omega
  -- 12: d = q1*(q3*q4), always kept
  have hc12 : (q1 * (q2 * (q3 * q4)) < (q1 * (q3 * q4)) * (q1 * (q3 * q4))) ↔
      q2 < q1 * (q3 * q4) := by
    rw [show q1 * (q2 * (q3 * q4)) = q2 * (q1 * (q3 * q4)) by ac_rfl]
    exact Nat.mul_lt_mul_right (Nat.mul_pos hq1 h34p)
  have c12 : q1 * (q2 * (q3 * q4)) < (q1 * (q3 * q4)) * (q1 * (q3 * q4)) := by
    rw [hc12]
    have h34ge : q4 ≤ q3 * q4 := Nat.le_mul_of_pos_left q4 hq3
    have h1ge : q3 * q4 ≤ q1 * (q3 * q4) := Nat.le_mul_of_pos_left (q3 * q4) hq1
    omega
  -- 13: d = q1*q2, never kept
  have hc13 : (q1 * (q2 * (q3 * q4)) < (q1 * q2) * (q1 * q2)) ↔ q3 * q4 < q1 * q2 := by
    rw [show q1 * (q2 * (q3 * q4)) = (q3 * q4) * (q1 * q2) by ac_rfl]
    exact Nat.mul_lt_mul_right (Nat.mul_pos hq1 hq2)
  have c13 : ¬ q1 * (q2 * (q3 * q4)) < (q1 * q2) * (q1 * q2) := by rw [hc13]; omega
  -- 14: d = q1*(q2*q4), always kept
  have hc14 : (q1 * (q2 * (q3 * q4)) < (q1 * (q2 * q4)) * (q1 * (q2 * q4))) ↔
      q3 < q1 * (q2 * q4) := by
    rw [show q1 * (q2 * (q3 * q4)) = q3 * (q1 * (q2 * q4)) by ac_rfl]
    exact Nat.mul_lt_mul_right (Nat.mul_pos hq1 h24p)
  have c14 : q1 * (q2 * (q3 * q4)) < (q1 * (q2 * q4)) * (q1 * (q2 * q4)) := by
    rw [hc14]
    have hge : q4 ≤ q2 * q4 := Nat.le_mul_of_pos_left q4 hq2
    have h24le : q2 * q4 ≤ q1 * (q2 * q4) := Nat.le_mul_of_pos_left (q2 * q4) hq1
    omega
  -- 15: d = q1*(q2*q3), kept iff q4 < q1*(q2*q3) (true here)
  have hc15 : (q1 * (q2 * (q3 * q4)) <
      (q1 * (q2 * q3)) * (q1 * (q2 * q3))) ↔ q4 < q1 * (q2 * q3) := by
    rw [show q1 * (q2 * (q3 * q4)) = q4 * (q1 * (q2 * q3)) by ac_rfl]
    exact Nat.mul_lt_mul_right hQp
  have c15 : q1 * (q2 * (q3 * q4)) <
      (q1 * (q2 * q3)) * (q1 * (q2 * q3)) := by rw [hc15]; exact hq4
  -- 16: d = P, always kept
  have c16 : q1 * (q2 * (q3 * q4)) <
      (q1 * (q2 * (q3 * q4))) * (q1 * (q2 * (q3 * q4))) := by
    have hm := Nat.mul_lt_mul_of_pos_right hPgt1 hPp
    simpa using hm
  simp only [c1, c2, c3, c4, c5, c6, c7, c8, c9, c10, c11, c12, c13, c14, c15, c16,
    ite_true, ite_false]
  simp only [hw q3 q4 (by omega) (by omega), hw q2 q4 (by omega) (by omega),
    hw q2 (q3 * q4) (by omega) (by omega), hw q1 q4 (by omega) (by omega),
    hw q1 (q3 * q4) (by omega) (by omega), hw q1 (q2 * q4) (by omega) (by omega),
    hw q2 q3 (by omega) (by omega), hw q1 (q2 * q3) (by omega) (by omega), hw q1 (q2 * (q3 * q4)) (by omega) (by omega)]
  simp
  omega


theorem rank4_neg_strict (w : Nat → Int) (q1 q2 q3 q4 : Nat)
    (h1 : 2 ≤ q1) (h12 : q1 < q2) (h23 : q2 < q3) (h34 : q3 < q4)
    (hw : ∀ a b, 0 < a → 0 < b → w (a * b) = w a + w b)
    (hq4 : q4 < q1 * (q2 * q3)) (hlt : q1 * q4 < q2 * q3) :
    kernel2 w [q1, q2, q3, q4] = -4 * w q1 := by
  simp only [kernel2, upperW, upperMu, subsets, List.prod, List.foldr_cons, List.foldr_nil,
    List.map_cons, List.map_nil, List.cons_append, List.nil_append, Nat.mul_one]
  have hq1 : 0 < q1 := by omega
  have hq2 : 0 < q2 := by omega
  have hq3 : 0 < q3 := by omega
  have hq4p : 0 < q4 := by omega
  have h24 : q2 < q4 := by omega
  have h13 : q1 < q3 := by omega
  have h23p : 0 < q2 * q3 := Nat.mul_pos hq2 hq3
  have h34p : 0 < q3 * q4 := Nat.mul_pos hq3 hq4p
  have hQp : 0 < q1 * (q2 * q3) := Nat.mul_pos hq1 h23p
  have hq1q4p : 0 < q1 * q4 := Nat.mul_pos hq1 hq4p
  have hq1q3p : 0 < q1 * q3 := Nat.mul_pos hq1 hq3
  have h24p : 0 < q2 * q4 := Nat.mul_pos hq2 hq4p
  have hq2q4p : 0 < q2 * q4 := h24p
  have hPp : 0 < q1 * (q2 * (q3 * q4)) :=
    Nat.mul_pos hq1 (Nat.mul_pos hq2 h34p)
  have hd_right_pos : 0 < q2 * (q3 * q4) := Nat.mul_pos hq2 h34p
  have hPge2 : 2 ≤ q1 * (q2 * (q3 * q4)) := by
    have hle : q1 ≤ q1 * (q2 * (q3 * q4)) := Nat.le_mul_of_pos_right q1 hd_right_pos
    omega
  have hPgt1 : 1 < q1 * (q2 * (q3 * q4)) := by omega
  -- 1: d = 1
  have c1 : ¬ q1 * (q2 * (q3 * q4)) < 1 := by omega
  -- 2: d = q4, kept iff q1*q2*q3 < q4
  have hc2 : (q1 * (q2 * (q3 * q4)) < q4 * q4) ↔ q1 * (q2 * q3) < q4 := by
    rw [show q1 * (q2 * (q3 * q4)) = (q1 * (q2 * q3)) * q4 by ac_rfl]
    exact Nat.mul_lt_mul_right hq4p
  have c2 : ¬ q1 * (q2 * (q3 * q4)) < q4 * q4 := by rw [hc2]; omega
  -- 3: d = q3, never kept
  have hc3 : (q1 * (q2 * (q3 * q4)) < q3 * q3) ↔ q1 * (q2 * q4) < q3 := by
    rw [show q1 * (q2 * (q3 * q4)) = (q1 * (q2 * q4)) * q3 by ac_rfl]
    exact Nat.mul_lt_mul_right hq3
  have c3 : ¬ q1 * (q2 * (q3 * q4)) < q3 * q3 := by
    rw [hc3]
    have hle : q4 ≤ q2 * q4 := Nat.le_mul_of_pos_left q4 hq2
    have hle2 : q4 ≤ q1 * (q2 * q4) := by
      have h := Nat.le_mul_of_pos_left (q2 * q4) hq1
      omega
    omega
  -- 4: d = q3*q4, always kept
  have hc4 : (q1 * (q2 * (q3 * q4)) < (q3 * q4) * (q3 * q4)) ↔ q1 * q2 < q3 * q4 := by
    rw [show q1 * (q2 * (q3 * q4)) = (q1 * q2) * (q3 * q4) by ac_rfl]
    exact Nat.mul_lt_mul_right h34p
  have hprod14 : q1 * q2 < q3 * q4 := by
    have hA : q1 * q2 < q3 * q2 := Nat.mul_lt_mul_of_pos_right h13 hq2
    have hB : q3 * q2 < q3 * q4 := by
      simpa [Nat.mul_comm] using Nat.mul_lt_mul_of_pos_left h24 hq3
    exact Nat.lt_trans hA hB
  have c4 : q1 * (q2 * (q3 * q4)) < (q3 * q4) * (q3 * q4) := by rw [hc4]; exact hprod14
  -- 5: d = q2, never kept
  have hc5 : (q1 * (q2 * (q3 * q4)) < q2 * q2) ↔ q1 * (q3 * q4) < q2 := by
    rw [show q1 * (q2 * (q3 * q4)) = (q1 * (q3 * q4)) * q2 by ac_rfl]
    exact Nat.mul_lt_mul_right hq2
  have c5 : ¬ q1 * (q2 * (q3 * q4)) < q2 * q2 := by
    rw [hc5]
    have hle : q2 ≤ q2 * (q3 * q4) := Nat.le_mul_of_pos_right q2 h34p
    have hle3 : q4 ≤ q3 * q4 := Nat.le_mul_of_pos_left q4 hq3
    have hle2 : q3 * q4 ≤ q1 * (q3 * q4) := Nat.le_mul_of_pos_left (q3 * q4) hq1
    omega
  -- 6: d = q2*q4, always kept
  have hc6 : (q1 * (q2 * (q3 * q4)) < (q2 * q4) * (q2 * q4)) ↔ q1 * q3 < q2 * q4 := by
    rw [show q1 * (q2 * (q3 * q4)) = (q1 * q3) * (q2 * q4) by ac_rfl]
    exact Nat.mul_lt_mul_right hq2q4p
  have hprod13 : q1 * q3 < q2 * q4 := by
    have hA : q1 * q3 < q2 * q3 := Nat.mul_lt_mul_of_pos_right h12 hq3
    have hB : q2 * q3 < q2 * q4 := Nat.mul_lt_mul_of_pos_left h34 hq2
    exact Nat.lt_trans hA hB
  have c6 : q1 * (q2 * (q3 * q4)) < (q2 * q4) * (q2 * q4) := by rw [hc6]; exact hprod13
  -- 7: d = q2*q3, kept because q1*q4 < q2*q3
  have hc7 : (q1 * (q2 * (q3 * q4)) < (q2 * q3) * (q2 * q3)) ↔ q1 * q4 < q2 * q3 := by
    rw [show q1 * (q2 * (q3 * q4)) = (q1 * q4) * (q2 * q3) by ac_rfl]
    exact Nat.mul_lt_mul_right h23p
  have c7 : q1 * (q2 * (q3 * q4)) < (q2 * q3) * (q2 * q3) := by rw [hc7]; exact hlt
  -- 8: d = q2*(q3*q4), always kept
  have hc8 : (q1 * (q2 * (q3 * q4)) < (q2 * (q3 * q4)) * (q2 * (q3 * q4))) ↔
      q1 < q2 * (q3 * q4) := by
    rw [show q1 * (q2 * (q3 * q4)) = q1 * (q2 * (q3 * q4)) by rfl]
    exact Nat.mul_lt_mul_right hd_right_pos
  have c8 : q1 * (q2 * (q3 * q4)) < (q2 * (q3 * q4)) * (q2 * (q3 * q4)) := by
    rw [hc8]
    have hle : q2 ≤ q2 * (q3 * q4) := Nat.le_mul_of_pos_right q2 h34p
    omega
  -- 9: d = q1, never kept
  have hc9 : (q1 * (q2 * (q3 * q4)) < q1 * q1) ↔ q2 * (q3 * q4) < q1 := by
    rw [show q1 * (q2 * (q3 * q4)) = (q2 * (q3 * q4)) * q1 by ac_rfl]
    exact Nat.mul_lt_mul_right hq1
  have c9 : ¬ q1 * (q2 * (q3 * q4)) < q1 * q1 := by
    rw [hc9]
    have hle : q2 ≤ q2 * (q3 * q4) := Nat.le_mul_of_pos_right q2 h34p
    omega
  -- 10: d = q1*q4, not kept because q1*q4 < q2*q3
  have hc10 : (q1 * (q2 * (q3 * q4)) < (q1 * q4) * (q1 * q4)) ↔ q2 * q3 < q1 * q4 := by
    rw [show q1 * (q2 * (q3 * q4)) = (q2 * q3) * (q1 * q4) by ac_rfl]
    exact Nat.mul_lt_mul_right hq1q4p
  have c10 : ¬ q1 * (q2 * (q3 * q4)) < (q1 * q4) * (q1 * q4) := by rw [hc10]; omega
  -- 11: d = q1*q3, never kept
  have hc11 : (q1 * (q2 * (q3 * q4)) < (q1 * q3) * (q1 * q3)) ↔ q2 * q4 < q1 * q3 := by
    rw [show q1 * (q2 * (q3 * q4)) = (q2 * q4) * (q1 * q3) by ac_rfl]
    exact Nat.mul_lt_mul_right hq1q3p
  have c11 : ¬ q1 * (q2 * (q3 * q4)) < (q1 * q3) * (q1 * q3) := by rw [hc11]; omega
  -- 12: d = q1*(q3*q4), always kept
  have hc12 : (q1 * (q2 * (q3 * q4)) < (q1 * (q3 * q4)) * (q1 * (q3 * q4))) ↔
      q2 < q1 * (q3 * q4) := by
    rw [show q1 * (q2 * (q3 * q4)) = q2 * (q1 * (q3 * q4)) by ac_rfl]
    exact Nat.mul_lt_mul_right (Nat.mul_pos hq1 h34p)
  have c12 : q1 * (q2 * (q3 * q4)) < (q1 * (q3 * q4)) * (q1 * (q3 * q4)) := by
    rw [hc12]
    have h34ge : q4 ≤ q3 * q4 := Nat.le_mul_of_pos_left q4 hq3
    have h1ge : q3 * q4 ≤ q1 * (q3 * q4) := Nat.le_mul_of_pos_left (q3 * q4) hq1
    omega
  -- 13: d = q1*q2, never kept
  have hc13 : (q1 * (q2 * (q3 * q4)) < (q1 * q2) * (q1 * q2)) ↔ q3 * q4 < q1 * q2 := by
    rw [show q1 * (q2 * (q3 * q4)) = (q3 * q4) * (q1 * q2) by ac_rfl]
    exact Nat.mul_lt_mul_right (Nat.mul_pos hq1 hq2)
  have c13 : ¬ q1 * (q2 * (q3 * q4)) < (q1 * q2) * (q1 * q2) := by rw [hc13]; omega
  -- 14: d = q1*(q2*q4), always kept
  have hc14 : (q1 * (q2 * (q3 * q4)) < (q1 * (q2 * q4)) * (q1 * (q2 * q4))) ↔
      q3 < q1 * (q2 * q4) := by
    rw [show q1 * (q2 * (q3 * q4)) = q3 * (q1 * (q2 * q4)) by ac_rfl]
    exact Nat.mul_lt_mul_right (Nat.mul_pos hq1 h24p)
  have c14 : q1 * (q2 * (q3 * q4)) < (q1 * (q2 * q4)) * (q1 * (q2 * q4)) := by
    rw [hc14]
    have hge : q4 ≤ q2 * q4 := Nat.le_mul_of_pos_left q4 hq2
    have h24le : q2 * q4 ≤ q1 * (q2 * q4) := Nat.le_mul_of_pos_left (q2 * q4) hq1
    omega
  -- 15: d = q1*(q2*q3), kept iff q4 < q1*(q2*q3) (true here)
  have hc15 : (q1 * (q2 * (q3 * q4)) <
      (q1 * (q2 * q3)) * (q1 * (q2 * q3))) ↔ q4 < q1 * (q2 * q3) := by
    rw [show q1 * (q2 * (q3 * q4)) = q4 * (q1 * (q2 * q3)) by ac_rfl]
    exact Nat.mul_lt_mul_right hQp
  have c15 : q1 * (q2 * (q3 * q4)) <
      (q1 * (q2 * q3)) * (q1 * (q2 * q3)) := by rw [hc15]; exact hq4
  -- 16: d = P, always kept
  have c16 : q1 * (q2 * (q3 * q4)) <
      (q1 * (q2 * (q3 * q4))) * (q1 * (q2 * (q3 * q4))) := by
    have hm := Nat.mul_lt_mul_of_pos_right hPgt1 hPp
    simpa using hm
  simp only [c1, c2, c3, c4, c5, c6, c7, c8, c9, c10, c11, c12, c13, c14, c15, c16,
    ite_true, ite_false]
  simp only [hw q3 q4 (by omega) (by omega), hw q2 q4 (by omega) (by omega),
    hw q2 (q3 * q4) (by omega) (by omega),
    hw q1 (q3 * q4) (by omega) (by omega), hw q1 (q2 * q4) (by omega) (by omega),
    hw q2 q3 (by omega) (by omega), hw q1 (q2 * q3) (by omega) (by omega), hw q1 (q2 * (q3 * q4)) (by omega) (by omega)]
  simp
  omega

theorem rank4_neg_eq (w : Nat → Int) (q1 q2 q3 q4 : Nat)
    (h1 : 2 ≤ q1) (h12 : q1 < q2) (h23 : q2 < q3) (h34 : q3 < q4)
    (hw : ∀ a b, 0 < a → 0 < b → w (a * b) = w a + w b)
    (hq4 : q4 < q1 * (q2 * q3)) (heq : q1 * q4 = q2 * q3) :
    kernel2 w [q1, q2, q3, q4] = -4 * w q1 := by
  simp only [kernel2, upperW, upperMu, subsets, List.prod, List.foldr_cons, List.foldr_nil,
    List.map_cons, List.map_nil, List.cons_append, List.nil_append, Nat.mul_one]
  have hq1 : 0 < q1 := by omega
  have hq2 : 0 < q2 := by omega
  have hq3 : 0 < q3 := by omega
  have hq4p : 0 < q4 := by omega
  have h24 : q2 < q4 := by omega
  have h13 : q1 < q3 := by omega
  have h23p : 0 < q2 * q3 := Nat.mul_pos hq2 hq3
  have h34p : 0 < q3 * q4 := Nat.mul_pos hq3 hq4p
  have hQp : 0 < q1 * (q2 * q3) := Nat.mul_pos hq1 h23p
  have hq1q4p : 0 < q1 * q4 := Nat.mul_pos hq1 hq4p
  have hq1q3p : 0 < q1 * q3 := Nat.mul_pos hq1 hq3
  have h24p : 0 < q2 * q4 := Nat.mul_pos hq2 hq4p
  have hq2q4p : 0 < q2 * q4 := h24p
  have hPp : 0 < q1 * (q2 * (q3 * q4)) :=
    Nat.mul_pos hq1 (Nat.mul_pos hq2 h34p)
  have hd_right_pos : 0 < q2 * (q3 * q4) := Nat.mul_pos hq2 h34p
  have hPge2 : 2 ≤ q1 * (q2 * (q3 * q4)) := by
    have hle : q1 ≤ q1 * (q2 * (q3 * q4)) := Nat.le_mul_of_pos_right q1 hd_right_pos
    omega
  have hPgt1 : 1 < q1 * (q2 * (q3 * q4)) := by omega
  -- 1: d = 1
  have c1 : ¬ q1 * (q2 * (q3 * q4)) < 1 := by omega
  -- 2: d = q4, kept iff q1*q2*q3 < q4
  have hc2 : (q1 * (q2 * (q3 * q4)) < q4 * q4) ↔ q1 * (q2 * q3) < q4 := by
    rw [show q1 * (q2 * (q3 * q4)) = (q1 * (q2 * q3)) * q4 by ac_rfl]
    exact Nat.mul_lt_mul_right hq4p
  have c2 : ¬ q1 * (q2 * (q3 * q4)) < q4 * q4 := by rw [hc2]; omega
  -- 3: d = q3, never kept
  have hc3 : (q1 * (q2 * (q3 * q4)) < q3 * q3) ↔ q1 * (q2 * q4) < q3 := by
    rw [show q1 * (q2 * (q3 * q4)) = (q1 * (q2 * q4)) * q3 by ac_rfl]
    exact Nat.mul_lt_mul_right hq3
  have c3 : ¬ q1 * (q2 * (q3 * q4)) < q3 * q3 := by
    rw [hc3]
    have hle : q4 ≤ q2 * q4 := Nat.le_mul_of_pos_left q4 hq2
    have hle2 : q4 ≤ q1 * (q2 * q4) := by
      have h := Nat.le_mul_of_pos_left (q2 * q4) hq1
      omega
    omega
  -- 4: d = q3*q4, always kept
  have hc4 : (q1 * (q2 * (q3 * q4)) < (q3 * q4) * (q3 * q4)) ↔ q1 * q2 < q3 * q4 := by
    rw [show q1 * (q2 * (q3 * q4)) = (q1 * q2) * (q3 * q4) by ac_rfl]
    exact Nat.mul_lt_mul_right h34p
  have hprod14 : q1 * q2 < q3 * q4 := by
    have hA : q1 * q2 < q3 * q2 := Nat.mul_lt_mul_of_pos_right h13 hq2
    have hB : q3 * q2 < q3 * q4 := by
      simpa [Nat.mul_comm] using Nat.mul_lt_mul_of_pos_left h24 hq3
    exact Nat.lt_trans hA hB
  have c4 : q1 * (q2 * (q3 * q4)) < (q3 * q4) * (q3 * q4) := by rw [hc4]; exact hprod14
  -- 5: d = q2, never kept
  have hc5 : (q1 * (q2 * (q3 * q4)) < q2 * q2) ↔ q1 * (q3 * q4) < q2 := by
    rw [show q1 * (q2 * (q3 * q4)) = (q1 * (q3 * q4)) * q2 by ac_rfl]
    exact Nat.mul_lt_mul_right hq2
  have c5 : ¬ q1 * (q2 * (q3 * q4)) < q2 * q2 := by
    rw [hc5]
    have hle : q2 ≤ q2 * (q3 * q4) := Nat.le_mul_of_pos_right q2 h34p
    have hle3 : q4 ≤ q3 * q4 := Nat.le_mul_of_pos_left q4 hq3
    have hle2 : q3 * q4 ≤ q1 * (q3 * q4) := Nat.le_mul_of_pos_left (q3 * q4) hq1
    omega
  -- 6: d = q2*q4, always kept
  have hc6 : (q1 * (q2 * (q3 * q4)) < (q2 * q4) * (q2 * q4)) ↔ q1 * q3 < q2 * q4 := by
    rw [show q1 * (q2 * (q3 * q4)) = (q1 * q3) * (q2 * q4) by ac_rfl]
    exact Nat.mul_lt_mul_right hq2q4p
  have hprod13 : q1 * q3 < q2 * q4 := by
    have hA : q1 * q3 < q2 * q3 := Nat.mul_lt_mul_of_pos_right h12 hq3
    have hB : q2 * q3 < q2 * q4 := Nat.mul_lt_mul_of_pos_left h34 hq2
    exact Nat.lt_trans hA hB
  have c6 : q1 * (q2 * (q3 * q4)) < (q2 * q4) * (q2 * q4) := by rw [hc6]; exact hprod13
  -- 7: d = q2*q3, boundary q1*q4 = q2*q3 is not kept
  have hc7 : (q1 * (q2 * (q3 * q4)) < (q2 * q3) * (q2 * q3)) ↔ q1 * q4 < q2 * q3 := by
    rw [show q1 * (q2 * (q3 * q4)) = (q1 * q4) * (q2 * q3) by ac_rfl]
    exact Nat.mul_lt_mul_right h23p
  have c7 : ¬ q1 * (q2 * (q3 * q4)) < (q2 * q3) * (q2 * q3) := by rw [hc7]; omega
  -- 8: d = q2*(q3*q4), always kept
  have hc8 : (q1 * (q2 * (q3 * q4)) < (q2 * (q3 * q4)) * (q2 * (q3 * q4))) ↔
      q1 < q2 * (q3 * q4) := by
    rw [show q1 * (q2 * (q3 * q4)) = q1 * (q2 * (q3 * q4)) by rfl]
    exact Nat.mul_lt_mul_right hd_right_pos
  have c8 : q1 * (q2 * (q3 * q4)) < (q2 * (q3 * q4)) * (q2 * (q3 * q4)) := by
    rw [hc8]
    have hle : q2 ≤ q2 * (q3 * q4) := Nat.le_mul_of_pos_right q2 h34p
    omega
  -- 9: d = q1, never kept
  have hc9 : (q1 * (q2 * (q3 * q4)) < q1 * q1) ↔ q2 * (q3 * q4) < q1 := by
    rw [show q1 * (q2 * (q3 * q4)) = (q2 * (q3 * q4)) * q1 by ac_rfl]
    exact Nat.mul_lt_mul_right hq1
  have c9 : ¬ q1 * (q2 * (q3 * q4)) < q1 * q1 := by
    rw [hc9]
    have hle : q2 ≤ q2 * (q3 * q4) := Nat.le_mul_of_pos_right q2 h34p
    omega
  -- 10: d = q1*q4, boundary q1*q4 = q2*q3 is not kept
  have hc10 : (q1 * (q2 * (q3 * q4)) < (q1 * q4) * (q1 * q4)) ↔ q2 * q3 < q1 * q4 := by
    rw [show q1 * (q2 * (q3 * q4)) = (q2 * q3) * (q1 * q4) by ac_rfl]
    exact Nat.mul_lt_mul_right hq1q4p
  have c10 : ¬ q1 * (q2 * (q3 * q4)) < (q1 * q4) * (q1 * q4) := by rw [hc10]; omega
  -- 11: d = q1*q3, never kept
  have hc11 : (q1 * (q2 * (q3 * q4)) < (q1 * q3) * (q1 * q3)) ↔ q2 * q4 < q1 * q3 := by
    rw [show q1 * (q2 * (q3 * q4)) = (q2 * q4) * (q1 * q3) by ac_rfl]
    exact Nat.mul_lt_mul_right hq1q3p
  have c11 : ¬ q1 * (q2 * (q3 * q4)) < (q1 * q3) * (q1 * q3) := by rw [hc11]; omega
  -- 12: d = q1*(q3*q4), always kept
  have hc12 : (q1 * (q2 * (q3 * q4)) < (q1 * (q3 * q4)) * (q1 * (q3 * q4))) ↔
      q2 < q1 * (q3 * q4) := by
    rw [show q1 * (q2 * (q3 * q4)) = q2 * (q1 * (q3 * q4)) by ac_rfl]
    exact Nat.mul_lt_mul_right (Nat.mul_pos hq1 h34p)
  have c12 : q1 * (q2 * (q3 * q4)) < (q1 * (q3 * q4)) * (q1 * (q3 * q4)) := by
    rw [hc12]
    have h34ge : q4 ≤ q3 * q4 := Nat.le_mul_of_pos_left q4 hq3
    have h1ge : q3 * q4 ≤ q1 * (q3 * q4) := Nat.le_mul_of_pos_left (q3 * q4) hq1
    omega
  -- 13: d = q1*q2, never kept
  have hc13 : (q1 * (q2 * (q3 * q4)) < (q1 * q2) * (q1 * q2)) ↔ q3 * q4 < q1 * q2 := by
    rw [show q1 * (q2 * (q3 * q4)) = (q3 * q4) * (q1 * q2) by ac_rfl]
    exact Nat.mul_lt_mul_right (Nat.mul_pos hq1 hq2)
  have c13 : ¬ q1 * (q2 * (q3 * q4)) < (q1 * q2) * (q1 * q2) := by rw [hc13]; omega
  -- 14: d = q1*(q2*q4), always kept
  have hc14 : (q1 * (q2 * (q3 * q4)) < (q1 * (q2 * q4)) * (q1 * (q2 * q4))) ↔
      q3 < q1 * (q2 * q4) := by
    rw [show q1 * (q2 * (q3 * q4)) = q3 * (q1 * (q2 * q4)) by ac_rfl]
    exact Nat.mul_lt_mul_right (Nat.mul_pos hq1 h24p)
  have c14 : q1 * (q2 * (q3 * q4)) < (q1 * (q2 * q4)) * (q1 * (q2 * q4)) := by
    rw [hc14]
    have hge : q4 ≤ q2 * q4 := Nat.le_mul_of_pos_left q4 hq2
    have h24le : q2 * q4 ≤ q1 * (q2 * q4) := Nat.le_mul_of_pos_left (q2 * q4) hq1
    omega
  -- 15: d = q1*(q2*q3), kept iff q4 < q1*(q2*q3) (true here)
  have hc15 : (q1 * (q2 * (q3 * q4)) <
      (q1 * (q2 * q3)) * (q1 * (q2 * q3))) ↔ q4 < q1 * (q2 * q3) := by
    rw [show q1 * (q2 * (q3 * q4)) = q4 * (q1 * (q2 * q3)) by ac_rfl]
    exact Nat.mul_lt_mul_right hQp
  have c15 : q1 * (q2 * (q3 * q4)) <
      (q1 * (q2 * q3)) * (q1 * (q2 * q3)) := by rw [hc15]; exact hq4
  -- 16: d = P, always kept
  have c16 : q1 * (q2 * (q3 * q4)) <
      (q1 * (q2 * (q3 * q4))) * (q1 * (q2 * (q3 * q4))) := by
    have hm := Nat.mul_lt_mul_of_pos_right hPgt1 hPp
    simpa using hm
  have hw_eq : w q1 + w q4 = w q2 + w q3 := by
    rw [← hw q1 q4 (by omega) (by omega), ← hw q2 q3 (by omega) (by omega), heq]
  simp only [c1, c2, c3, c4, c5, c6, c7, c8, c9, c10, c11, c12, c13, c14, c15, c16,
    ite_true, ite_false]
  simp only [hw q3 q4 (by omega) (by omega), hw q2 q4 (by omega) (by omega),
    hw q2 (q3 * q4) (by omega) (by omega),
    hw q1 (q3 * q4) (by omega) (by omega), hw q1 (q2 * q4) (by omega) (by omega),
    hw q2 q3 (by omega) (by omega), hw q1 (q2 * q3) (by omega) (by omega), hw q1 (q2 * (q3 * q4)) (by omega) (by omega)]
  simp
  omega

theorem rank4_zero_gt (w : Nat → Int) (q1 q2 q3 q4 : Nat)
    (h1 : 2 ≤ q1) (h12 : q1 < q2) (h23 : q2 < q3) (h34 : q3 < q4)
    (hw : ∀ a b, 0 < a → 0 < b → w (a * b) = w a + w b)
    (hQlt : q1 * (q2 * q3) < q4) :
    kernel2 w [q1, q2, q3, q4] = 0 := by
  simp only [kernel2, upperW, upperMu, subsets, List.prod, List.foldr_cons, List.foldr_nil,
    List.map_cons, List.map_nil, List.cons_append, List.nil_append, Nat.mul_one]
  have hq1 : 0 < q1 := by omega
  have hq2 : 0 < q2 := by omega
  have hq3 : 0 < q3 := by omega
  have hq4p : 0 < q4 := by omega
  have h24 : q2 < q4 := by omega
  have h13 : q1 < q3 := by omega
  have h23p : 0 < q2 * q3 := Nat.mul_pos hq2 hq3
  have h34p : 0 < q3 * q4 := Nat.mul_pos hq3 hq4p
  have hQp : 0 < q1 * (q2 * q3) := Nat.mul_pos hq1 h23p
  have hq1q4p : 0 < q1 * q4 := Nat.mul_pos hq1 hq4p
  have hq1q3p : 0 < q1 * q3 := Nat.mul_pos hq1 hq3
  have h24p : 0 < q2 * q4 := Nat.mul_pos hq2 hq4p
  have hq2q4p : 0 < q2 * q4 := h24p
  have hPp : 0 < q1 * (q2 * (q3 * q4)) :=
    Nat.mul_pos hq1 (Nat.mul_pos hq2 h34p)
  have hd_right_pos : 0 < q2 * (q3 * q4) := Nat.mul_pos hq2 h34p
  have hPge2 : 2 ≤ q1 * (q2 * (q3 * q4)) := by
    have hle : q1 ≤ q1 * (q2 * (q3 * q4)) := Nat.le_mul_of_pos_right q1 hd_right_pos
    omega
  have hPgt1 : 1 < q1 * (q2 * (q3 * q4)) := by omega
  -- 1: d = 1
  have c1 : ¬ q1 * (q2 * (q3 * q4)) < 1 := by omega
  -- 2: d = q4, kept because q1*q2*q3 < q4
  have hc2 : (q1 * (q2 * (q3 * q4)) < q4 * q4) ↔ q1 * (q2 * q3) < q4 := by
    rw [show q1 * (q2 * (q3 * q4)) = (q1 * (q2 * q3)) * q4 by ac_rfl]
    exact Nat.mul_lt_mul_right hq4p
  have c2 : q1 * (q2 * (q3 * q4)) < q4 * q4 := by rw [hc2]; exact hQlt
  -- 3: d = q3, never kept
  have hc3 : (q1 * (q2 * (q3 * q4)) < q3 * q3) ↔ q1 * (q2 * q4) < q3 := by
    rw [show q1 * (q2 * (q3 * q4)) = (q1 * (q2 * q4)) * q3 by ac_rfl]
    exact Nat.mul_lt_mul_right hq3
  have c3 : ¬ q1 * (q2 * (q3 * q4)) < q3 * q3 := by
    rw [hc3]
    have hle : q4 ≤ q2 * q4 := Nat.le_mul_of_pos_left q4 hq2
    have hle2 : q4 ≤ q1 * (q2 * q4) := by
      have h := Nat.le_mul_of_pos_left (q2 * q4) hq1
      omega
    omega
  -- 4: d = q3*q4, always kept
  have hc4 : (q1 * (q2 * (q3 * q4)) < (q3 * q4) * (q3 * q4)) ↔ q1 * q2 < q3 * q4 := by
    rw [show q1 * (q2 * (q3 * q4)) = (q1 * q2) * (q3 * q4) by ac_rfl]
    exact Nat.mul_lt_mul_right h34p
  have hprod14 : q1 * q2 < q3 * q4 := by
    have hA : q1 * q2 < q3 * q2 := Nat.mul_lt_mul_of_pos_right h13 hq2
    have hB : q3 * q2 < q3 * q4 := by
      simpa [Nat.mul_comm] using Nat.mul_lt_mul_of_pos_left h24 hq3
    exact Nat.lt_trans hA hB
  have c4 : q1 * (q2 * (q3 * q4)) < (q3 * q4) * (q3 * q4) := by rw [hc4]; exact hprod14
  -- 5: d = q2, never kept
  have hc5 : (q1 * (q2 * (q3 * q4)) < q2 * q2) ↔ q1 * (q3 * q4) < q2 := by
    rw [show q1 * (q2 * (q3 * q4)) = (q1 * (q3 * q4)) * q2 by ac_rfl]
    exact Nat.mul_lt_mul_right hq2
  have c5 : ¬ q1 * (q2 * (q3 * q4)) < q2 * q2 := by
    rw [hc5]
    have hle : q2 ≤ q2 * (q3 * q4) := Nat.le_mul_of_pos_right q2 h34p
    have hle3 : q4 ≤ q3 * q4 := Nat.le_mul_of_pos_left q4 hq3
    have hle2 : q3 * q4 ≤ q1 * (q3 * q4) := Nat.le_mul_of_pos_left (q3 * q4) hq1
    omega
  -- 6: d = q2*q4, always kept
  have hc6 : (q1 * (q2 * (q3 * q4)) < (q2 * q4) * (q2 * q4)) ↔ q1 * q3 < q2 * q4 := by
    rw [show q1 * (q2 * (q3 * q4)) = (q1 * q3) * (q2 * q4) by ac_rfl]
    exact Nat.mul_lt_mul_right hq2q4p
  have hprod13 : q1 * q3 < q2 * q4 := by
    have hA : q1 * q3 < q2 * q3 := Nat.mul_lt_mul_of_pos_right h12 hq3
    have hB : q2 * q3 < q2 * q4 := Nat.mul_lt_mul_of_pos_left h34 hq2
    exact Nat.lt_trans hA hB
  have c6 : q1 * (q2 * (q3 * q4)) < (q2 * q4) * (q2 * q4) := by rw [hc6]; exact hprod13
  have hgt : q2 * q3 < q1 * q4 := by
    have hQgt : q2 * q3 < q1 * (q2 * q3) := by
      have h := Nat.mul_lt_mul_of_pos_right (by omega : 1 < q1) h23p
      simpa using h
    have hQle : q1 * (q2 * q3) ≤ q1 * (q1 * (q2 * q3)) := Nat.le_mul_of_pos_left (q1 * (q2 * q3)) hq1
    have hmul : q1 * (q1 * (q2 * q3)) < q1 * q4 := Nat.mul_lt_mul_of_pos_left hQlt hq1
    omega
  -- 7: d = q2*q3, kept iff q1*q4 < q2*q3 (false here)
  have hc7 : (q1 * (q2 * (q3 * q4)) < (q2 * q3) * (q2 * q3)) ↔ q1 * q4 < q2 * q3 := by
    rw [show q1 * (q2 * (q3 * q4)) = (q1 * q4) * (q2 * q3) by ac_rfl]
    exact Nat.mul_lt_mul_right h23p
  have c7 : ¬ q1 * (q2 * (q3 * q4)) < (q2 * q3) * (q2 * q3) := by rw [hc7]; omega
  -- 8: d = q2*(q3*q4), always kept
  have hc8 : (q1 * (q2 * (q3 * q4)) < (q2 * (q3 * q4)) * (q2 * (q3 * q4))) ↔
      q1 < q2 * (q3 * q4) := by
    rw [show q1 * (q2 * (q3 * q4)) = q1 * (q2 * (q3 * q4)) by rfl]
    exact Nat.mul_lt_mul_right hd_right_pos
  have c8 : q1 * (q2 * (q3 * q4)) < (q2 * (q3 * q4)) * (q2 * (q3 * q4)) := by
    rw [hc8]
    have hle : q2 ≤ q2 * (q3 * q4) := Nat.le_mul_of_pos_right q2 h34p
    omega
  -- 9: d = q1, never kept
  have hc9 : (q1 * (q2 * (q3 * q4)) < q1 * q1) ↔ q2 * (q3 * q4) < q1 := by
    rw [show q1 * (q2 * (q3 * q4)) = (q2 * (q3 * q4)) * q1 by ac_rfl]
    exact Nat.mul_lt_mul_right hq1
  have c9 : ¬ q1 * (q2 * (q3 * q4)) < q1 * q1 := by
    rw [hc9]
    have hle : q2 ≤ q2 * (q3 * q4) := Nat.le_mul_of_pos_right q2 h34p
    omega
  -- 10: d = q1*q4, kept because q1*q2*q3 < q4 implies q2*q3 < q1*q4
  have hc10 : (q1 * (q2 * (q3 * q4)) < (q1 * q4) * (q1 * q4)) ↔ q2 * q3 < q1 * q4 := by
    rw [show q1 * (q2 * (q3 * q4)) = (q2 * q3) * (q1 * q4) by ac_rfl]
    exact Nat.mul_lt_mul_right hq1q4p
  have c10 : q1 * (q2 * (q3 * q4)) < (q1 * q4) * (q1 * q4) := by rw [hc10]; exact hgt
  -- 11: d = q1*q3, never kept
  have hc11 : (q1 * (q2 * (q3 * q4)) < (q1 * q3) * (q1 * q3)) ↔ q2 * q4 < q1 * q3 := by
    rw [show q1 * (q2 * (q3 * q4)) = (q2 * q4) * (q1 * q3) by ac_rfl]
    exact Nat.mul_lt_mul_right hq1q3p
  have c11 : ¬ q1 * (q2 * (q3 * q4)) < (q1 * q3) * (q1 * q3) := by rw [hc11]; omega
  -- 12: d = q1*(q3*q4), always kept
  have hc12 : (q1 * (q2 * (q3 * q4)) < (q1 * (q3 * q4)) * (q1 * (q3 * q4))) ↔
      q2 < q1 * (q3 * q4) := by
    rw [show q1 * (q2 * (q3 * q4)) = q2 * (q1 * (q3 * q4)) by ac_rfl]
    exact Nat.mul_lt_mul_right (Nat.mul_pos hq1 h34p)
  have c12 : q1 * (q2 * (q3 * q4)) < (q1 * (q3 * q4)) * (q1 * (q3 * q4)) := by
    rw [hc12]
    have h34ge : q4 ≤ q3 * q4 := Nat.le_mul_of_pos_left q4 hq3
    have h1ge : q3 * q4 ≤ q1 * (q3 * q4) := Nat.le_mul_of_pos_left (q3 * q4) hq1
    omega
  -- 13: d = q1*q2, never kept
  have hc13 : (q1 * (q2 * (q3 * q4)) < (q1 * q2) * (q1 * q2)) ↔ q3 * q4 < q1 * q2 := by
    rw [show q1 * (q2 * (q3 * q4)) = (q3 * q4) * (q1 * q2) by ac_rfl]
    exact Nat.mul_lt_mul_right (Nat.mul_pos hq1 hq2)
  have c13 : ¬ q1 * (q2 * (q3 * q4)) < (q1 * q2) * (q1 * q2) := by rw [hc13]; omega
  -- 14: d = q1*(q2*q4), always kept
  have hc14 : (q1 * (q2 * (q3 * q4)) < (q1 * (q2 * q4)) * (q1 * (q2 * q4))) ↔
      q3 < q1 * (q2 * q4) := by
    rw [show q1 * (q2 * (q3 * q4)) = q3 * (q1 * (q2 * q4)) by ac_rfl]
    exact Nat.mul_lt_mul_right (Nat.mul_pos hq1 h24p)
  have c14 : q1 * (q2 * (q3 * q4)) < (q1 * (q2 * q4)) * (q1 * (q2 * q4)) := by
    rw [hc14]
    have hge : q4 ≤ q2 * q4 := Nat.le_mul_of_pos_left q4 hq2
    have h24le : q2 * q4 ≤ q1 * (q2 * q4) := Nat.le_mul_of_pos_left (q2 * q4) hq1
    omega
  -- 15: d = q1*(q2*q3), not kept because q1*q2*q3 < q4
  have hc15 : (q1 * (q2 * (q3 * q4)) <
      (q1 * (q2 * q3)) * (q1 * (q2 * q3))) ↔ q4 < q1 * (q2 * q3) := by
    rw [show q1 * (q2 * (q3 * q4)) = q4 * (q1 * (q2 * q3)) by ac_rfl]
    exact Nat.mul_lt_mul_right hQp
  have c15 : ¬ q1 * (q2 * (q3 * q4)) <
      (q1 * (q2 * q3)) * (q1 * (q2 * q3)) := by rw [hc15]; omega
  -- 16: d = P, always kept
  have c16 : q1 * (q2 * (q3 * q4)) <
      (q1 * (q2 * (q3 * q4))) * (q1 * (q2 * (q3 * q4))) := by
    have hm := Nat.mul_lt_mul_of_pos_right hPgt1 hPp
    simpa using hm
  simp only [c1, c2, c3, c4, c5, c6, c7, c8, c9, c10, c11, c12, c13, c14, c15, c16,
    ite_true, ite_false]
  simp only [hw q3 q4 (by omega) (by omega), hw q2 q4 (by omega) (by omega),
    hw q2 (q3 * q4) (by omega) (by omega), hw q1 q4 (by omega) (by omega),
    hw q1 (q3 * q4) (by omega) (by omega), hw q1 (q2 * q4) (by omega) (by omega),
    hw q1 (q2 * (q3 * q4)) (by omega) (by omega)]
  simp
  omega

theorem rank4_zero_eq (w : Nat → Int) (q1 q2 q3 q4 : Nat)
    (h1 : 2 ≤ q1) (h12 : q1 < q2) (h23 : q2 < q3) (h34 : q3 < q4)
    (hw : ∀ a b, 0 < a → 0 < b → w (a * b) = w a + w b)
    (heqQ : q4 = q1 * (q2 * q3)) :
    kernel2 w [q1, q2, q3, q4] = 0 := by
  simp only [kernel2, upperW, upperMu, subsets, List.prod, List.foldr_cons, List.foldr_nil,
    List.map_cons, List.map_nil, List.cons_append, List.nil_append, Nat.mul_one]
  have hq1 : 0 < q1 := by omega
  have hq2 : 0 < q2 := by omega
  have hq3 : 0 < q3 := by omega
  have hq4p : 0 < q4 := by omega
  have h24 : q2 < q4 := by omega
  have h13 : q1 < q3 := by omega
  have h23p : 0 < q2 * q3 := Nat.mul_pos hq2 hq3
  have h34p : 0 < q3 * q4 := Nat.mul_pos hq3 hq4p
  have hQp : 0 < q1 * (q2 * q3) := Nat.mul_pos hq1 h23p
  have hq1q4p : 0 < q1 * q4 := Nat.mul_pos hq1 hq4p
  have hq1q3p : 0 < q1 * q3 := Nat.mul_pos hq1 hq3
  have h24p : 0 < q2 * q4 := Nat.mul_pos hq2 hq4p
  have hq2q4p : 0 < q2 * q4 := h24p
  have hPp : 0 < q1 * (q2 * (q3 * q4)) :=
    Nat.mul_pos hq1 (Nat.mul_pos hq2 h34p)
  have hd_right_pos : 0 < q2 * (q3 * q4) := Nat.mul_pos hq2 h34p
  have hPge2 : 2 ≤ q1 * (q2 * (q3 * q4)) := by
    have hle : q1 ≤ q1 * (q2 * (q3 * q4)) := Nat.le_mul_of_pos_right q1 hd_right_pos
    omega
  have hPgt1 : 1 < q1 * (q2 * (q3 * q4)) := by omega
  -- 1: d = 1
  have c1 : ¬ q1 * (q2 * (q3 * q4)) < 1 := by omega
  -- 2: d = q4, not kept because q4 = q1*q2*q3
  have hc2 : (q1 * (q2 * (q3 * q4)) < q4 * q4) ↔ q1 * (q2 * q3) < q4 := by
    rw [show q1 * (q2 * (q3 * q4)) = (q1 * (q2 * q3)) * q4 by ac_rfl]
    exact Nat.mul_lt_mul_right hq4p
  have c2 : ¬ q1 * (q2 * (q3 * q4)) < q4 * q4 := by rw [hc2]; omega
  -- 3: d = q3, never kept
  have hc3 : (q1 * (q2 * (q3 * q4)) < q3 * q3) ↔ q1 * (q2 * q4) < q3 := by
    rw [show q1 * (q2 * (q3 * q4)) = (q1 * (q2 * q4)) * q3 by ac_rfl]
    exact Nat.mul_lt_mul_right hq3
  have c3 : ¬ q1 * (q2 * (q3 * q4)) < q3 * q3 := by
    rw [hc3]
    have hle : q4 ≤ q2 * q4 := Nat.le_mul_of_pos_left q4 hq2
    have hle2 : q4 ≤ q1 * (q2 * q4) := by
      have h := Nat.le_mul_of_pos_left (q2 * q4) hq1
      omega
    omega
  -- 4: d = q3*q4, always kept
  have hc4 : (q1 * (q2 * (q3 * q4)) < (q3 * q4) * (q3 * q4)) ↔ q1 * q2 < q3 * q4 := by
    rw [show q1 * (q2 * (q3 * q4)) = (q1 * q2) * (q3 * q4) by ac_rfl]
    exact Nat.mul_lt_mul_right h34p
  have hprod14 : q1 * q2 < q3 * q4 := by
    have hA : q1 * q2 < q3 * q2 := Nat.mul_lt_mul_of_pos_right h13 hq2
    have hB : q3 * q2 < q3 * q4 := by
      simpa [Nat.mul_comm] using Nat.mul_lt_mul_of_pos_left h24 hq3
    exact Nat.lt_trans hA hB
  have c4 : q1 * (q2 * (q3 * q4)) < (q3 * q4) * (q3 * q4) := by rw [hc4]; exact hprod14
  -- 5: d = q2, never kept
  have hc5 : (q1 * (q2 * (q3 * q4)) < q2 * q2) ↔ q1 * (q3 * q4) < q2 := by
    rw [show q1 * (q2 * (q3 * q4)) = (q1 * (q3 * q4)) * q2 by ac_rfl]
    exact Nat.mul_lt_mul_right hq2
  have c5 : ¬ q1 * (q2 * (q3 * q4)) < q2 * q2 := by
    rw [hc5]
    have hle : q2 ≤ q2 * (q3 * q4) := Nat.le_mul_of_pos_right q2 h34p
    have hle3 : q4 ≤ q3 * q4 := Nat.le_mul_of_pos_left q4 hq3
    have hle2 : q3 * q4 ≤ q1 * (q3 * q4) := Nat.le_mul_of_pos_left (q3 * q4) hq1
    omega
  -- 6: d = q2*q4, always kept
  have hc6 : (q1 * (q2 * (q3 * q4)) < (q2 * q4) * (q2 * q4)) ↔ q1 * q3 < q2 * q4 := by
    rw [show q1 * (q2 * (q3 * q4)) = (q1 * q3) * (q2 * q4) by ac_rfl]
    exact Nat.mul_lt_mul_right hq2q4p
  have hprod13 : q1 * q3 < q2 * q4 := by
    have hA : q1 * q3 < q2 * q3 := Nat.mul_lt_mul_of_pos_right h12 hq3
    have hB : q2 * q3 < q2 * q4 := Nat.mul_lt_mul_of_pos_left h34 hq2
    exact Nat.lt_trans hA hB
  have c6 : q1 * (q2 * (q3 * q4)) < (q2 * q4) * (q2 * q4) := by rw [hc6]; exact hprod13
  have hgt : q2 * q3 < q1 * q4 := by
    have hQgt : q2 * q3 < q1 * (q2 * q3) := by
      have h := Nat.mul_lt_mul_of_pos_right (by omega : 1 < q1) h23p
      simpa using h
    have hQle : q1 * (q2 * q3) ≤ q1 * (q1 * (q2 * q3)) := Nat.le_mul_of_pos_left (q1 * (q2 * q3)) hq1
    have hmul : q1 * (q1 * (q2 * q3)) = q1 * q4 := by rw [heqQ]
    have hQlt : q2 * q3 < q4 := by rw [heqQ]; exact hQgt
    omega
  -- 7: d = q2*q3, kept iff q1*q4 < q2*q3 (false here)
  have hc7 : (q1 * (q2 * (q3 * q4)) < (q2 * q3) * (q2 * q3)) ↔ q1 * q4 < q2 * q3 := by
    rw [show q1 * (q2 * (q3 * q4)) = (q1 * q4) * (q2 * q3) by ac_rfl]
    exact Nat.mul_lt_mul_right h23p
  have c7 : ¬ q1 * (q2 * (q3 * q4)) < (q2 * q3) * (q2 * q3) := by rw [hc7]; omega
  -- 8: d = q2*(q3*q4), always kept
  have hc8 : (q1 * (q2 * (q3 * q4)) < (q2 * (q3 * q4)) * (q2 * (q3 * q4))) ↔
      q1 < q2 * (q3 * q4) := by
    rw [show q1 * (q2 * (q3 * q4)) = q1 * (q2 * (q3 * q4)) by rfl]
    exact Nat.mul_lt_mul_right hd_right_pos
  have c8 : q1 * (q2 * (q3 * q4)) < (q2 * (q3 * q4)) * (q2 * (q3 * q4)) := by
    rw [hc8]
    have hle : q2 ≤ q2 * (q3 * q4) := Nat.le_mul_of_pos_right q2 h34p
    omega
  -- 9: d = q1, never kept
  have hc9 : (q1 * (q2 * (q3 * q4)) < q1 * q1) ↔ q2 * (q3 * q4) < q1 := by
    rw [show q1 * (q2 * (q3 * q4)) = (q2 * (q3 * q4)) * q1 by ac_rfl]
    exact Nat.mul_lt_mul_right hq1
  have c9 : ¬ q1 * (q2 * (q3 * q4)) < q1 * q1 := by
    rw [hc9]
    have hle : q2 ≤ q2 * (q3 * q4) := Nat.le_mul_of_pos_right q2 h34p
    omega
  -- 10: d = q1*q4, kept because q4 = q1*q2*q3 implies q2*q3 < q1*q4
  have hc10 : (q1 * (q2 * (q3 * q4)) < (q1 * q4) * (q1 * q4)) ↔ q2 * q3 < q1 * q4 := by
    rw [show q1 * (q2 * (q3 * q4)) = (q2 * q3) * (q1 * q4) by ac_rfl]
    exact Nat.mul_lt_mul_right hq1q4p
  have c10 : q1 * (q2 * (q3 * q4)) < (q1 * q4) * (q1 * q4) := by rw [hc10]; exact hgt
  -- 11: d = q1*q3, never kept
  have hc11 : (q1 * (q2 * (q3 * q4)) < (q1 * q3) * (q1 * q3)) ↔ q2 * q4 < q1 * q3 := by
    rw [show q1 * (q2 * (q3 * q4)) = (q2 * q4) * (q1 * q3) by ac_rfl]
    exact Nat.mul_lt_mul_right hq1q3p
  have c11 : ¬ q1 * (q2 * (q3 * q4)) < (q1 * q3) * (q1 * q3) := by rw [hc11]; omega
  -- 12: d = q1*(q3*q4), always kept
  have hc12 : (q1 * (q2 * (q3 * q4)) < (q1 * (q3 * q4)) * (q1 * (q3 * q4))) ↔
      q2 < q1 * (q3 * q4) := by
    rw [show q1 * (q2 * (q3 * q4)) = q2 * (q1 * (q3 * q4)) by ac_rfl]
    exact Nat.mul_lt_mul_right (Nat.mul_pos hq1 h34p)
  have c12 : q1 * (q2 * (q3 * q4)) < (q1 * (q3 * q4)) * (q1 * (q3 * q4)) := by
    rw [hc12]
    have h34ge : q4 ≤ q3 * q4 := Nat.le_mul_of_pos_left q4 hq3
    have h1ge : q3 * q4 ≤ q1 * (q3 * q4) := Nat.le_mul_of_pos_left (q3 * q4) hq1
    omega
  -- 13: d = q1*q2, never kept
  have hc13 : (q1 * (q2 * (q3 * q4)) < (q1 * q2) * (q1 * q2)) ↔ q3 * q4 < q1 * q2 := by
    rw [show q1 * (q2 * (q3 * q4)) = (q3 * q4) * (q1 * q2) by ac_rfl]
    exact Nat.mul_lt_mul_right (Nat.mul_pos hq1 hq2)
  have c13 : ¬ q1 * (q2 * (q3 * q4)) < (q1 * q2) * (q1 * q2) := by rw [hc13]; omega
  -- 14: d = q1*(q2*q4), always kept
  have hc14 : (q1 * (q2 * (q3 * q4)) < (q1 * (q2 * q4)) * (q1 * (q2 * q4))) ↔
      q3 < q1 * (q2 * q4) := by
    rw [show q1 * (q2 * (q3 * q4)) = q3 * (q1 * (q2 * q4)) by ac_rfl]
    exact Nat.mul_lt_mul_right (Nat.mul_pos hq1 h24p)
  have c14 : q1 * (q2 * (q3 * q4)) < (q1 * (q2 * q4)) * (q1 * (q2 * q4)) := by
    rw [hc14]
    have hge : q4 ≤ q2 * q4 := Nat.le_mul_of_pos_left q4 hq2
    have h24le : q2 * q4 ≤ q1 * (q2 * q4) := Nat.le_mul_of_pos_left (q2 * q4) hq1
    omega
  -- 15: d = q1*(q2*q3), not kept because q4 = q1*q2*q3
  have hc15 : (q1 * (q2 * (q3 * q4)) <
      (q1 * (q2 * q3)) * (q1 * (q2 * q3))) ↔ q4 < q1 * (q2 * q3) := by
    rw [show q1 * (q2 * (q3 * q4)) = q4 * (q1 * (q2 * q3)) by ac_rfl]
    exact Nat.mul_lt_mul_right hQp
  have c15 : ¬ q1 * (q2 * (q3 * q4)) <
      (q1 * (q2 * q3)) * (q1 * (q2 * q3)) := by rw [hc15]; omega
  -- 16: d = P, always kept
  have c16 : q1 * (q2 * (q3 * q4)) <
      (q1 * (q2 * (q3 * q4))) * (q1 * (q2 * (q3 * q4))) := by
    have hm := Nat.mul_lt_mul_of_pos_right hPgt1 hPp
    simpa using hm
  have hw_eq : w q4 = w q1 + (w q2 + w q3) := by
    rw [heqQ, hw q1 (q2 * q3) (by omega) (by omega), hw q2 q3 (by omega) (by omega)]
  simp only [c1, c2, c3, c4, c5, c6, c7, c8, c9, c10, c11, c12, c13, c14, c15, c16,
    ite_true, ite_false]
  simp only [hw q3 q4 (by omega) (by omega), hw q2 q4 (by omega) (by omega),
    hw q2 (q3 * q4) (by omega) (by omega), hw q1 q4 (by omega) (by omega),
    hw q1 (q3 * q4) (by omega) (by omega), hw q1 (q2 * q4) (by omega) (by omega),
    hw q1 (q2 * (q3 * q4)) (by omega) (by omega)]
  simp
  omega

theorem kernel2_rank4 (w : Nat → Int) (q1 q2 q3 q4 : Nat)
    (h1 : 2 ≤ q1) (h12 : q1 < q2) (h23 : q2 < q3) (h34 : q3 < q4)
    (hw : ∀ a b, 0 < a → 0 < b → w (a * b) = w a + w b) :
    kernel2 w [q1, q2, q3, q4] =
      if q1 * (q2 * q3) ≤ q4 then 0
      else if q1 * q4 ≤ q2 * q3 then -4 * w q1
      else 2 * w q4 - 2 * w (q1 * (q2 * q3)) := by
  by_cases hA : q1 * (q2 * q3) ≤ q4
  · simp only [hA, ↓reduceIte]
    by_cases heq : q4 = q1 * (q2 * q3)
    · exact rank4_zero_eq w q1 q2 q3 q4 h1 h12 h23 h34 hw heq
    · exact rank4_zero_gt w q1 q2 q3 q4 h1 h12 h23 h34 hw (by omega)
  · simp only [hA, ↓reduceIte]
    by_cases hB : q1 * q4 ≤ q2 * q3
    · simp only [hB, ↓reduceIte]
      by_cases heq : q1 * q4 = q2 * q3
      · exact rank4_neg_eq w q1 q2 q3 q4 h1 h12 h23 h34 hw (by omega) heq
      · exact rank4_neg_strict w q1 q2 q3 q4 h1 h12 h23 h34 hw (by omega) (by omega)
    · simp only [hB, ↓reduceIte]
      exact rank4_diff w q1 q2 q3 q4 h1 h12 h23 h34 hw (by omega) (by omega)

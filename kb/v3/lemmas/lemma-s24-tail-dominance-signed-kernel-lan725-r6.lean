import Init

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

-- ===== General odd-rank theorem workspace =====

structure Tri where
  a : Nat
  b : Nat
  s : Int

def triFst (t : Tri) : Nat × Int := (t.a, t.s)

def paired : List Nat → List Tri
  | [] => [{ a := 1, b := 1, s := 1 }]
  | p :: l =>
      let r := paired l
      r.map (fun t => { a := t.a, b := p * t.b, s := t.s }) ++
      r.map (fun t => { a := p * t.a, b := t.b, s := -t.s })

theorem paired_fst (l : List Nat) :
    (paired l).map triFst = subsets l := by
  induction l with
  | nil => rfl
  | cons p t ih =>
      have hA : (paired t).map (fun x : Tri => triFst { a := x.a, b := p * x.b, s := x.s })
          = (paired t).map triFst := rfl
      have hB : (paired t).map (fun x : Tri => triFst { a := p * x.a, b := x.b, s := -x.s })
          = ((paired t).map triFst).map (fun y : Nat × Int => (p * y.1, -y.2)) := by
        rw [List.map_map]; rfl
      simp only [paired, List.map_append]
      rw [List.map_map, List.map_map]
      simp only [Function.comp_def]
      rw [hA, hB, ih]
      rfl

theorem paired_ab (l : List Nat) :
    ∀ t ∈ paired l, t.a * t.b = l.prod := by
  induction l with
  | nil =>
      intro t ht
      simp only [paired, List.mem_singleton] at ht
      subst ht
      simp
  | cons p t ih =>
      intro u hu
      simp only [paired, List.mem_append, List.mem_map] at hu
      rcases hu with ⟨x, hx, rfl⟩ | ⟨x, hx, rfl⟩
      · have hx' := ih x hx
        simp only [List.prod_cons]
        rw [Nat.mul_left_comm x.a p x.b, hx']
      · have hx' := ih x hx
        simp only [List.prod_cons]
        rw [Nat.mul_assoc, hx']

theorem paired_pos (l : List Nat)
    (hl : ∀ x ∈ l, 0 < x) :
    ∀ t ∈ paired l, 0 < t.a ∧ 0 < t.b := by
  induction l with
  | nil =>
      intro t ht
      simp only [paired, List.mem_singleton] at ht
      subst ht
      simp
  | cons p t ih =>
      have hp : 0 < p := hl p (by simp)
      have ht : ∀ y ∈ t, 0 < y := fun y hy => hl y (by simp [hy])
      intro u hu
      simp only [paired, List.mem_append, List.mem_map] at hu
      rcases hu with ⟨x, hx, rfl⟩ | ⟨x, hx, rfl⟩
      · have hx' := ih ht x hx
        exact ⟨hx'.1, Nat.mul_pos hp hx'.2⟩
      · have hx' := ih ht x hx
        exact ⟨Nat.mul_pos hp hx'.1, hx'.2⟩

def triA (p : Nat) (t : Tri) : Tri :=
  { a := t.a, b := p * t.b, s := t.s }

def triB (p : Nat) (t : Tri) : Tri :=
  { a := p * t.a, b := t.b, s := -t.s }

def triC (neg : Bool) (t : Tri) : Tri :=
  { a := t.b, b := t.a, s := if neg then -t.s else t.s }

-- The paired enumeration is symmetric under swapping the two products and
-- multiplying the sign by (-1)^(rank).
theorem paired_sum_comp (l : List Nat) (g : Tri → Int) :
    ((paired l).map g).sum =
      ((paired l).map (fun t => g (triC (l.length % 2 == 1) t))).sum := by
  induction l generalizing g with
  | nil => rfl
  | cons p t ih =>
      simp only [List.length_cons]
      have hpar : paired (p :: t) = (paired t).map (triA p) ++ (paired t).map (triB p) := rfl
      have hlen : t.length % 2 = 0 ∨ t.length % 2 = 1 := by omega
      rcases hlen with h0 | h1
      · have hc : (t.length % 2 == 1) = false := by simp [h0]
        have hp' : ((t.length + 1) % 2 == 1) = true := by simp; omega
        rw [hpar, List.map_append, List.sum_append, List.map_append, List.sum_append, hp']
        have h1' : ∀ x : Tri, triC true (triA p x) = triB p (triC false x) := by
          intro x; rfl
        have h2' : ∀ x : Tri, triC true (triB p x) = triA p (triC false x) := by
          intro x; simp [triC, triA, triB]
        simp only [List.map_map]
        have e1 : (paired t).map ((fun t => g (triC true t)) ∘ triA p)
            = (paired t).map ((fun u => g (triB p u)) ∘ triC false) := by
          apply List.map_congr_left; intro x hx; exact congrArg g (h1' x)
        have e2 : (paired t).map ((fun t => g (triC true t)) ∘ triB p)
            = (paired t).map ((fun u => g (triA p u)) ∘ triC false) := by
          apply List.map_congr_left; intro x hx; exact congrArg g (h2' x)
        rw [e1, e2]
        have ihA := ih (fun u => g (triA p u))
        have ihB := ih (fun u => g (triB p u))
        simp only [hc] at ihA ihB
        simp only [Function.comp_def]
        rw [← ihA, ← ihB]
        omega

      · have hc : (t.length % 2 == 1) = true := by simp [h1]
        have hp' : ((t.length + 1) % 2 == 1) = false := by simp; omega
        rw [hpar, List.map_append, List.sum_append, List.map_append, List.sum_append, hp']
        have h1' : ∀ x : Tri, triC false (triA p x) = triB p (triC true x) := by
          intro x; simp [triC, triA, triB]
        have h2' : ∀ x : Tri, triC false (triB p x) = triA p (triC true x) := by
          intro x; simp [triC, triA, triB]
        simp only [List.map_map]
        have e1 : (paired t).map ((fun t => g (triC false t)) ∘ triA p)
            = (paired t).map ((fun u => g (triB p u)) ∘ triC true) := by
          apply List.map_congr_left; intro x hx; exact congrArg g (h1' x)
        have e2 : (paired t).map ((fun t => g (triC false t)) ∘ triB p)
            = (paired t).map ((fun u => g (triA p u)) ∘ triC true) := by
          apply List.map_congr_left; intro x hx; exact congrArg g (h2' x)
        rw [e1, e2]
        have ihA := ih (fun u => g (triA p u))
        have ihB := ih (fun u => g (triB p u))
        simp only [hc] at ihA ihB
        simp only [Function.comp_def]
        rw [← ihA, ← ihB]
        omega

theorem sum_map_triFst_comp (l : List Nat) (h : Nat × Int → Int) :
    ((subsets l).map h).sum = ((paired l).map (fun t => h (t.a, t.s))).sum := by
  rw [← paired_fst l, List.map_map]
  rfl

theorem upperW_paired (w : Nat → Int) (l : List Nat) :
    upperW w l =
      ((paired l).map (fun t => if l.prod < t.a * t.a then t.s * w t.a else 0)).sum := by
  unfold upperW
  rw [sum_map_triFst_comp]

theorem upperMu_paired (l : List Nat) :
    upperMu l =
      ((paired l).map (fun t => if l.prod < t.a * t.a then t.s else 0)).sum := by
  unfold upperMu
  rw [sum_map_triFst_comp]

theorem totalW_paired (w : Nat → Int) (l : List Nat) :
    totalW w l = ((paired l).map (fun t => t.s * w t.a)).sum := by
  unfold totalW
  rw [sum_map_triFst_comp]

private theorem sum_map_sub_gen {α : Type} (l : List α) (f g : α → Int) :
    (l.map (fun x => f x - g x)).sum = (l.map f).sum - (l.map g).sum := by
  induction l with
  | nil => rfl
  | cons a t ih =>
      simp only [List.map_cons, List.sum_cons, ih]
      omega

private theorem int_two_mul_sub (s w c : Int) :
    2 * (s * w) - c * s = s * (2 * w - c) := by
  have h1 : 2 * (s * w) = s * (2 * w) := by
    rw [Int.mul_comm 2 (s * w), Int.mul_assoc, Int.mul_comm w 2]
  have h2 : c * s = s * c := Int.mul_comm c s
  rw [h1, h2, Int.mul_sub]

def kernelTerm (w : Nat → Int) (P : Nat) (t : Tri) : Int :=
  if P < t.a * t.a then t.s * (2 * w t.a - w P) else 0

theorem kernel_paired_sum (w : Nat → Int) (l : List Nat) :
    kernel2 w l = ((paired l).map (fun t => kernelTerm w l.prod t)).sum := by
  let r := paired l
  let P := l.prod
  let F : Tri → Int := fun t => if P < t.a * t.a then t.s * w t.a else 0
  let G : Tri → Int := fun t => if P < t.a * t.a then t.s else 0
  have hW : upperW w l = (r.map F).sum := upperW_paired w l
  have hM : upperMu l = (r.map G).sum := upperMu_paired l
  have h2F : (r.map (fun t => 2 * F t)).sum = 2 * (r.map F).sum :=
    sum_map_const_mul_gen 2 r F
  have hWG : (r.map (fun t => w P * G t)).sum = w P * (r.map G).sum :=
    sum_map_const_mul_gen (w P) r G
  have hpoint : ∀ t ∈ r, 2 * F t - w P * G t = kernelTerm w P t := by
    intro t ht
    by_cases hc : P < t.a * t.a
    · simp only [F, G, kernelTerm, hc, ite_true]
      exact int_two_mul_sub t.s (w t.a) (w P)
    · simp [F, G, kernelTerm, hc]
  have hsum : (r.map (fun t => 2 * F t - w P * G t)).sum
      = (r.map (fun t => kernelTerm w P t)).sum := by
    apply sum_map_congr_on r
    exact hpoint
  unfold kernel2
  rw [hW, hM, ← h2F, ← hWG, ← sum_map_sub_gen r (fun t => 2 * F t) (fun t => w P * G t)]
  exact hsum

private theorem int_neg_mul_sub_swap (s a b : Int) :
    (-s) * (b - a) = s * (a - b) := by
  have h : b - a = -(a - b) := by omega
  rw [h, Int.mul_neg, Int.neg_mul, Int.neg_neg]

private theorem int_mul_sub_eq_mix (s a b : Int) :
    s * (a - b) = s * a + (-s) * b := by
  rw [Int.mul_sub, Int.neg_mul]
  omega

private theorem int_mix_zero (s a : Int) : s * a + (-s) * a = 0 := by
  rw [Int.neg_mul]
  omega

private theorem pair_term_identity (w : Nat → Int)
    (hw : ∀ a b, 0 < a → 0 < b → w (a * b) = w a + w b)
    (hl : ∀ x ∈ l, 0 < x) (t : Tri) (ht : t ∈ paired l) :
    kernelTerm w l.prod t + kernelTerm w l.prod (triC true t) =
      t.s * w t.a + (triC true t).s * w (triC true t).a := by
  have hab := paired_ab l t ht
  have hpos := paired_pos l hl t ht
  have ha : 0 < t.a := hpos.1
  have hb : 0 < t.b := hpos.2
  have hwP : w l.prod = w t.a + w t.b := by
    rw [← hab]
    exact hw t.a t.b ha hb
  have hda : 2 * w t.a - w l.prod = w t.a - w t.b := by omega
  have hdb : 2 * w t.b - w l.prod = w t.b - w t.a := by omega
  by_cases hgt : l.prod < t.a * t.a
  · have hlt : t.a * t.b < t.a * t.a := by rwa [hab]
    have hba : t.b < t.a := Nat.lt_of_mul_lt_mul_left hlt
    have hbb : t.b * t.b < l.prod := by
      have hstep : t.b * t.b < t.a * t.b := (Nat.mul_lt_mul_right hb).mpr hba
      rw [hab] at hstep
      exact hstep
    have hbNot : ¬ l.prod < t.b * t.b := by omega
    simp only [kernelTerm, triC, hgt, hbNot, ite_true, ite_false, hda]
    rw [int_mul_sub_eq_mix t.s (w t.a) (w t.b)]
    omega
  · have hle : t.a * t.a ≤ l.prod := by omega
    rcases Nat.lt_or_eq_of_le hle with hltA | heqA
    · have hablt : t.a * t.a < t.a * t.b := by rwa [hab]
      have hab_ab : t.a < t.b := Nat.lt_of_mul_lt_mul_left hablt
      have hbBig : l.prod < t.b * t.b := by
        have hstep : t.a * t.b < t.b * t.b := (Nat.mul_lt_mul_right hb).mpr hab_ab
        rw [hab] at hstep
        exact hstep
      have hNotA : ¬ l.prod < t.a * t.a := by omega
      simp only [kernelTerm, triC, hNotA, hbBig, ite_false, ite_true, hdb]
      rw [int_neg_mul_sub_swap t.s (w t.a) (w t.b)]
      rw [int_mul_sub_eq_mix t.s (w t.a) (w t.b)]
      omega
    · have hba_eq : t.b = t.a := by
        apply Nat.mul_left_cancel ha
        rw [hab, heqA]
      have hwb : w t.b = w t.a := by rw [hba_eq]
      have hNotA : ¬ l.prod < t.a * t.a := by omega
      have hNotB : ¬ l.prod < t.b * t.b := by rw [hba_eq, heqA]; omega
      simp only [kernelTerm, triC, hNotA, hNotB, ite_false, hwb]
      exact (int_mix_zero t.s (w t.a)).symm

theorem kernel2_eq_totalW_of_odd (w : Nat → Int)
    (hw : ∀ a b, 0 < a → 0 < b → w (a * b) = w a + w b)
    (l : List Nat) (hl : ∀ x ∈ l, 0 < x) (hodd : l.length % 2 = 1) :
    kernel2 w l = totalW w l := by
  let r := paired l
  let P := l.prod
  let K : Tri → Int := fun t => kernelTerm w P t
  let T : Tri → Int := fun t => t.s * w t.a
  let C : Tri → Tri := fun t => triC true t
  have hbool : (l.length % 2 == 1) = true := by simp [hodd]
  have hKinv : (r.map K).sum = (r.map (fun t => K (C t))).sum := by
    have h := paired_sum_comp l K
    simp only [hbool] at h
    exact h
  have hTinv : (r.map T).sum = (r.map (fun t => T (C t))).sum := by
    have h := paired_sum_comp l T
    simp only [hbool] at h
    exact h
  have hp : ∀ t ∈ r, K t + K (C t) = T t + T (C t) := by
    intro t ht
    exact pair_term_identity w hw hl t ht
  have hsumEq : (r.map (fun t => K t + K (C t))).sum
      = (r.map (fun t => T t + T (C t))).sum := by
    apply sum_map_congr_on r
    exact hp
  have hKadd : (r.map (fun t => K t + K (C t))).sum
      = (r.map K).sum + (r.map (fun t => K (C t))).sum :=
    sum_map_add_gen r K (fun t => K (C t))
  have hTadd : (r.map (fun t => T t + T (C t))).sum
      = (r.map T).sum + (r.map (fun t => T (C t))).sum :=
    sum_map_add_gen r T (fun t => T (C t))
  have hk := kernel_paired_sum w l
  have ht := totalW_paired w l
  change kernel2 w l = (r.map K).sum at hk
  change totalW w l = (r.map T).sum at ht
  omega

theorem kernel2_zero_of_odd_rank (w : Nat → Int)
    (hw : ∀ a b, 0 < a → 0 < b → w (a * b) = w a + w b)
    (l : List Nat) (hl : ∀ x ∈ l, 0 < x)
    (hodd : l.length % 2 = 1) (hge : 3 ≤ l.length) :
    kernel2 w l = 0 := by
  rw [kernel2_eq_totalW_of_odd w hw l hl hodd]
  cases l with
  | nil => simp at hge
  | cons p rest =>
      cases rest with
      | nil => simp at hge
      | cons q t =>
          exact totalW_zero_of_rank_ge_two w hw p q t
            (hl p (by simp)) (hl q (by simp))
            (fun x hx => hl x (by simp [hx]))


-- ===== General even/odd rank dominance theorem =====
theorem kernel2_eq_term_sum (w : Nat → Int) (l : List Nat) :
    kernel2 w l = ((subsets l).map (fun x => if l.prod < x.1 * x.1 then x.2 * (2 * w x.1 - w l.prod) else 0)).sum := by
  unfold kernel2 upperW upperMu
  rw [← sum_map_const_mul_gen 2 (subsets l) (fun x => if l.prod < x.1 * x.1 then x.2 * w x.1 else 0)]
  rw [← sum_map_const_mul_gen (w l.prod) (subsets l) (fun x => if l.prod < x.1 * x.1 then x.2 else 0)]
  rw [← sum_map_sub_gen]
  apply sum_map_congr_on
  intro x hx
  by_cases h : l.prod < x.1 * x.1
  · simp only [h, ite_true]
    exact int_two_mul_sub x.2 (w x.1) (w l.prod)
  · simp only [h, ite_false, Int.mul_zero, Int.sub_self]

private theorem w_one_zero (w : Nat → Int)
    (hw : ∀ a b, 0 < a → 0 < b → w (a * b) = w a + w b) : w 1 = 0 := by
  have h := hw 1 1 (by omega) (by omega)
  simp only [Nat.mul_one] at h
  omega

private theorem subsets_fst_le_prod (l : List Nat) (hl : ∀ x ∈ l, 0 < x) :
    ∀ x ∈ subsets l, x.1 ≤ l.prod := by
  induction l with
  | nil =>
      intro x hx
      simp only [subsets, List.mem_singleton] at hx
      subst hx
      simp
  | cons p t ih =>
      intro x hx
      have hp : 0 < p := hl p (by simp)
      have ht : ∀ y ∈ t, 0 < y := fun y hy => hl y (by simp [hy])
      have hsub : subsets (p :: t) = subsets t ++ (subsets t).map (fun y => (p * y.1, -y.2)) := rfl
      rw [hsub, List.mem_append, List.mem_map] at hx
      rcases hx with hx | ⟨y, hy, rfl⟩
      · have h1 := ih ht x hx
        have h2 : t.prod ≤ p * t.prod := by
          have := Nat.mul_le_mul_right t.prod (Nat.succ_le_of_lt hp)
          simpa using this
        have hprod : (p :: t).prod = p * t.prod := rfl
        omega
      · have h1 := ih ht y hy
        have hprod : (p :: t).prod = p * t.prod := rfl
        rw [hprod]
        exact Nat.mul_le_mul_left p h1

private theorem list_prod_pos_of_forall (l : List Nat) (h : ∀ x ∈ l, 0 < x) : 0 < l.prod := by
  induction l with
  | nil => simp
  | cons a t ih =>
      rw [List.prod_cons]
      exact Nat.mul_pos (h a (by simp)) (ih (fun x hx => h x (by simp [hx])))

private theorem sum_map_zero_gen (l : List (Nat × Int)) : (l.map (fun _ => (0 : Int))).sum = 0 := by
  induction l with
  | nil => rfl
  | cons a t ih => simp [ih]

private theorem mul_sq_sq (p d : Nat) : (p * d) * (p * d) = p * (p * (d * d)) := by
  ac_rfl

theorem kernel2_zero_of_dominates_tail (w : Nat → Int)
    (hw : ∀ a b, 0 < a → 0 < b → w (a * b) = w a + w b)
    (p q r : Nat) (t : List Nat) (hp : 0 < p) (hq : 0 < q) (hr : 0 < r) (ht : ∀ x ∈ t, 0 < x)
    (hdom : q * (r :: t).prod ≤ p) :
    kernel2 w (p :: q :: r :: t) = 0 := by
  let rest := q :: r :: t
  let P := rest.prod
  let R := subsets rest
  have hrestpos : ∀ x ∈ rest, 0 < x := by
    intro x hx
    simp only [rest, List.mem_cons] at hx
    rcases hx with rfl | rfl | hx
    · exact hq
    · exact hr
    · exact ht x hx
  have hPpos : 0 < P := by
    dsimp [P, rest]
    exact list_prod_pos_of_forall rest hrestpos
  have hRpos : ∀ x ∈ R, 0 < x.1 := subsets_fst_pos rest hrestpos
  have hRle : ∀ x ∈ R, x.1 ≤ P := by
    intro x hx
    exact subsets_fst_le_prod rest hrestpos x hx
  have hprod : (p :: rest).prod = p * P := rfl
  have hwP : w (p * P) = w p + w P := hw p P hp hPpos
  have hw1 : w 1 = 0 := w_one_zero w hw
  rw [kernel2_eq_term_sum]
  have hsub : subsets (p :: rest) = R ++ R.map (fun x => (p * x.1, -x.2)) := rfl
  rw [hsub, List.map_append, List.sum_append]
  rw [List.map_map]
  have hlower : (R.map (fun x => if (p :: rest).prod < x.1 * x.1 then x.2 * (2 * w x.1 - w (p :: rest).prod) else 0)).sum = 0 := by
    have hzero : ∀ x ∈ R, (if (p :: rest).prod < x.1 * x.1 then x.2 * (2 * w x.1 - w (p :: rest).prod) else 0) = 0 := by
      intro x hx
      have hdle := hRle x hx
      have hnot : ¬ ((p :: rest).prod < x.1 * x.1) := by
        rw [hprod]
        have h1 : x.1 * x.1 ≤ P * P := Nat.mul_le_mul hdle hdle
        have h2 : P * P ≤ p * P := Nat.mul_le_mul_right P hdom
        omega
      simp only [hnot, ite_false]
    have hmap0 : R.map (fun x => if (p :: rest).prod < x.1 * x.1 then x.2 * (2 * w x.1 - w (p :: rest).prod) else 0) = R.map (fun _ => (0 : Int)) := by
      apply List.map_congr_left
      intro x hx
      exact hzero x hx
    rw [hmap0]
    exact sum_map_zero_gen R
  rw [hlower, Int.zero_add]
  simp only [Function.comp_def]
  change (R.map (fun x => if (p :: q :: r :: t).prod < p * x.1 * (p * x.1) then -x.2 * (2 * w (p * x.1) - w (p :: q :: r :: t).prod) else 0)).sum = 0
  have hmapped : (R.map (fun x => if (p :: rest).prod < (p * x.1) * (p * x.1) then (-x.2) * (2 * w (p * x.1) - w (p :: rest).prod) else 0)).sum
      = (R.map (fun x => (-x.2) * (2 * (w p + w x.1) - (w p + w P)))).sum := by
    have hfun : ∀ x ∈ R, (if (p :: rest).prod < (p * x.1) * (p * x.1) then (-x.2) * (2 * w (p * x.1) - w (p :: rest).prod) else 0) = (-x.2) * (2 * (w p + w x.1) - (w p + w P)) := by
      intro x hx
      have hdpos := hRpos x hx
      have hdx : w (p * x.1) = w p + w x.1 := hw p x.1 hp hdpos
      have hconv : P < p * (x.1 * x.1) → (p :: rest).prod < (p * x.1) * (p * x.1) := by
        intro hsmall
        rw [hprod, mul_sq_sq]
        exact Nat.mul_lt_mul_of_pos_left hsmall hp
      by_cases hc : P < p * (x.1 * x.1)
      · have hcc : (p :: rest).prod < (p * x.1) * (p * x.1) := hconv hc
        rw [ite_eq_left hcc]
        simp only [hdx, hwP, hprod]
      · have hcle : p * (x.1 * x.1) ≤ P := by omega
        have hd2pos : 0 < x.1 * x.1 := Nat.mul_pos hdpos hdpos
        have hp_le : p ≤ p * (x.1 * x.1) := by
          have := Nat.mul_le_mul_left p (Nat.succ_le_of_lt hd2pos)
          simpa using this
        have hdomP : P ≤ p := by
          have hPval : P = q * (r :: t).prod := rfl
          rw [hPval]
          exact hdom
        have hEqP : p = P := by omega
        have hEqD2 : x.1 * x.1 = 1 := by
          have hmul : p * (x.1 * x.1) = p * 1 := by omega
          exact Nat.mul_left_cancel hp hmul
        have hd_le_sq : x.1 ≤ x.1 * x.1 := by
          have := Nat.mul_le_mul_left x.1 (Nat.succ_le_of_lt hdpos)
          simpa using this
        have hEqD : x.1 = 1 := by omega
        have hncc : ¬ ((p :: rest).prod < (p * x.1) * (p * x.1)) := by
          intro hh
          have hsmall : P < p * (x.1 * x.1) := by
            have hh2 := hh
            rw [hprod, mul_sq_sq] at hh2
            exact Nat.lt_of_mul_lt_mul_left hh2
          exact hc hsmall
        have hwRest : w ((p :: rest).prod) = w p + w P := by
          rw [hprod, hwP]
        have hwP_eq : w P = w p := by rw [← hEqP]
        have hzeroexpr : 2 * (w p + 0) - (w p + w P) = 0 := by
          rw [hwP_eq]
          omega
        have hwRest1 : w (p * x.1) = w p := by
          rw [hEqD, Nat.mul_one]
        have hwx0 : w x.1 = 0 := by omega
        rw [ite_eq_right hncc]
        simp only [hwx0, hzeroexpr, Int.mul_zero]
    apply sum_map_congr_on R
    exact hfun
  rw [hmapped]
  -- algebraic splitting of the mapped sum
  have hsplit : (R.map (fun x => (-x.2) * (2 * (w p + w x.1) - (w p + w P)))).sum
      = (R.map (fun x => (-x.2) * (w p - w P))).sum + (R.map (fun x => (-x.2) * (2 * w x.1))).sum := by
    rw [← sum_map_add_gen]
    apply sum_map_congr_on R
    intro x hx
    have h1 : 2 * (w p + w x.1) - (w p + w P) = (w p - w P) + 2 * w x.1 := by omega
    rw [h1, Int.mul_add]
  rw [hsplit]
  have hmu0 : muSum rest = 0 := muSum_cons_zero q (r :: t)
  have hW0 : totalW w rest = 0 := totalW_zero_of_rank_ge_two w hw q r t hq hr ht
  have hpart1 : (R.map (fun x => (-x.2) * (w p - w P))).sum = 0 := by
    have hneg : (R.map (fun x => (-x.2) * (w p - w P))).sum = - ((R.map (fun x => x.2 * (w p - w P))).sum) := by
      have hfun : (fun x : Nat × Int => (-x.2) * (w p - w P)) = (fun x : Nat × Int => - (x.2 * (w p - w P))) := by
        funext x; rw [Int.neg_mul]
      rw [hfun]
      exact sum_map_neg_gen R _
    rw [hneg]
    have hcomm : (R.map (fun x => x.2 * (w p - w P))).sum = (R.map (fun x => (w p - w P) * x.2)).sum := by
      apply sum_map_congr_on R
      intro x hx
      rw [Int.mul_comm]
    rw [hcomm, sum_map_const_mul_gen]
    have hRmu : (R.map (fun x => x.2)).sum = muSum rest := rfl
    rw [hRmu, hmu0]
    simp
  have hpart2 : (R.map (fun x => (-x.2) * (2 * w x.1))).sum = 0 := by
    have hneg : (R.map (fun x => (-x.2) * (2 * w x.1))).sum = - ((R.map (fun x => x.2 * (2 * w x.1))).sum) := by
      have hfun : (fun x : Nat × Int => (-x.2) * (2 * w x.1)) = (fun x : Nat × Int => - (x.2 * (2 * w x.1))) := by
        funext x; rw [Int.neg_mul]
      rw [hfun]
      exact sum_map_neg_gen R _
    rw [hneg]
    have htw : (R.map (fun x => x.2 * (2 * w x.1))).sum = 2 * totalW w rest := by
      have hfun : (fun x : Nat × Int => x.2 * (2 * w x.1)) = (fun x : Nat × Int => 2 * (x.2 * w x.1)) := by
        funext x; rw [Int.mul_left_comm]
      rw [hfun, sum_map_const_mul_gen]
      rfl
    rw [htw, hW0]
    simp
  rw [hpart1, hpart2]
  simp

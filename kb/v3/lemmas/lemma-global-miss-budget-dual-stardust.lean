namespace Formal

structure Cell where
  n : Int
  b : Int
  k : Int
  d : Int
  e : Int

def feasible (r : Cell) (m : Int) : Prop :=
  0 ≤ m ∧ m ≤ r.k ∧ r.k - r.b ≤ m ∧ m ≤ r.n - r.b

def certified (z : Int) (r : Cell) : Prop :=
  feasible r r.d ∧ feasible r r.e ∧
  (z < r.n → r.d = min r.k (r.n - r.b)) ∧
  (r.n < z → r.d = max 0 (r.k - r.b))

def mass (r : Cell) (m : Int) : Int := r.n * (r.k - m) - r.b * r.k

theorem blockBound (z : Int) (rs : List Cell)
    (h : ∀ r ∈ rs, certified z r) :
    (rs.map (fun r => mass r r.d)).sum + z * (rs.map Cell.d).sum ≤
    (rs.map (fun r => mass r r.e)).sum + z * (rs.map Cell.e).sum := by
  induction rs with
  | nil => simp
  | cons a tail ih =>
    have ht := ih (fun r hr => h r (List.mem_cons_of_mem _ hr))
    obtain ⟨hd, he, hi, lo⟩ := h a (by simp)
    unfold feasible at hd he
    have ha : 0 ≤ (a.n - z) * (a.d - a.e) := by
      by_cases f : z < a.n
      · have hu := hi f
        exact Int.mul_nonneg (by omega) (by omega)
      by_cases g : a.n < z
      · have hl := lo g
        exact Int.mul_nonneg_of_nonpos_of_nonpos (by omega) (by omega)
      have hz : a.n - z = 0 := by omega
      rw [hz, Int.zero_mul]
      exact Int.le_refl _
    simp only [Int.sub_mul, Int.mul_sub] at ha
    simp only [List.map_cons, List.sum_cons, Int.mul_add]
    have hr : mass a a.d + z * a.d ≤ mass a a.e + z * a.e := by
      unfold mass
      simp only [Int.mul_sub]
      omega
    omega

theorem GlobalBudget : ∀ (z D : Int) (rs : List Cell),
    0 ≤ z → (∀ r ∈ rs, certified z r) →
    (rs.map Cell.d).sum ≤ D → (rs.map Cell.e).sum ≤ D →
    z * (D - (rs.map Cell.d).sum) = 0 →
    (rs.map (fun r => mass r r.d)).sum ≤ (rs.map (fun r => mass r r.e)).sum := by
  intro z D rs hz h _ he ht
  have h1 := blockBound z rs h
  have h2 := Int.mul_le_mul_of_nonneg_left he hz
  rw [Int.mul_sub] at ht
  omega

end Formal

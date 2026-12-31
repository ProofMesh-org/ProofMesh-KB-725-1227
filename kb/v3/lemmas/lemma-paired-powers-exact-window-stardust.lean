namespace Formal

def cell (d B q n : Nat) : Nat × Nat :=
  (if n % d = 0 then 1 else 0,
   if 2 ≤ d ∧ n % d = 0 ∧ 2 ≤ n / d ∧ n / d ≤ B then (n / d) % q + 1 else 0)

def rowEq (d B q : Nat) : Prop :=
  cell d B q 9 = cell d B q 27 ∧ cell d B q 49 = cell d B q 343 ∧
  cell d B q 169 = cell d B q 13 ∧ cell d B q 361 = cell d B q 19 ∧
  cell d B q 961 = cell d B q 31

def blind (D B q : Nat) : Prop :=
  ∀ d : Nat, 1 ≤ d → d ≤ D → rowEq d B q

def window (D B q : Nat) : Prop :=
  D ≤ 8 ∧ 49 ≤ B ∧ (q = 1 ∨ q = 2 ∨ q = 3 ∨ q = 6)

theorem Necessary : (∀ D B q : Nat, 7 ≤ D → 3 ≤ B → 1 ≤ q → blind D B q → window D B q) := by
  intro D B q hd hb hq h
  have h8 : D ≤ 8 := by
    apply Nat.le_of_not_lt
    intro h9
    have e := (h 9 (by decide) h9).1
    simp [cell, hb] at e
  have e := (h 3 (by decide) (by omega)).1
  have h9 : 9 ≤ B := by
    by_cases hB : 9 ≤ B
    · exact hB
    · simp [cell, hb, hB] at e
  have h7 : 7 ≤ B := by omega
  have e7 := (h 7 (by decide) hd).2.1
  have h49 : 49 ≤ B := by
    by_cases hB : 49 ≤ B
    · exact hB
    · simp [cell, h7, hB] at e7
  refine ⟨h8, h49, ?_⟩
  simp [cell, hb, h9] at e
  have hq9 : q ≤ 9 := by
    apply Nat.le_of_not_lt
    intro large
    rw [Nat.mod_eq_of_lt (show 3 < q by omega), Nat.mod_eq_of_lt large] at e
    contradiction
  have casesq : q = 1 ∨ q = 2 ∨ q = 3 ∨ q = 4 ∨ q = 5 ∨ q = 6 ∨ q = 7 ∨ q = 8 ∨ q = 9 := by omega
  rcases casesq with rfl|rfl|rfl|rfl|rfl|rfl|rfl|rfl|rfl <;> first | decide | (revert e; decide)
example : (∀ D B q : Nat, 7 ≤ D → 3 ≤ B → 1 ≤ q → blind D B q → window D B q) := Necessary

theorem Sufficient : (∀ D B q : Nat, window D B q → blind D B q) := by
  intro D B q hw d lo hi
  obtain ⟨h8, h49, hq⟩ := hw
  have h3 : 3 ≤ B := by omega
  have h7 : 7 ≤ B := by omega
  have h9 : 9 ≤ B := by omega
  have e3 : 3 % q = 9 % q := by
    rcases hq with rfl|rfl|rfl|rfl <;> decide
  have e7 : 7 % q = 49 % q := by
    rcases hq with rfl|rfl|rfl|rfl <;> decide
  have casesd : d = 1 ∨ d = 2 ∨ d = 3 ∨ d = 4 ∨ d = 5 ∨ d = 6 ∨ d = 7 ∨ d = 8 := by omega
  rcases casesd with rfl|rfl|rfl|rfl|rfl|rfl|rfl|rfl <;>
    simp [rowEq, cell, h3, h7, h9, h49, e3, e7]
example : (∀ D B q : Nat, window D B q → blind D B q) := Sufficient

theorem Boundary : (∀ D B q : Nat, 7 ≤ D → 3 ≤ B → 1 ≤ q → (blind D B q ↔ window D B q)) := by
  have h_Necessary : (∀ D B q : Nat, 7 ≤ D → 3 ≤ B → 1 ≤ q → blind D B q → window D B q) := Necessary
  have h_Sufficient : (∀ D B q : Nat, window D B q → blind D B q) := Sufficient
  intro D B q hd hb hq
  exact ⟨h_Necessary D B q hd hb hq, h_Sufficient D B q⟩
example : (∀ D B q : Nat, 7 ≤ D → 3 ≤ B → 1 ≤ q → (blind D B q ↔ window D B q)) := Boundary

end Formal
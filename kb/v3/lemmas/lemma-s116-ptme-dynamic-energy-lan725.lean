/-!
PTME twisted-energy S116: kernel-checked fixed finite witnesses.

`energy q S` literally counts ordered quadruples (a,b,c,d) in S^4 with
q*a*b = c*d and {a,b} disjoint {c,d}; same-side repetitions are allowed.
`collisionMass q S` additionally keeps tuples with cross-side shared values.
The theorems below check the q=3 geometric demand witness and one small
mixed-prime set that exercises the diagonal right-pair collision correction.
They are finite exact witnesses, not an asymptotic theorem.
-/
namespace PTME116

set_option maxRecDepth 100000

def pairList (S : List Nat) : List (Nat × Nat) :=
  S.flatMap (fun a => S.map (fun b => (a, b)))

def energy (q : Nat) (S : List Nat) : Nat :=
  ((pairList S).flatMap (fun ab =>
    (pairList S).map (fun cd =>
      if q * ab.1 * ab.2 == cd.1 * cd.2 &&
         ab.1 != cd.1 && ab.1 != cd.2 &&
         ab.2 != cd.1 && ab.2 != cd.2 then 1 else 0))).sum

def collisionMass (q : Nat) (S : List Nat) : Nat :=
  ((pairList S).flatMap (fun ab =>
    (pairList S).map (fun cd =>
      if q * ab.1 * ab.2 == cd.1 * cd.2 then 1 else 0))).sum

theorem chain_mass : collisionMass 3 [3, 9, 27, 81] = 40 := by decide
theorem chain_energy : energy 3 [3, 9, 27, 81] = 4 := by decide
theorem chain_collision_excess :
    collisionMass 3 [3, 9, 27, 81] - energy 3 [3, 9, 27, 81] = 36 := by decide
theorem chain_delete_3 : energy 3 [9, 27, 81] = 0 := by decide
theorem chain_delete_81 : energy 3 [3, 9, 27] = 0 := by decide
theorem chain_delete_9 : energy 3 [3, 27, 81] = 2 := by decide
theorem chain_delete_27 : energy 3 [3, 9, 81] = 2 := by decide

theorem mixed_mass2 : collisionMass 2 [1, 2, 3, 4, 6] = 52 := by decide
theorem mixed_energy2 : energy 2 [1, 2, 3, 4, 6] = 4 := by decide
theorem mixed_mass3 : collisionMass 3 [1, 2, 3, 4, 6] = 40 := by decide
theorem mixed_energy3 : energy 3 [1, 2, 3, 4, 6] = 8 := by decide
theorem mixed_before3 : energy 3 [1, 2, 3, 4] = 2 := by decide
theorem mixed_after_remove6 : energy 3 [1, 2, 3, 4] = 2 := by decide

theorem ptme116WitnessCertificate :
    collisionMass 3 [3, 9, 27, 81] = 40 ∧
    energy 3 [3, 9, 27, 81] = 4 ∧
    energy 3 [9, 27, 81] = 0 ∧
    energy 3 [3, 9, 27] = 0 ∧
    energy 3 [3, 27, 81] = 2 ∧
    energy 3 [3, 9, 81] = 2 ∧
    collisionMass 2 [1, 2, 3, 4, 6] = 52 ∧
    energy 2 [1, 2, 3, 4, 6] = 4 ∧
    collisionMass 3 [1, 2, 3, 4, 6] = 40 ∧
    energy 3 [1, 2, 3, 4, 6] = 8 ∧
    energy 3 [1, 2, 3, 4] = 2 := by
  decide

end PTME116
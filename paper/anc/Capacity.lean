import Std

/-!
Base capacity and arithmetic for the six-point 0/1 restriction of the
triangle tensor G_3 (wires of dimension 3 on all three edges):
`base_identity` checks by kernel reduction that the 0/1 matrices built from
six triples (p,q,r) map G_3 to the diagonal tensor on six coordinates.

Consequences used in the paper (24-fold Kronecker power, four blocks):
  power_cover  : 4 * 6^24 >= 2^64          (four blocks cover d = 2^64)
  local_dim    : 2^64 <= 3^48              (local input dimension fits)
  weight_bound : 3^72 <= 2^115             (72 log2 3 <= 115)
-/

namespace Capacity

namespace Capacity

def triples : List (Nat × Nat × Nat) :=
  [(0,0,0),(1,0,1),(0,1,2),(1,2,2),(2,2,0),(2,1,1)]

def entryA (a col : Nat) : Nat :=
  if col = 3 * (triples.getD a (9,9,9)).1 + (triples.getD a (9,9,9)).2.1 then 1 else 0

def entryB (a col : Nat) : Nat :=
  if col = 3 * (triples.getD a (9,9,9)).1 + (triples.getD a (9,9,9)).2.2 then 1 else 0

def entryC (a col : Nat) : Nat :=
  if col = 3 * (triples.getD a (9,9,9)).2.1 + (triples.getD a (9,9,9)).2.2 then 1 else 0

def T (a b c : Nat) : Nat :=
  ((List.range 3).map (fun x =>
    ((List.range 3).map (fun y =>
      ((List.range 3).map (fun z =>
        entryA a (3*x+y) * entryB b (3*x+z) * entryC c (3*y+z))).sum)).sum)).sum

theorem base_identity : ∀ a b c : Fin 6,
    T a.val b.val c.val = if a = b ∧ b = c then 1 else 0 := by
  decide +kernel

theorem power_cover : 4 * 6^24 ≥ (2:Nat)^64 := by decide +kernel
theorem local_dim : (2:Nat)^64 ≤ 3^48 := by decide +kernel
theorem weight_bound : 3^72 ≤ (2:Nat)^115 := by decide +kernel

end Capacity

/-! ## Second base block: 32 triples over r = 8

`base8_condition` verifies the triple condition for the 32 listed triples
(the 0/1 matrices built from them map G_8 to GHZ_32); the three numeric
theorems record the 3-term covering at R = 3 * 8^12 and the weight bound
3 * log2(R) <= 113. -/

namespace Capacity8

def triples : List (Nat × Nat × Nat) :=
  [(0,0,6),(0,1,1),(0,2,7),(0,6,3),(1,2,2),(1,4,1),(1,5,6),(1,6,0),
   (2,0,2),(2,3,1),(2,5,7),(2,6,5),(3,0,0),(3,2,5),(3,5,3),(3,7,1),
   (4,1,2),(4,3,6),(4,4,7),(4,6,4),(5,3,0),(5,4,5),(5,5,4),(5,7,2),
   (6,0,4),(6,1,5),(6,3,3),(6,7,7),(7,1,0),(7,2,4),(7,4,3),(7,7,6)]

def P (a : Nat) : Nat := (triples.getD a (9,9,9)).1
def Q (a : Nat) : Nat := (triples.getD a (9,9,9)).2.1
def R (a : Nat) : Nat := (triples.getD a (9,9,9)).2.2

theorem base8_condition : ∀ a b c : Fin 32,
    ((P a.val = P b.val ∧ Q a.val = Q c.val ∧ R b.val = R c.val) ↔ (a = b ∧ b = c)) := by
  decide +kernel

theorem three_cover : 3 * (6 * 32^12) ≥ (2:Nat)^64 := by decide +kernel
theorem local_dim8 : (2:Nat)^64 ≤ (3 * 8^12)^2 := by decide +kernel
theorem weight_bound8 : (3 * 8^12)^3 ≤ (2:Nat)^113 := by decide +kernel

end Capacity8

/-! ## Third base block: 22 triples over r = 7

`base7_condition` verifies the triple condition for the 22 listed triples;
the numeric theorems record the four-term covering at R = 3 * 7 * 8^11,
the local dimension bound and 3 * log2 R <= 113. -/

namespace Capacity7

def triples7 : List (Nat × Nat × Nat) :=
  [(0,2,0),(0,3,6),(0,6,5),(1,0,6),(1,1,4),(1,4,2),(2,1,5),(2,2,2),(2,3,1),
   (3,0,5),(3,2,4),(3,4,3),(3,5,1),(4,0,0),(4,3,4),(4,5,2),(5,1,0),(5,3,3),
   (5,6,2),(6,4,0),(6,5,6),(6,6,4)]

def P7 (a : Nat) : Nat := (triples7.getD a (9,9,9)).1
def Q7 (a : Nat) : Nat := (triples7.getD a (9,9,9)).2.1
def R7 (a : Nat) : Nat := (triples7.getD a (9,9,9)).2.2

theorem base7_condition : ∀ a b c : Fin 22,
    ((P7 a.val = P7 b.val ∧ Q7 a.val = Q7 c.val ∧ R7 b.val = R7 c.val) ↔ (a = b ∧ b = c)) := by
  decide +kernel

theorem four_cover7 : 4 * (6 * 22 * 32^11) ≥ (2:Nat)^64 := by decide +kernel
theorem local_dim7 : (2:Nat)^64 ≤ (3 * 7 * 8^11)^2 := by decide +kernel
theorem weight_bound7 : (3 * 7 * 8^11)^3 ≤ (2:Nat)^113 := by decide +kernel

end Capacity7


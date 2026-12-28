import Std

/-! Benchmarks for the project cards, separate from the paper.
Use rational minutes unless the statement specifies otherwise. -/
namespace Bench

def mx (x y : Rat) := if x ≤ y then y else x
def mn (x y : Rat) := if x ≤ y then x else y

/-- Q02. x, y and z are the start times for kettle setup, boiling and tea prep.
The two manual tasks are disjoint. The boiling interval may overlap tea prep. -/
def feasible (a b c t : Rat) : Prop :=
  ∃ x y z : Rat, 0 ≤ x ∧ 0 ≤ z ∧ x+a ≤ y ∧
    (x+a ≤ z ∨ z+c ≤ x) ∧ y+b ≤ t ∧ z+c ≤ t

theorem tea (a b c t : Rat) (hb : 0 ≤ b) (ha : 0 ≤ a) :
    feasible a b c t ↔ a + mx b c ≤ t := by
  constructor
  · rintro ⟨x,y,z,hx,hz,hxy,sep,hy,hz'⟩
    unfold mx
    split <;> grind
  · intro h
    refine ⟨0,a,a,?_⟩
    unfold mx at h
    split at h <;> grind

theorem benchmark : feasible 1 15 4 16 ∧ (∀ t, feasible 1 15 4 t → 16 ≤ t) ∧
    (1+15+4:Rat) = 20 := by
  have b := tea 1 15 4
  refine ⟨(b 16 (by grind) (by grind)).mpr (by decide +kernel), ?_, by decide +kernel⟩
  intro t ht
  have h := (b t (by grind) (by grind)).mp ht
  have e : mx 15 4 = 15 := by decide +kernel
  rw [e] at h
  grind

/-- Q03. The competing critical path limits the saving. -/
theorem saving (b c d : Rat) (hd : 0 ≤ d) :
    mx b c - mx (b-d) c = mn d (mx 0 (b-c)) := by
  unfold mn mx
  repeat' split
  all_goals grind

/-- Q04 and Q05. The two-state decisions have the same algebra. -/
theorem information (p : Rat) : 1 - mx p (1-p) = mn p (1-p) := by
  unfold mn mx
  repeat' split
  all_goals grind

theorem audit (h k : Rat) :
    12+h-k - mx 12 (11+2*h) = mn h (1-h) - k := by
  unfold mn mx
  repeat' split
  all_goals grind

/-- Q06-07. Fair independent bits, conditional expected cost of B is
    (11+23)/2 = 17 after either one bit. Both reveal an 11 or 16 optimum. -/
theorem parity (c : Rat) (hc : 0 ≤ c) :
    mn 16 (c + mn (mn 16 17) (c + 27/2)) = mn 16 (27/2 + 2*c) := by
  have q : mn 16 17 = 16 := by decide +kernel
  rw [q]
  unfold mn
  repeat' split
  all_goals grind

theorem parity_numbers : ((11+23)/2 : Rat) = 17 ∧ ((11+16)/2 : Rat) = 27/2 ∧
    mn 16 (27/2+2*(1/2)) = 29/2 ∧ mn 16 (27/2+2*(5/4)) = 16 := by decide +kernel

theorem study (p : Rat) : 6 < mx 3 (8*p) ↔ 3 < 4*p := by
  unfold mx
  split <;> grind

theorem combo (v : Rat) : 13 < 7+4+v ↔ 2 < v := by grind

end Bench

import Std

/-!
Finite check for the paper's 64-bit specification. The external spectral
inequality and monotonicity of the real logarithm are not axioms in this file.
We check an integer power comparison, the rational interval contradiction,
and the exact coefficient calculation for the star construction.
-/
namespace Screen

theorem log_comparisons : (129:Nat)^64 < 2*128^64 ∧ 3 < 2^2 := by decide +kernel

theorem interval_gap :
    (31:Rat)/32 * (96-(83+3)) > 192/32 + 3 := by decide +kernel

theorem obstruction (e z w k : Rat) (he : e ≤ 1/32) (hw : w ≤ 83)
    (hz : z ≤ w + 3) (hk : k ≤ 3)
    (spectral : (1-e)*(96-z) ≤ e*192 + k) : False := by
  have r : (1:Rat)/32 * 32 = 1 := by decide +kernel
  have a : e*32 ≤ 1 := by
    have := Rat.mul_le_mul_of_nonneg_right he (show (0:Rat) ≤ 32 by grind)
    grind
  have b := Rat.mul_nonneg (show 0 ≤ 1-e by grind) (show 0 ≤ 86-z by grind)
  grind

/-- For inputs i,j on the two wires, the three local output indices
    a,b,c must satisfy a=i=j, b=i, c=j. -/
def coeff (a b c i j : Nat) : Nat :=
  if a = i ∧ i = j ∧ b = i ∧ c = j then 1 else 0

def star (d a b c : Nat) :=
  ((List.range d).map (fun i =>
    ((List.range d).map (fun j => coeff a b c i j)).sum)).sum

theorem sum_append (l r : List Nat) : (l ++ r).sum = l.sum + r.sum := by
  induction l with
  | nil => simp
  | cons i xs ih => simp [ih, Nat.add_assoc]

theorem sum_zero (l : List Nat) : (l.map (fun _ => (0:Nat))).sum = 0 := by
  induction l with
  | nil => simp
  | cons i xs ih => simp [ih]

theorem spike (d a : Nat) (ha : a < d) :
    ((List.range d).map (fun i => if a = i then 1 else 0)).sum = 1 := by
  induction d with
  | zero => omega
  | succ d ih =>
    rw [List.range_succ, List.map_append, sum_append]
    by_cases h : a = d
    · subst a
      have aux : ∀ l : List Nat, (∀ i ∈ l, i < d) →
          (l.map (fun i => if d = i then 1 else 0)).sum = 0 := by
        intro l
        induction l with
        | nil => simp
        | cons x xs ih' =>
          intro h'
          have hx := h' x (by simp)
          have hh := ih' (fun i hi => h' i (by simp [hi]))
          simp [show d ≠ x by omega, hh]
      rw [aux _ (by simp)]
      simp
    · rw [ih (by omega)]
      simp [h]

theorem exact_star (d a b c : Nat) (ha : a < d) :
    star d a b c = if a = b ∧ a = c then 1 else 0 := by
  unfold star
  have inner (i : Nat) :
      ((List.range d).map (fun j => coeff a b c i j)).sum =
        if a = i ∧ a = b ∧ a = c then 1 else 0 := by
    split
    next h =>
      have e : (fun j => coeff a b c i j) = (fun j => if a = j then 1 else 0) := by
        funext j
        unfold coeff
        grind
      rw [e]; exact spike d a ha
    next h =>
      have e : (fun j => coeff a b c i j) = (fun _ : Nat => (0:Nat)) := by
        funext j
        unfold coeff
        grind
      rw [e, sum_zero]
  simp only [inner]
  split
  next h =>
    obtain ⟨rfl,rfl⟩ := h
    simpa using spike d a ha
  next h => simp [h, sum_zero]

theorem star_capacity : 2 * 64 = (128:Nat) := by decide

end Screen

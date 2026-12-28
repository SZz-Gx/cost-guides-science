import Std

/-!
All monetary quantities are in units of the loss on a false acceptance.
p = success probability, g = unconditional positive payoff, t = batch price cap.
prefix j is the mass of failures detected by the first j tests.
-/

namespace CGS

def pos (x : Rat) : Rat := if x ≤ 0 then 0 else x
def cap (g t : Rat) (j : Nat) : Rat := g - pos (g - j * t)
def residual (g t : Rat) (j : Nat) : Rat := pos (g - j * t)
def cum (f : Nat → Rat) : Nat → Rat
  | 0 => 0
  | n+1 => cum f n + f n

theorem cast_nn (j : Nat) : (0 : Rat) ≤ j :=
  Rat.natCast_le_natCast.mpr (Nat.zero_le j)

theorem cap_le (g t : Rat) (j : Nat) :
    cap g t j ≤ g ∧ cap g t j ≤ j * t := by
  unfold cap pos
  split <;> (try split) <;> grind

theorem cap_zero (g t : Rat) (hg : 0 ≤ g) : cap g t 0 = 0 := by
  unfold cap pos
  split <;> (try split) <;> grind

theorem increment (g t : Rat) (ht : 0 ≤ t) (j : Nat) :
    0 ≤ cap g t (j+1) - cap g t j ∧ cap g t (j+1) - cap g t j ≤ t := by
  unfold cap pos
  split <;> (try split) <;> grind

theorem cum_le (f h : Nat → Rat) (n : Nat) (bound : ∀ i, i < n → f i ≤ h i) :
    cum f n ≤ cum h n := by
  induction n with
  | zero => exact Rat.le_refl
  | succ n ih =>
    have a := ih (fun i hi => bound i (by omega))
    have b := bound n (by omega)
    simp only [cum]
    grind

def fee (x : Nat → Rat) (k : Nat) : Rat := cum (fun j => 1 - x j) k

/-- Total failure mass is 1-p. No fixed set of size j has gross value above jt. -/
structure Profile (p g t : Rat) (n : Nat) (x : Nat → Rat) : Prop where
  empty : x 0 = 0
  mass : ∀ j, j ≤ n → x j ≤ 1-p
  batch : ∀ j, j ≤ n → x j ≤ 1-p-g+j*t

def envelope (p g t : Rat) (j : Nat) : Rat :=
  if j = 0 then 0 else 1-p-g + cap g t j

theorem dominates {p g t : Rat} {n : Nat} {x : Nat → Rat}
    (h : Profile p g t n x) (j : Nat) (hj : j ≤ n) : x j ≤ envelope p g t j := by
  have m := h.mass j hj
  have b := h.batch j hj
  have e := h.empty
  unfold envelope cap pos
  split <;> (try split) <;> grind

/-- Upper bound for any list length, including the empty list. -/
theorem value_bound {p g t c : Rat} {n k : Nat} {x : Nat → Rat}
    (h : Profile p g t n x) (hk : k ≤ n) (hc : 0 ≤ c) :
    pos (x k - (1-p-g)) - c * fee x k ≤
    pos (envelope p g t k - (1-p-g)) - c * fee (envelope p g t) k := by
  have a := dominates h k hk
  have b : fee (envelope p g t) k ≤ fee x k := by
    apply cum_le
    intro j hj
    have := dominates h j (by omega)
    grind
  have b' := Rat.mul_le_mul_of_nonneg_left b hc
  unfold pos
  split <;> (try split) <;> grind

/-- Test 0 receives the excess mass. Every other atom has mass at most t. -/
def atom (p g t : Rat) (j : Nat) : Rat :=
  envelope p g t (j+1) - envelope p g t j

theorem atom_bounds (p g t : Rat) (hg : 0 ≤ g) (ht : 0 ≤ t)
    (hd : 0 ≤ 1-p-g) (j : Nat) :
    0 ≤ atom p g t j ∧ atom p g t j ≤ (if j = 0 then 1-p-g else 0) + t := by
  have h := increment g t ht j
  have e := cap_zero g t hg
  unfold atom envelope
  split <;> (try split) <;> grind

theorem attain_prefix (p g t : Rat) (k : Nat) :
    cum (atom p g t) k = envelope p g t k := by
  induction k with
  | zero => simp [cum, envelope]
  | succ k ih => rw [cum, ih, atom]; grind

theorem total_mass {p g t : Rat} {n : Nat} (hn : 0 < n) (h : g ≤ n*t) :
    cum (atom p g t) n = 1-p := by
  rw [attain_prefix]
  unfold envelope cap pos
  split <;> (try split) <;> grind

/-- A Boolean mask is an arbitrary subset, with tests indexed from 0. -/
def selectSum (a : Nat → Rat) (s : Nat → Bool) (n : Nat) :=
  cum (fun i => if s i then a i else 0) n

def count (s : Nat → Bool) (n : Nat) :=
  cum (fun i => if s i then (1 : Rat) else 0) n

theorem all_batches {p g t : Rat} (hg : 0 ≤ g) (ht : 0 ≤ t)
    (hd : 0 ≤ 1-p-g) (s : Nat → Bool) (n : Nat) :
    selectSum (atom p g t) s n ≤ 1-p-g + count s n * t := by
  induction n with
  | zero => simp only [selectSum, count, cum]; grind
  | succ n ih =>
    have a := atom_bounds p g t hg ht hd n
    by_cases hn : n = 0
    · subst n
      simp only [selectSum, count, cum]
      split <;> (try split) <;> grind
    · rw [if_neg hn] at a
      simp only [selectSum, count, cum] at ih ⊢
      split <;> (try split) <;> grind

theorem price_exact (p g t : Rat) (ht : t ≤ g) :
    atom p g t 0 - (1-p-g) = t := by
  unfold atom envelope cap pos
  simp <;> grind

/-- The residual is nonnegative and drops by at most t per test. -/
theorem residual_step (g t : Rat) (ht : 0 ≤ t) (j : Nat) :
    0 ≤ residual g t j ∧ 0 ≤ residual g t (j+1) ∧
    residual g t j - residual g t (j+1) ≤ t ∧
    residual g t (j+1) ≤ residual g t j := by
  have h := increment g t ht j
  have hj : 0 ≤ residual g t j := by unfold residual pos; split <;> grind
  have hj' : 0 ≤ residual g t (j+1) := by unfold residual pos; split <;> grind
  unfold cap at h
  unfold residual at *
  grind

theorem trapezoid (g t : Rat) (ht : 0 ≤ t) (j : Nat) :
    let a := residual g t j
    let b := residual g t (j+1)
    a*a - b*b ≤ t*(a+b) := by
  have h := residual_step g t ht j
  have h' := Rat.mul_le_mul_of_nonneg_right h.2.2.1
    (show 0 ≤ residual g t j + residual g t (j+1) by grind)
  dsimp
  grind

theorem telescoping (g t : Rat) (ht : 0 ≤ t) (hg : 0 ≤ g) (k : Nat) :
    let r := residual g t k
    g*g-r*r ≤ t*(2*cum (residual g t) k - g + r) := by
  have h0 : residual g t 0 = g := by unfold residual pos; split <;> grind
  induction k with
  | zero => simp only [h0, cum]; grind
  | succ k ih =>
    have st := trapezoid g t ht k
    simp only [cum]
    grind

/-- Write D_k for the expected paid count at the envelope. -/
theorem fee_eq (p g t : Rat) (hg : 0 ≤ g) (k : Nat) (hk : 1 ≤ k) :
    fee (envelope p g t) k = 1 + ((k:Rat)-1)*p + cum (residual g t) k - g := by
  have h0 : residual g t 0 = g := by unfold residual pos; split <;> grind
  unfold fee
  induction k with
  | zero => omega
  | succ k ih =>
    by_cases h : k = 0
    · subst k
      simp only [cum, h0, envelope, if_true]
      grind
    · have aux := ih (by omega)
      have ev : envelope p g t k = 1 - p - residual g t k := by
        unfold envelope cap residual
        rw [if_neg h]
        grind
      simp only [cum, ev]
      grind

theorem area_bound (g t : Rat) (ht : 0 ≤ t) (htu : t ≤ g) (k : Nat) (hk : 1 ≤ k) :
    g * (cap g t k - t) ≤ 2 * t * (cum (residual g t) k - g) := by
  have hg : 0 ≤ g := by grind
  have a := telescoping g t ht hg k
  have b : t ≤ cap g t k := by
    have c : (1:Rat) ≤ k := Rat.natCast_le_natCast.mpr hk
    have d := Rat.mul_le_mul_of_nonneg_right c ht
    unfold cap pos
    split <;> grind
  have h := Rat.mul_nonneg (residual_step g t ht k).1 (show 0 ≤ cap g t k - t by grind)
  change g * ((g - residual g t k) - t) ≤ _
  change 0 ≤ residual g t k * (g - residual g t k - t) at h
  grind

theorem cap_gross (p g t : Rat) (ht : 0 ≤ t) (hgt : t ≤ g) (k : Nat) (hk : 1 ≤ k) :
    pos (envelope p g t k - (1-p-g)) = cap g t k := by
  have kn := Rat.mul_nonneg (cast_nn k) ht
  unfold envelope
  rw [if_neg (show k ≠ 0 by omega)]
  unfold cap pos
  split <;> (try split) <;> grind

/-- A division-free comparison of the two break-even test prices. -/
theorem ratio_envelope (p g t : Rat) (hp : 0 ≤ p) (ht : 0 ≤ t)
    (hgt : t ≤ g) (hd : 0 ≤ 1-p-g) (k n : Nat) (hk : 1 ≤ k) (kn : k ≤ n) :
    cap g t k * (2 + ((n:Rat)-1)*(2*p+g)) ≤ 2*n*t*fee (envelope p g t) k := by
  have hg : 0 ≤ g := by grind
  have c := (cap_le g t k).2
  have b := area_bound g t ht hgt k hk
  have v := Rat.mul_le_mul_of_nonneg_right c hp
  have line : cap g t k * (2*p+g) + t*(2-2*p-g) ≤ 2*t*fee (envelope p g t) k := by
    rw [fee_eq p g t hg k hk]
    grind
  have q := Rat.mul_le_mul_of_nonneg_left line (cast_nn n)
  have nt := Rat.mul_le_mul_of_nonneg_right (Rat.natCast_le_natCast.mpr kn) ht
  have s := Rat.mul_nonneg (show 0 ≤ 2-2*p-g by grind)
    (show 0 ≤ n*t - cap g t k by grind)
  grind

theorem ratio_bound {p g t : Rat} {k n : Nat} {x : Nat → Rat}
    (h : Profile p g t n x) (hp : 0 ≤ p) (ht : 0 ≤ t) (hgt : t ≤ g)
    (hd : 0 ≤ 1-p-g) (hk : 1 ≤ k) (kn : k ≤ n) :
    pos (x k - (1-p-g)) * (2 + ((n:Rat)-1)*(2*p+g)) ≤ 2*n*t*fee x k := by
  have line := ratio_envelope p g t hp ht hgt hd k n hk kn
  have q := dominates h k kn
  have m : pos (x k - (1-p-g)) ≤ cap g t k := by
    rw [← cap_gross p g t ht hgt k hk]
    unfold pos
    split <;> split <;> grind
  have hn : (1:Rat) ≤ n := Rat.natCast_le_natCast.mpr (Nat.le_trans hk kn)
  have z := Rat.mul_nonneg (show 0 ≤ (n:Rat)-1 by grind) (show 0 ≤ 2*p+g by grind)
  have l := Rat.mul_le_mul_of_nonneg_right m (show 0 ≤ 2 + ((n:Rat)-1)*(2*p+g) by grind)
  have b : fee (envelope p g t) k ≤ fee x k := by
    apply cum_le
    intro j hj
    have := dominates h j (by omega)
    grind
  have nt := Rat.mul_nonneg (cast_nn n) ht
  have r := Rat.mul_le_mul_of_nonneg_left b (show 0 ≤ 2*n*t by grind)
  exact Rat.le_trans l (Rat.le_trans line r)

theorem sum_linear (g t : Rat) (ht : 0 ≤ t) (k : Nat) (h : k*t ≤ g) :
    2 * cum (residual g t) k = 2*k*g - (k:Rat)*(k-1)*t := by
  induction k with
  | zero => simp only [cum]; grind
  | succ k ih =>
    have hk : k*t ≤ g := by grind
    have a := ih hk
    have b : residual g t k = g-k*t := by unfold residual pos; split <;> grind
    rw [cum, b]
    grind

theorem ratio_sharp (p g t : Rat) (ht : 0 ≤ t) (n : Nat) (hn : 1 ≤ n)
    (h : g = n*t) :
    2*fee (envelope p g t) n = 2 + ((n:Rat)-1)*(2*p+g) ∧ cap g t n = g := by
  have hg : 0 ≤ g := h.symm ▸ Rat.mul_nonneg (cast_nn n) ht
  have s := sum_linear g t ht n (by grind)
  rw [fee_eq p g t hg n hn]
  constructor
  · subst g; grind
  · unfold cap pos; split <;> grind

end CGS

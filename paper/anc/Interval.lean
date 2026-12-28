import Std

/-! Two orders give a universal lower price. A one-parameter family realizes
    the interval. Statements use cross products and doubled expected counts. -/
namespace Interval

def checks (f : Nat → Bool) : List Nat → Nat
  | [] => 0
  | i :: xs => if f i then 1 else 1 + checks f xs

theorem count_le (f : Nat → Bool) (xs : List Nat) :
    checks f xs ≤ xs.length := by
  induction xs with
  | nil => simp [checks]
  | cons i xs ih => simp only [checks, List.length_cons]; split <;> omega

theorem append_one (f : Nat → Bool) (xs : List Nat) (i : Nat) :
    checks f (xs ++ [i]) = checks f xs + (if xs.any f then 0 else 1) := by
  induction xs with
  | nil => simp [checks]
  | cons j xs ih =>
    cases e : f j <;> simp [checks, e, ih] <;> omega

theorem forward_reverse (f : Nat → Bool) (xs : List Nat) (h : xs.any f = true) :
    checks f xs + checks f xs.reverse ≤ xs.length + 1 := by
  induction xs with
  | nil => simp at h
  | cons i xs ih =>
    rw [List.reverse_cons, append_one, checks, List.length_cons]
    cases e : f i with
    | true =>
      have q := count_le f xs.reverse
      rw [List.length_reverse] at q
      simp only [if_true]; split <;> omega
    | false =>
      simp only [List.any_cons, e, Bool.false_or] at h
      have hr : xs.reverse.any f = true := by simpa using h
      have q := ih h
      simp only [hr, if_true, Bool.false_eq_true, if_false]
      omega

structure Bad (order : List Nat) where
  f : Nat → Bool
  hits : order.any f = true
  w : Rat
  hw : 0 ≤ w

def total {o : List Nat} : List (Bad o) → Rat
  | [] => 0
  | r :: rs => r.w + total rs

def paid {o : List Nat} (xs : List Nat) : List (Bad o) → Rat
  | [] => 0
  | r :: rs => r.w * checks r.f xs + paid xs rs

theorem expected_pair {o : List Nat} (rs : List (Bad o)) :
    paid o rs + paid o.reverse rs ≤ total rs * ((o.length:Rat) + 1) := by
  induction rs with
  | nil => simp only [paid, total]; grind
  | cons r rs ih =>
    have a := Rat.natCast_le_natCast.mpr (forward_reverse r.f o r.hits)
    rw [Rat.natCast_add, Rat.natCast_add] at a
    have b := Rat.mul_le_mul_of_nonneg_left a r.hw
    simp only [paid, total]
    grind

theorem one_order {o : List Nat} (rs : List (Bad o)) (p : Rat) (h : total rs = 1-p) :
    let n := (o.length:Rat)
    2*(p*n + paid o rs) ≤ 2 + (n-1)*(1+p) ∨
    2*(p*n + paid o.reverse rs) ≤ 2 + (n-1)*(1+p) := by
  have a := expected_pair rs
  rw [h] at a
  dsimp
  grind

/-- One distinguished singleton has mass e+s, the other n-1 each have mass s. -/
def covered (e s : Rat) (k : Nat) : Rat := if k = 0 then 0 else e+k*s
def duration (e s : Rat) : Nat → Rat
  | 0 => 0
  | k+1 => duration e s k + (1 - covered e s k)

theorem duration_poly (e s : Rat) (k : Nat) (hk : 1 ≤ k) :
    2 * duration e s k = 2*k - 2*((k:Rat)-1)*e - (k:Rat)*(k-1)*s := by
  induction k with
  | zero => omega
  | succ k ih =>
    by_cases h : k = 0
    · subst k
      simp only [duration, covered, if_true]
      grind
    · have a := ih (by omega)
      rw [duration, covered, if_neg h]
      grind

theorem duration_full (e s p : Rat) (n : Nat) (hn : 1 ≤ n) (h : e+n*s = 1-p) :
    2 * duration e s n = 2 + ((n:Rat)-1)*(1+p-e) := by
  rw [duration_poly e s n hn]
  have q : p = 1-e-n*s := by grind
  rw [q]
  grind

theorem avg_decreases (e s : Rat) (he : 0 ≤ e) (hs : 0 ≤ s)
    (n k : Nat) (hk : 1 ≤ k) (kn : k ≤ n) :
    k * duration e s n ≤ n * duration e s k := by
  have a := duration_poly e s k hk
  have b := duration_poly e s n (Nat.le_trans hk kn)
  have d := Rat.natCast_le_natCast.mpr kn
  have knn : (0:Rat) ≤ k := Rat.natCast_le_natCast.mpr (Nat.zero_le k)
  have nnn : (0:Rat) ≤ n := Rat.natCast_le_natCast.mpr (Nat.zero_le n)
  have z := Rat.mul_nonneg (Rat.mul_nonneg knn nnn) hs
  have q := Rat.mul_nonneg (show 0 ≤ (n:Rat)-k by grind)
    (show 0 ≤ 2*e + (k:Rat)*n*s by grind)
  have a' := congrArg (fun v => (n:Rat)*v) a
  have b' := congrArg (fun v => (k:Rat)*v) b
  dsimp at a' b'
  grind

/-- x is the mass covered by a k-set. It can contain the extra mass at most once. -/
theorem gross_bound (e s p g x : Rat) (n k : Nat)
    (he : e ≤ 1-p-g) (h : e+n*s = 1-p) (hx : x ≤ e+k*s)
    (hg : 0 ≤ g) (kn : k ≤ n) :
    n * (if x ≤ 1-p-g then 0 else x - (1-p-g)) ≤ k * g := by
  have nn : (0:Rat) ≤ n := Rat.natCast_le_natCast.mpr (Nat.zero_le n)
  have km : (0:Rat) ≤ k := Rat.natCast_le_natCast.mpr (Nat.zero_le k)
  have r := Rat.mul_nonneg km hg
  have d := Rat.natCast_le_natCast.mpr kn
  have z := Rat.mul_nonneg (show 0 ≤ (n:Rat)-k by grind) (show 0 ≤ 1-p-g-e by grind)
  have w := Rat.mul_le_mul_of_nonneg_left hx nn
  have q : p = 1-e-n*s := by grind
  rw [q] at z ⊢
  split <;> grind

theorem full_optimal (n k g w dk dn : Rat)
    (hn : 0 < n) (hg : 0 ≤ g) (hd : 0 ≤ dn)
    (hw : n*w ≤ k*g) (hc : k*dn ≤ n*dk) : w*dn ≤ g*dk := by
  have a := Rat.mul_le_mul_of_nonneg_right hw hd
  have b := Rat.mul_le_mul_of_nonneg_right hc hg
  apply Rat.le_of_mul_le_mul_left _ hn
  grind


/-- For a test i, x is the mass covered by all the other tests.
    Its complement within the failure mass fails only i. -/
theorem omitted (p g x : Rat) (h : x ≤ 1-p-g) : g ≤ (1-p)-x := by grind

/-- Every new prefix covers at least its new singleton-failure mass. -/
theorem tail_floor (x : Nat → Rat) (g : Rat) (k n : Nat) (kn : k ≤ n)
    (h : ∀ j, j < n → g ≤ x (j+1) - x j) :
    ((n:Rat)-k)*g ≤ x n - x k := by
  induction n with
  | zero => have : k = 0 := by omega
            subst k
            grind
  | succ n ih =>
    by_cases hk : k = n+1
    · subst k; grind
    · have a := ih (by omega) (fun j hj => h j (by omega))
      have b := h n (by omega)
      grind

def charge (x : Nat → Rat) : Nat → Rat
  | 0 => 0
  | k+1 => charge x k + (1 - x k)

theorem zero_proper_cost (x : Nat → Rat) (p g : Rat) (n : Nat)
    (h0 : x 0 = 0) (h : ∀ j, j < n → g ≤ x (j+1) - x j) (hn : x n = 1-p)
    (k : Nat) (kn : k ≤ n) :
    duration (1-p-n*g) g k ≤ charge x k := by
  induction k with
  | zero => exact Rat.le_refl
  | succ k ih =>
    have a := ih (by omega)
    have b := tail_floor x g k n (by omega) h
    rw [duration, charge, covered]
    split <;> grind

theorem proper_set (p g e s x : Rat) (n k : Nat) (kn : k < n)
    (hs : g ≤ s) (hg : 0 ≤ g) (h : e+n*s = 1-p) (hx : x ≤ e+k*s) :
    x ≤ 1-p-g := by
  have d := Rat.natCast_le_natCast.mpr (show k+1 ≤ n by omega)
  have a := Rat.mul_le_mul_of_nonneg_right d (show 0 ≤ s by grind)
  grind

theorem batch_curve (n k g c w : Rat) (hn : 0 < n) (hk : 0 ≤ k)
    (kn : k ≤ n) (hw : n*w ≤ k*g) :
    w-k*c ≤ (if g ≤ n*c then 0 else g-n*c) := by
  split
  next h =>
    have a := Rat.mul_le_mul_of_nonneg_left h hk
    apply Rat.le_of_mul_le_mul_left _ hn
    grind
  next h =>
    have a := Rat.mul_nonneg (show 0 ≤ n-k by grind) (show 0 ≤ g-n*c by grind)
    apply Rat.le_of_mul_le_mul_left _ hn
    grind

/-- Recover the excess mass parameter for any proposed doubled full count d. -/
theorem interpolate (n p d eMax : Rat) (hn : 1 < n)
    (lo : 2 + (n-1)*(1+p-eMax) ≤ d) (hi : d ≤ 2 + (n-1)*(1+p)) :
    ∃ e : Rat, 0 ≤ e ∧ e ≤ eMax ∧ d = 2 + (n-1)*(1+p-e) := by
  have hn' : 0 < n-1 := by grind
  let e := (2+(n-1)*(1+p)-d)/(n-1)
  have h : e*(n-1) = 2+(n-1)*(1+p)-d := Rat.div_mul_cancel (by grind)
  refine ⟨e, ?_, ?_, ?_⟩
  · apply Rat.le_of_mul_le_mul_left _ hn'; grind
  · apply Rat.le_of_mul_le_mul_left _ hn'; grind
  · grind

end Interval

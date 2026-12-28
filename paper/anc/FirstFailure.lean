import Std

/-!
A binary test returns true on failure. An empty failure set is the good world.
Exact rational arithmetic. No independence assumption.
-/

namespace CGS

abbrev World := Nat → Bool

inductive Plan where
  | stop (take : Bool)
  | ask (i : Nat) (pass fail : Plan)

/-- A bad world has payoff -1 if accepted. The good payoff is supplied separately. -/
def run (cost : Nat → Rat) (f : World) (u : Rat) : Plan → Rat
  | .stop b => if b then u else 0
  | .ask i l r => (if f i then run cost f u r else run cost f u l) - cost i

/-- Prune every failure branch, keeping the all-pass path. -/
def prune : Plan → Plan
  | .stop b => .stop b
  | .ask i l _ => .ask i (prune l) (.stop false)

theorem bad_nonpos (cost : Nat → Rat) (hc : ∀ i, 0 ≤ cost i)
    (f : World) (t : Plan) : run cost f (-1) t ≤ 0 := by
  induction t with
  | stop b => cases b <;> simp [run] <;> decide
  | ask i l r hl hr =>
    have h := hc i
    cases e : f i <;> simp [run, e] <;> grind

theorem prune_bad (cost : Nat → Rat) (hc : ∀ i, 0 ≤ cost i)
    (f : World) (t : Plan) : run cost f (-1) t ≤ run cost f (-1) (prune t) := by
  induction t with
  | stop b => simp [prune] <;> grind
  | ask i l r hl hr =>
    have hr' := bad_nonpos cost hc f r
    cases e : f i <;> simp [prune, run, e] <;> grind

theorem prune_good (cost : Nat → Rat) (u : Rat) (t : Plan) :
    run cost (fun _ => false) u (prune t) = run cost (fun _ => false) u t := by
  induction t with
  | stop b => rfl
  | ask i l r hl hr => simp [prune, run, hl]

/-- Move each bad world to the first index it fails in a full order. -/
def firstFail (f : World) : List Nat → World
  | [] => fun _ => false
  | i :: tail => if f i then fun j => decide (j = i) else firstFail f tail

theorem subset_failure (f : World) (order : List Nat) (i : Nat)
    (h : firstFail f order i = true) : f i = true := by
  induction order with
  | nil => simp [firstFail] at h
  | cons j rest ih =>
    by_cases hj : f j = true
    · simp [firstFail, hj] at h
      exact h.symm ▸ hj
    · exact ih (by simpa [firstFail, hj] using h)

theorem unique_failure (f : World) (order : List Nat) (i j : Nat)
    (hi : firstFail f order i = true) (hj : firstFail f order j = true) : i = j := by
  induction order with
  | nil => simp [firstFail] at hi
  | cons k rest ih =>
    by_cases hk : f k = true
    · simp [firstFail, hk] at hi hj
      exact hi.trans hj.symm
    · exact ih (by simpa [firstFail, hk] using hi) (by simpa [firstFail, hk] using hj)

/-- Every prefix sees exactly the same pass/fail event in both laws. -/
theorem prefix_hit (f : World) (pre rest : List Nat) :
    pre.any (firstFail f (pre ++ rest)) = pre.any f := by
  induction pre with
  | nil => rfl
  | cons i xs ih =>
    have hi := subset_failure f (xs ++ rest) i
    cases e : f i with
    | true => simp [firstFail, e]
    | false =>
      have z : firstFail f (xs ++ rest) i = false := by grind
      simp [firstFail, e, z, ih]

structure Row where
  f : World
  mass : Rat
  nonneg : 0 ≤ mass

def move (order : List Nat) (r : Row) : Row :=
  ⟨firstFail r.f order, r.mass, r.nonneg⟩

def cover (s : List Nat) : List Row → Rat
  | [] => 0
  | r :: rs => (if s.any r.f then r.mass else 0) + cover s rs

theorem cover_prefix (rs : List Row) (pre rest : List Nat) :
    cover pre (rs.map (move (pre ++ rest))) = cover pre rs := by
  induction rs with
  | nil => rfl
  | cons r rs ih => simp only [List.map_cons, cover, move, prefix_hit, ih]

theorem cover_batch (rs : List Row) (order s : List Nat) :
    cover s (rs.map (move order)) ≤ cover s rs := by
  induction rs with
  | nil => exact Rat.le_refl
  | cons r rs ih =>
    have sub : s.any (firstFail r.f order) = true → s.any r.f = true := by
      simp only [List.any_eq_true]
      rintro ⟨i, hi, h⟩
      exact ⟨i, hi, subset_failure r.f order i h⟩
    have h := r.nonneg
    simp only [List.map_cons, cover, move]
    split <;> split <;> grind

end CGS

import Std

/-!
Finite check of the four-block star representation at weight 124
(Section 1.1, Lemma `lem:screen`).

Output coordinates are natural numbers `0, ..., 4r-1` split into four blocks
`[l*r, l*r + r)` for `l < 4`. The `l`-th term uses wires `AB` and `AC` of
dimension `r`: its map at `A` sends `e_i (x) e_j` to `e_{l*r+i}` if `i = j`
and to zero otherwise, while the maps at `B` and `C` send `e_i` to
`e_{l*r+i}`. Its coefficient at `(a,b,c)` is `term r l a b c`. The theorem
`total_eq` says that the sum of the four terms is exactly the diagonal tensor
on `{0, ..., 4r-1}`. `weight_value` and `weight_arith` record
`2 * 62 = 124` and `4 * 2^62 = 2^64`. No analytic input is used.
-/

namespace StarBlock

theorem sum_append (l r : List Nat) : (l ++ r).sum = l.sum + r.sum := by
  induction l with
  | nil => simp
  | cons x xs ih => simp [ih, Nat.add_assoc]

theorem sum_map_zero (l : List Nat) :
    (l.map (fun _ => (0:Nat))).sum = 0 := by
  induction l with
  | nil => simp
  | cons x xs ih => simp [ih]

theorem spike_ite (n a : Nat) :
    ((List.range n).map (fun i => if i = a then 1 else 0)).sum = if a < n then 1 else 0 := by
  induction n with
  | zero => simp
  | succ d ih =>
    rw [List.range_succ, List.map_append, sum_append, ih]
    by_cases hlt : a < d + 1
    · by_cases hd : a < d
      · have hne : d ≠ a := by omega
        simp [hlt, hd, hne]
      · have had : a = d := by omega
        subst had
        simp
    · have hnd : ¬ (a < d) := by omega
      have hne : d ≠ a := by omega
      simp [hlt, hnd, hne]


def term (r l a b c : Nat) : Nat :=
  ((List.range r).map (fun i =>
    ((List.range r).map (fun j =>
      (if i = j ∧ a = l*r + i ∧ b = l*r + i ∧ c = l*r + i then 1 else 0))).sum)).sum

theorem inner_eq (r l a b c i : Nat) (hi : i < r) :
    ((List.range r).map (fun j =>
      (if i = j ∧ a = l*r + i ∧ b = l*r + i ∧ c = l*r + i then 1 else 0))).sum
      = (if a = l*r + i ∧ b = l*r + i ∧ c = l*r + i then 1 else 0) := by
  by_cases h : a = l*r + i ∧ b = l*r + i ∧ c = l*r + i
  · have e : (fun j => (if i = j ∧ a = l*r + i ∧ b = l*r + i ∧ c = l*r + i then (1:Nat) else 0))
        = (fun j => if j = i then 1 else 0) := by
      funext j; simp [h, eq_comm]
    rw [e, spike_ite r i]
    simp [hi, h]
  · have e : (fun j => (if i = j ∧ a = l*r + i ∧ b = l*r + i ∧ c = l*r + i then (1:Nat) else 0))
        = (fun _ => 0) := by
      funext j; simp [h]
    rw [e, sum_map_zero]
    simp [h]

theorem term_eq (r l a b c : Nat) :
    term r l a b c =
      (if a = b ∧ b = c ∧ l*r ≤ a ∧ a < l*r + r then 1 else 0) := by
  unfold term
  have hstep : (List.range r).map (fun i =>
        ((List.range r).map (fun j =>
          (if i = j ∧ a = l*r + i ∧ b = l*r + i ∧ c = l*r + i then (1:Nat) else 0))).sum)
      = (List.range r).map (fun i =>
          (if a = b ∧ b = c ∧ a = l*r + i then (1:Nat) else 0)) := by
    apply List.map_congr_left
    intro i hi
    rw [inner_eq r l a b c i (List.mem_range.mp hi)]
    by_cases h1 : (a = l*r + i ∧ b = l*r + i ∧ c = l*r + i)
    · have h2 : a = b ∧ b = c ∧ a = l*r + i := by omega
      simp [h1, h2]
    · have h2 : ¬ (a = b ∧ b = c ∧ a = l*r + i) := by omega
      simp [h1, h2]
  rw [hstep]
  by_cases hP : a = b ∧ b = c
  · by_cases hlr : l*r ≤ a
    · have hred : ∀ i ∈ List.range r,
          (if a = b ∧ b = c ∧ a = l*r + i then (1:Nat) else 0)
            = (if i = a - l*r then 1 else 0) := by
        intro i hi
        have hir : i < r := List.mem_range.mp hi
        by_cases heq : a = l*r + i
        · have hi' : i = a - l*r := by omega
          rw [if_pos ⟨hP.1, hP.2, heq⟩, if_pos hi']
        · have hc : ¬ (a = b ∧ b = c ∧ a = l*r + i) := by omega
          have hi' : ¬ (i = a - l*r) := by omega
          rw [if_neg hc, if_neg hi']
      rw [List.map_congr_left hred, spike_ite r (a - l*r)]
      by_cases hlt : a - l*r < r
      · have hlt2 : a < l*r + r := by omega
        rw [if_pos hlt, if_pos ⟨hP.1, hP.2, hlr, hlt2⟩]
      · have hlt2 : ¬ (a < l*r + r) := by omega
        rw [if_neg hlt, if_neg (by omega)]
    · have hno : ¬ (a = b ∧ b = c ∧ l*r ≤ a ∧ a < l*r + r) := by omega
      have hz : ∀ i ∈ List.range r, (if a = b ∧ b = c ∧ a = l*r + i then (1:Nat) else 0) = 0 := by
        intro i hi
        have hir : i < r := List.mem_range.mp hi
        have h3 : ¬ (a = b ∧ b = c ∧ a = l*r + i) := by omega
        simp [h3]
      rw [List.map_congr_left hz, sum_map_zero]
      simp [hno]
  · have hz : ∀ i ∈ List.range r, (if a = b ∧ b = c ∧ a = l*r + i then (1:Nat) else 0) = 0 := by
      intro i _
      have hnc : ¬ (a = b ∧ b = c ∧ a = l*r + i) := fun h => hP ⟨h.1, h.2.1⟩
      simp [hnc]
    rw [List.map_congr_left hz, sum_map_zero]
    have hno : ¬ (a = b ∧ b = c ∧ l*r ≤ a ∧ a < l*r + r) := by omega
    simp [hno]

def total (r a b c : Nat) : Nat :=
  ((List.range 4).map (fun l => term r l a b c)).sum

theorem total_eq (r a b c : Nat) (hr : 0 < r) :
    total r a b c = (if a = b ∧ b = c ∧ a < 4*r then 1 else 0) := by
  unfold total
  have hmap : ∀ l ∈ List.range 4,
      term r l a b c = (if a = b ∧ b = c ∧ l*r ≤ a ∧ a < l*r + r then 1 else 0) := by
    intro l _; exact term_eq r l a b c
  rw [List.map_congr_left hmap]
  by_cases hP : a = b ∧ b = c
  · by_cases ha : a < 4*r
    · have hs : r * (a / r) + a % r = a := Nat.div_add_mod a r
      have hs' : (a / r) * r + a % r = a := by rw [Nat.mul_comm]; exact hs
      have hm : a % r < r := Nat.mod_lt a hr
      have hq : a / r < 4 := (Nat.div_lt_iff_lt_mul hr).mpr (by omega)
      have hcond : ∀ l ∈ List.range 4,
          (if a = b ∧ b = c ∧ l*r ≤ a ∧ a < l*r + r then (1:Nat) else 0)
            = (if l = a / r then 1 else 0) := by
        intro l hl4
        have hl4' : l < 4 := List.mem_range.mp hl4
        by_cases h : l = a / r
        · subst h
          have hc : (a / r)*r ≤ a ∧ a < (a / r)*r + r := by omega
          rw [if_pos ⟨hP.1, hP.2, hc.1, hc.2⟩, if_pos rfl]
        · have hc : ¬ (a = b ∧ b = c ∧ l*r ≤ a ∧ a < l*r + r) := by
            intro hcon
            have h1 : l ≤ a / r := (Nat.le_div_iff_mul_le hr).mpr (by omega)
            have hlt : a < (l + 1) * r := by
              rw [Nat.add_mul, Nat.one_mul]; omega
            have h2 : a / r < l + 1 := (Nat.div_lt_iff_lt_mul hr).mpr hlt
            omega
          rw [if_neg hc, if_neg h]
      rw [List.map_congr_left hcond, spike_ite 4 (a / r)]
      rw [if_pos hq, if_pos ⟨hP.1, hP.2, ha⟩]
    · have hz : ∀ l ∈ List.range 4,
          (if a = b ∧ b = c ∧ l*r ≤ a ∧ a < l*r + r then (1:Nat) else 0) = 0 := by
        intro l hl4
        have hl4' : l < 4 := List.mem_range.mp hl4
        have hnc : ¬ (a = b ∧ b = c ∧ l*r ≤ a ∧ a < l*r + r) := by
          intro hcon
          have h1 : l + 1 ≤ 4 := by omega
          have h2 : (l + 1) * r ≤ 4 * r := Nat.mul_le_mul_right r h1
          have h3 : (l + 1) * r = l * r + r := by rw [Nat.add_mul, Nat.one_mul]
          omega
        rw [if_neg hnc]
      rw [List.map_congr_left hz, sum_map_zero]
      rw [if_neg (fun h => ha h.2.2)]
  · have hz : ∀ l ∈ List.range 4,
        (if a = b ∧ b = c ∧ l*r ≤ a ∧ a < l*r + r then (1:Nat) else 0) = 0 := by
      intro l _
      have hnc : ¬ (a = b ∧ b = c ∧ l*r ≤ a ∧ a < l*r + r) := fun h => hP ⟨h.1, h.2.1⟩
      rw [if_neg hnc]
    rw [List.map_congr_left hz, sum_map_zero]
    rw [if_neg (fun h => hP ⟨h.1, h.2.1⟩)]

theorem weight_value : 2 * 62 = (124 : Nat) := by decide

theorem weight_arith : 4 * 2^62 = (2 : Nat)^64 := by decide

end StarBlock

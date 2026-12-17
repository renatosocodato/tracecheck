import Std
/- Exact integer algebra for the rate bound. Scale rational amplitude distances and
   rate times time by a common denominator. The analytic passage from a continuous
   path to these distance budgets is in Residence.md. -/
namespace TraceCheck

def clip (w x : Int) := max 0 (min w x)
def dist (w x : Int) := max 0 (-x) + max 0 (x - w)
def lower (t w a b : Int) := min t (min (a+b) (2*w-a-b))
def upper (t dx dy : Int) := max 0 (t-dx-dy)

theorem projection (w x y : Int) (hw : 0 ≤ w) :
    0 ≤ clip w x ∧ clip w x ≤ w ∧
    0 ≤ dist w x ∧ dist w x = max (x-clip w x) (clip w x-x) ∧
    (clip w x - clip w y) ≤ max (x-y) (y-x) := by
  unfold clip dist
  omega

theorem monotone_travel (w x y : Int) (hw : 0 ≤ w) (hxy : x ≤ y)
    (touchLeft : x ≤ w) (touchRight : 0 ≤ y) :
    dist w x + (clip w y - clip w x) + dist w y = y-x := by
  unfold clip dist
  omega

-- For observations on the same exterior side the full projection route
-- need not fit. If its budget does not fit, U is zero.
theorem feasible_inside (w x y t : Int) (hw : 0 ≤ w)
    (hxy : x-y ≤ t) (hyx : y-x ≤ t) (budget : dist w x + dist w y ≤ t) :
    max (clip w x - clip w y) (clip w y - clip w x) ≤ t - dist w x - dist w y := by
  unfold dist at budget
  unfold clip dist
  omega

theorem bounds_of_budgets (t w a b dx dy r : Int)
    (t0 : 0 ≤ t) (a0 : 0 ≤ a) (aw : a ≤ w) (b0 : 0 ≤ b) (bw : b ≤ w)
    (dx0 : 0 ≤ dx) (dy0 : 0 ≤ dy)
    (inside : r = t ∨ a+b ≤ r ∨ 2*w-a-b ≤ r)
    (outside : r = 0 ∨ dx + dy ≤ t-r) :
    0 ≤ lower t w a b ∧ lower t w a b ≤ r ∧ r ≤ upper t dx dy ∧ upper t dx dy ≤ t := by
  unfold lower upper
  omega

theorem outside_endpoint (w a b : Int) (a0 : 0 ≤ a) (aw : a ≤ w)
    (b0 : 0 ≤ b) (bw : b ≤ w) (edge : a = 0 ∨ a = w ∨ b = 0 ∨ b = w) :
    min (a+b) (2*w-a-b) = max (a-b) (b-a) := by
  omega

theorem combine (l₁ r₁ u₁ l₂ r₂ u₂ : Int)
    (a : l₁ ≤ r₁ ∧ r₁ ≤ u₁) (b : l₂ ≤ r₂ ∧ r₂ ≤ u₂) :
    l₁ + l₂ ≤ r₁ + r₂ ∧ r₁ + r₂ ≤ u₁ + u₂ := by
  omega

-- Discrete identity between two competing duration conventions.
def hold (steps : List (Nat × Bool × Bool)) : Nat :=
  match steps with
  | [] => 0
  | (dt, x, _) :: rest => (if x then dt else 0) + hold rest
def span (steps : List (Nat × Bool × Bool)) : Nat :=
  match steps with
  | [] => 0
  | (dt, x, y) :: rest => (if x && y then dt else 0) + span rest
def exits (steps : List (Nat × Bool × Bool)) : Nat :=
  match steps with
  | [] => 0
  | (dt, x, y) :: rest => (if x && !y then dt else 0) + exits rest

theorem hold_span_exit (steps : List (Nat × Bool × Bool)) :
    hold steps = span steps + exits steps := by
  induction steps with
  | nil => rfl
  | cons step rest ih =>
    rcases step with ⟨dt,x,y⟩
    cases x <;> cases y <;> simp only [hold,span,exits,Bool.and,Bool.not] <;> simp <;> omega
end TraceCheck

# What can the samples alone establish?

**Observation.** The teaching trace from TraceCheck has 19 seconds of observed time. Last-value hold gives 6 seconds, within-run span gives 2 and linear interpolation gives 4.5. None of those operations directly observes the signal between samples.

**Question.** Suppose observations are exact. Can we bound total residence without picking a single interpolation? Assume a continuous scalar signal, a closed band [l,h], arbitrary motion outside the band and a declared finite Lipschitz constant V in amplitude units per unit time. There is no acceleration or global amplitude constraint here. Durations refer to time measure, so contacts at isolated instants contribute zero. A plateau on a boundary counts.

## Sharp bounds on one sampling gap

For gap length T and endpoint values x,y, feasibility requires |y−x| ≤ VT. A straight segment proves sufficiency. For V=0 all samples must be equal, so residence is either the whole recording or zero. For positive V let a,b be x,y clipped to [l,h]. Then

```text
L = min(T, (a−l + b−l)/V, (h−a + h−b)/V)
U = max(0, T − (|x−a| + |y−b|)/V).
```

**Why the upper bound holds.** For any path touching the band, the disjoint intervals before first contact and after last contact require at least |x−a|/V and |y−b|/V outside. A path missing the band has zero residence. If U is positive, travel to a at maximum speed, move within the band from a to b over the available time, then leave at maximum speed. When the interval between x and y intersects the band, feasibility follows from |x−a| + |a−b| + |b−y| = |x−y|. If both observations are strictly on the same exterior side, a=b and the remaining time can be spent on that boundary. If U is zero, the straight segment has zero residence.

**Why the lower bound holds.** If the path stays inside, its residence is T. If it visits the open half-line below l, the clipped path must travel from a to l and from l to b. Its total variation is at least (a−l)+(b−l). Clipping is 1-Lipschitz. The clipped path is absolutely continuous, has derivative bounded by V almost everywhere and is locally constant outside the band. Its variation therefore cannot exceed V times residence. The same argument applies above h. Visits on both sides satisfy both inequalities.

**Attainment.** If either endpoint is strictly outside, traverse directly at maximum speed and spend spare time at an outside endpoint. The in-band distance is |a−b| and equals the smaller of the two boundary costs in distance units. If both endpoints lie inside and L=T, stay inside. Otherwise approach the cheaper common boundary at maximum speed, spend the spare time on an outward and return excursion, and proceed to y at maximum speed. There is no minimum excursion amplitude. This construction also covers l=h.

**Whole trace.** Gaps concatenate at the measured samples. The triangle inequality preserves the global speed bound across knots. The sums of lower and upper durations are attained by the two returned paths. The implementation independently integrates both witnesses, checks every observed knot and checks every slope. These endpoints are sharp under the stated assumptions. They are not confidence limits. If additional amplitude bounds, smoothness, noise or uncertain observation times matter, this construction needs revision.

**What could discriminate the alternatives?** A separate high-rate recording can measure missed visits. A rate derived from the largest observed secant is only a necessary minimum. It cannot certify a physical maximum. The application treats the supplied speed as a scenario and never estimates the true speed cap from the same data. The separate amplitude error envelope pertains to a chosen discrete convention and is never silently combined with this exact-observation calculation.


## Formal scope

[Residence.lean](Residence.lean) checks the finite arithmetic for rational data after clearing denominators and shifting the band to [0,w]. In those statements t is speed times elapsed time and r is speed times residence, both scaled to integer distance units. The final theorem proves the hold versus span identity by induction over an arbitrary list of integer gaps. The variation argument for continuous paths above is a mathematical proof in prose. Lean checks the inequalities conditional on the distance budgets. It does not formalize measure theory, certify a sensor, or prove that the Python and JavaScript implementations are equivalent.

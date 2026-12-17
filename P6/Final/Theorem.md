# A finite number of point samples cannot guarantee resolution

A continuous scalar signal has exact observations and a fixed finite Lipschitz bound V. The quantity is time in a **closed** band. Assume unrestricted excursions outside, no acceleration bound and no minimum excursion size. For V = 0 the duration is already known.

Consider one intersample interval of length T with values x and y. Project them to P and Q in the band. Write d = |x−P| + |y−Q|. Choose a band edge e minimizing m = |P−e| + |Q−e|. By the sharp bounds proved in the [original derivation](../Lab/math/Residence.md), a positive width requires VT > d+m, in which case the minimum is m/V and the maximum is T−d/V.

Travel from x to e and then e to y at speed V. Total travel distance is d+m by projection. Spend the slack T−(d+m)/V at e between the two legs. The boundary dwell counts and hence this path attains the maximum. Answer every new point query using that path. After any finite number of queries partition the dwell at the observed times **and both ends**. On each positive subinterval replace the plateau by an outward triangle at speed V returning exactly to e. All answers are unchanged. Only the two travel legs contribute positive in-band time, giving the minimum. Zero-width gaps need no changes.

Concatenate across gaps. This gives the same transcript even when the next observation is selected adaptively. Thus the original width is attainable after sampling and no guaranteed reduction is possible. The result concerns worst-case ambiguity under these exact assumptions. It does not exclude useful individual observations. A bound on acceleration, excluded boundary dwelling, or a time-integrating sensor would be a different problem. This is a derivation for this application, not a claim of priority.

For planning, the app additionally reports the average reduction under an explicitly hypothetical uniform distribution over feasible amplitudes at each proposed time. It integrates the piecewise affine conditional width exactly. These separate one-step marginals need not arise from one physical process. Their ranking is scenario-dependent. The minimax result remains visible.

## Changing the measurement

Consider an ideal time-integrating sensor reporting the total in-band duration of a gap, with additive error in [−ε, ε]. For an identified interval [l,u], a reading r leaves [l,u] ∩ [r−ε,r+ε]. Its greatest possible width is min(u−l,2ε). The midpoint reading attains it because every intermediate duration can be constructed. This treats the error bound as the full admissible set.

With exact shared endpoints and no derivative matching, gaps can vary independently. Total uncertainty width adds. With equal cost, one reading at most per gap and a budget of K, sort positive gains max(0,u−l−2ε) and take at most K. Exchanging a lower gain for a higher one cannot decrease the total. Ties use chronological order. This conditional calculation requires a sensor measuring the duration itself. It is not a guarantee about any available instrument.

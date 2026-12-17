# A reproducible review in under two minutes

1. Open TraceCheck-Lab.html locally. The first claim is 6,000 ms on a trace measured in seconds. Confirm a six-second hold, two-second observed span and 4.5-second linear result. Read the corresponding intervals.
2. Select **Shift band +50**. Every duration must remain fixed. In the first P6 experiment a blind reviewer sometimes moved its proposed time interval by 50 instead. Restore the original and choose a different rule to see the verdict change.
3. Replace the instruction with “Use linear interpolation between measurements” or “Interpole os valores ao longo de uma reta”. Inspect the small classifier's suggestion and word deletion effects. The suggestion never changes a verdict unless accepted. Manually choose the intended rule if the model misses it.
4. Open **Bounds** and use the minimum feasible rate. Both witnesses meet all seven measurements. The extreme durations are 3 and 16 seconds under that scenario. Double the rate. The feasible range widens because more paths can now connect the samples.
5. On **Verify**, select sequence_00_track_2102. Its final reading is the only one in the band. Switch between discrete and linear time. The unit is a frame index.
6. In **AI benchmark**, inspect disagreements across rotations and the transfer risk of auto-routing. This tab displays recorded inference. It does not send questions anywhere.
7. For a new trace use **Edit data or import CSV** and a file with just time,signal columns. Set the time units, band, tolerance and method. Save input JSON and use the Python verifier to issue and replay a certificate.

## Failure modes to show

A numerical verdict can be wrong because the selected convention is wrong. The free-text instruction is advisory. A user-specified method takes precedence. The precise fractional values in the export control equality. Plot positions and abbreviated labels are approximate. Sampling cannot identify the missing path by itself. A SHA-256 digest can detect changes on replay, but it does not authenticate the reviewer or timestamp.

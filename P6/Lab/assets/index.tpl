<!DOCTYPE html>
<html lang="en"><head>
<meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; img-src data:; connect-src 'none'; object-src 'none'; base-uri 'none'; form-action 'none'">
<title>TraceCheck Lab • Renato Socodato</title>
<style>
:root{--ink:#172e37;--green:#00695c;--light:#eff4f1;--warm:#a64621;--grey:#53666c;--line:#d6e0de;--mono:ui-monospace,SFMono-Regular,Consolas,monospace}
*{box-sizing:border-box}body{margin:0;background:#f3f5f2;color:var(--ink);font:16px/1.5 -apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif}main,.shell{max-width:1340px;margin:auto;padding:0 4vw}header{background:#102e36;color:white}header .shell,.row,.pair,nav{display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap}
header .shell{min-height:75px}header b{font-size:21px;letter-spacing:-.7px}header svg{vertical-align:middle;width:45px;margin-right:10px}header small{color:#8edbc3}small,.tag{font:600 11px/1.4 var(--mono);letter-spacing:1.2px;text-transform:uppercase;color:var(--green)}nav{justify-content:flex-start;border-bottom:1px solid #becbc7;padding:15px 0 0;margin-bottom:26px;gap:20px}
button,input,textarea,select{font:inherit;color:inherit;border:1px solid #afbfbc;border-radius:7px;background:white;padding:9px 10px;max-width:100%;min-width:0}input,textarea,select{width:100%;display:block;margin-top:5px;font-size:15px}textarea{resize:vertical;line-height:1.45}button{cursor:pointer;font-weight:600;font-size:14px}button:hover{background:#e5efeb}button:disabled{opacity:.55;cursor:default}button.active,.primary{background:var(--green);color:white;border-color:var(--green)}button.primary:hover{background:#08524b}button:focus-visible,input:focus-visible,select:focus-visible,textarea:focus-visible{outline:3px solid #21857e;outline-offset:3px}
nav button{background:transparent;border:0;border-bottom:3px solid transparent;border-radius:0;padding:10px 0;font-size:15px}
nav button[aria-pressed=true]{color:var(--green);border-color:var(--green)}
h1,h2,h3,p{margin:0}h1{font-size:clamp(28px,3vw,44px);line-height:1.12;letter-spacing:-1.6px;font-weight:640;margin:6px 0 10px}h2{font-size:22px;letter-spacing:-.6px;line-height:1.3;margin:4px 0 10px}h3{font-size:16px}p+p{margin-top:10px}.muted,.note,footer{font-size:14px;color:var(--grey)}.note{line-height:1.55}.hero{max-width:850px;margin-bottom:23px}.hero p{color:var(--grey);max-width:760px}
.grid{display:grid;grid-template-columns:minmax(295px,32%) minmax(0,1fr);gap:20px;align-items:start}.block{padding:22px;background:white;border:1px solid var(--line);border-radius:14px;margin-bottom:18px;min-width:0}.grid>div{min-width:0}label{display:block;color:#334d54;font-size:13px;font-weight:600}label input,label select,label textarea{color:var(--ink);font-weight:400}.pair{flex-wrap:nowrap;align-items:start}.pair>*{flex:1;min-width:0}label+label,.stack>*+*,.block>.stack,details{margin-top:14px}.pair>label{margin-top:0}.stack{min-width:0}.stack .pair+.pair{margin-top:10px}summary{cursor:pointer;font-weight:600;color:#1b524e;font-size:14px}summary+*{margin-top:12px}.small{font-size:12px;font-family:var(--mono)}
#series{font-family:var(--mono);font-size:13px}#status{border-radius:10px;background:#e2f0eb;color:#174d46;padding:16px 18px;font-size:15px;margin-top:12px}#status strong{display:block;font-size:20px;letter-spacing:-.35px;margin-bottom:4px}#status[data-kind=contradicted],.warning{background:#fff1e8;color:#8b3819}#status[data-kind=clarify],#status[data-kind=unresolved],#status[data-kind=outside_scope]{background:#f4efe3;color:#714c14}.warning{padding:14px;border-radius:8px;margin:12px 0}#plot svg,#pathPlot svg{width:100%;display:block}.chart{overflow-x:auto;margin:8px 0}.chart svg{min-width:460px}#methodCards{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:10px;margin:12px 0 18px}.method{background:#f6f8f6;padding:14px;text-align:left;border:1px solid #dfe7e4;font-weight:500;overflow-wrap:anywhere}.method b,.stat b{display:block;font-size:25px;line-height:1.3;letter-spacing:-.6px;margin:4px 0;font-variant-numeric:tabular-nums}.method[aria-pressed=true]{background:#e8f4ef;border:2px solid #007466;padding:13px}.method span{display:block;font-size:13px}.method .desc{font-size:12px;margin:6px 0;color:var(--grey)}.tag{display:inline-block;background:#ebf4ef;padding:5px 8px;border-radius:5px}.bad{color:var(--warm)}.good{color:var(--green)}.scroll{overflow:auto}table{border-collapse:collapse;font-variant-numeric:tabular-nums;width:100%;font-size:14px}th,td{text-align:left;padding:10px 12px 10px 0;border-bottom:1px solid var(--line);vertical-align:top}th{font-size:12px;color:#496168}td:first-child{font-weight:600}td{overflow-wrap:anywhere}
pre{padding:14px;max-height:300px;overflow:auto;background:#102e36;color:#d9ece7;border-radius:8px;font-size:12px}
#suggestion,.soft{border-radius:10px;padding:14px;background:#f1f5f3;font-size:14px}.bar{height:9px;background:#d7e1df;border-radius:3px;overflow:hidden}.bar span{display:block;height:100%;background:#167567}.meter{display:grid;grid-template-columns:1fr 1.1fr 46px;align-items:center;gap:8px;font-size:13px;margin:7px 0}
a{color:var(--green)}footer{margin:12px 0 28px;border-top:1px solid var(--line);padding-top:16px}.actions{display:flex;flex-wrap:wrap;gap:8px;align-items:center}.stats{display:grid;grid-template-columns:repeat(3,1fr);gap:12px;margin:14px 0}.stat{padding:12px;background:var(--light);border-radius:8px;min-width:0;overflow-wrap:anywhere}.stat b{font-size:22px}.stat span{font-size:13px;color:var(--grey)}.twocol{display:grid;grid-template-columns:1fr 1fr;gap:18px}.twocol>div{min-width:0}.example{font:22px/1.4 Georgia,serif;margin:16px 0;padding-left:14px;border-left:3px solid var(--green)}
@media(max-width:940px){.grid,.twocol{grid-template-columns:1fr}.grid{gap:0}.twocol{gap:0}.block{padding:17px}.grid>aside{display:contents}.grid>aside .block:first-child{order:0}.grid>aside .block:last-child{order:2}.grid>div{order:1}header .shell{padding-top:12px;padding-bottom:12px}header small{font-size:10px}nav{gap:14px;margin-bottom:18px}nav button{font-size:14px}.method b,.stat b{font-size:20px}}
@media(max-width:560px){.block{padding:14px}main{padding:0 3vw}.stats{grid-template-columns:1fr}.stat b{display:inline;margin-right:12px}.method,.method[aria-pressed=true]{padding:9px 6px;font-size:12px}.method b{font-size:17px}.method .desc{display:none}.method span{font-size:11px}#methodCards{gap:5px}.chart svg{min-width:410px}header small{font-size:9px;letter-spacing:.5px}nav{gap:11px}nav button{font-size:13px}}
[hidden]{display:none!important}
.intent{display:grid;grid-template-columns:1.2fr 1fr;gap:22px;align-items:start;padding:15px 20px}.intent details{margin-top:0}.intent label{margin-top:3px}.intent .row{margin-top:8px}.intent #suggestion{padding:9px 14px}.hero{margin-bottom:16px}nav{margin-bottom:18px}#explain{max-width:380px}.intent textarea{font-size:15px} @media(max-width:780px){.intent{grid-template-columns:1fr;gap:10px}}@media(max-width:940px){.grid>aside>.block:first-child{order:0}}
 #walk{padding:clamp(16px,3vw,34px);border:1px solid #c6d9d4;background:white;border-radius:16px;width:min(760px,94vw);max-height:92vh;color:var(--ink)}#walk::backdrop{background:#09282fd4}#walkTitle{font-size:clamp(24px,3vw,32px);line-height:1.13;letter-spacing:-.8px;margin:18px 0 12px}#walkBody .example{font-size:19px}#walkBody svg{max-height:290px}#walkBody b{color:#00695c}
</style></head>
<body>
<header><div class="shell"><b><svg viewBox="0 0 44 24" aria-hidden="true"><rect y="6" width="44" height="12" rx="2" fill="#32645e"/><path d="M1 22L10 9L18 15L25 2L34 16L43 8" stroke="#a2efce" stroke-width="2.3" fill="none"/></svg>TraceCheck Lab</b><small>Renato Socodato &nbsp; / &nbsp; Scientific AI Engineering</small></div></header>
<main><nav aria-label="Workspace"><button data-page="measure" aria-pressed="true">01 &nbsp; Verify</button><button data-page="motion" aria-pressed="false">02 &nbsp; Bounds</button><button data-page="models" aria-pressed="false">03 &nbsp; AI benchmark</button><button data-page="about" aria-pressed="false">04 &nbsp; Methods</button><button id="tour" style="margin-left:auto;color:#00695c">Quick tour ↗</button></nav>
<dialog id="walk" aria-labelledby="walkTitle"><div class="row"><small id="walkLabel"></small><button id="endTour" aria-label="Close tour">Close</button></div><h2 id="walkTitle"></h2><div id="walkBody"></div><div class="row" style="margin-top:20px"><button id="backTour">← Back</button><button class="primary" id="nextTour">Next →</button></div></dialog>
<noscript>Enable JavaScript for the offline calculator.</noscript>
<section id="measure">
<div class="hero"><small>One signal · Three interpretations</small><h1>How long was the signal in range?</h1><p>Enter a claim, inspect the intervals and decide what counts as time inside the band. Everything runs in this browser.</p></div>
<div class="intent block"><div><small>Live AI · offline classifier</small><label>Measurement instruction in English or Portuguese<textarea id="instruction" rows="2" maxlength="800"></textarea></label></div>
<div><div id="suggestion"></div><div class="row"><button id="accept">Use suggestion</button><details><summary>Why this suggestion?</summary><div id="explain"></div></details></div></div></div>
<div class="grid"><aside>
<div class="block"><div class="row"><small>Inputs</small><button id="reset">Reset</button></div>
<div class="stack">
<label>Example<select id="dataset"></select></label>
<p class="note" id="source"></p>
<details id="edit"><summary>Edit data or import CSV</summary>
<label>Time, signal · one pair per line<textarea id="series" rows="7" spellcheck="false"></textarea></label>
<label>Local two-column CSV<input type="file" id="csv" accept=".csv,.txt"></label><p class="note">Optional header <code>time,signal</code>. Use a decimal point. No other columns.</p></details>
<div class="pair"><label>Lower limit<input id="lo"></label><label>Upper limit<input id="hi"></label></div>
<div class="pair"><label>Time axis<select id="axis"></select></label><label>Claim unit<select id="unit"></select></label></div>
<div class="pair"><label>Claimed duration<input id="claim"></label><label>± Tolerance<input id="tolerance"></label></div>
<label>Convention to verify<select id="method"></select></label>
<details><summary>Measurement uncertainty</summary>
<label>Absolute error per amplitude<input id="err"></label><p class="note">A uniform bound on each sample error. Timestamps are treated as exact. The shaded band uses the original limits.</p></details>
<div class="actions"><button id="verify" class="primary">Check claim</button><button id="translate">Shift band +50</button></div>
<p class="note">The shift moves both the signal and limits. It should leave all three durations unchanged.</p>
</div></div>
</aside>
<div><div class="block">
<div class="row"><small>Verdict and evidence</small><span class="tag">Offline · exact fractions</span></div>
<div id="errors" class="warning" role="alert" hidden></div>
<div id="valid">
<div id="status" aria-live="polite"></div>
<div id="plot" class="chart"></div>
<p id="plotNote" class="note"></p>
<div id="methodCards"></div>
<p id="contrast" class="soft"></p>
<details open><summary>Inspect the counted intervals</summary><div class="scroll"><table><thead><tr><th>Rule</th><th>Start → end</th><th>Total</th><th>With error</th></tr></thead><tbody id="evidence"></tbody></table></div></details>
<details><summary>Export and reproduce</summary>
<div class="actions"><button id="exportCase">Save input JSON</button><button id="exportProof">Save result JSON</button></div><p class="note">The input file works directly with <code>tracecheck verify</code>. The CLI adds a second integrator and an integrity digest.</p><pre id="report"></pre></details>
</div></div>
<div class="block"><small>Beyond a chosen interpolation</small><h2>What could have happened between measurements?</h2><p class="note">Explore two continuous paths that fit the same observations under a rate bound you choose.</p><br><button data-goto="motion">View physical bounds →</button></div>
</div></div></section>
<section id="motion" hidden><div class="hero"><small>Continuous paths · exact samples</small><h1>One record, two extreme trajectories</h1><p>Specify the largest allowed change in amplitude per unit of time. The two paths attain the shortest and longest possible time inside the band.</p></div>
<div class="grid"><div><div class="block"><small>Scenario</small><h2 id="rateLabel">Rate limit</h2><div class="stack">
<p class="note" id="speedMin"></p>
<label>Maximum absolute rate<input id="rate" value="2"></label>
<div class="actions"><button id="minRate">Minimum</button><button id="doubleRate">2 × minimum</button><button id="fourRate">4 × minimum</button></div>
<button id="updateSpeed" class="primary">Construct paths</button>
<p class="note">The minimum comes from the steepest measured segment. It is a lower bound on the required rate limit. Set a physical maximum independently.</p>
<button data-goto="measure">← Change the measurements</button>
</div></div></div>
<div><div class="block"><div id="speedError" class="warning" role="alert" hidden></div><div id="speedValid"><small>Feasible duration</small><div class="stats" id="speedStats"></div>
<div class="chart" id="pathPlot"></div><p class="note">Both paths touch every observed point. The slope of every segment and the integral of each path are checked before display. Contacts at an isolated instant contribute zero.</p>
<details><summary>Show exact witness coordinates</summary><pre id="knots"></pre></details></div></div>
<div class="block"><h2>Reading the bounds</h2><p>Each path must spend time travelling from an outside sample to the band. That limits the longest possible stay. To shorten a stay, a path can leave through the nearer edge and come back before the next observation.</p><p class="note">The construction assumes an unrestricted scalar amplitude outside the band, exact observations and a continuous signal with a finite speed limit. These limits are conditional on that assumption. They do not measure statistical uncertainty.</p></div>
</div></div></section>
<section id="models" hidden><div class="hero"><small>Recorded local inference · English & Portuguese</small><h1>Does order change the answer?</h1><p>Read the same instruction five times with the answer choices rotated. Check whether a model keeps choosing the same rule.</p></div><div id="bench"></div></section>
<section id="about" hidden><div class="hero"><small>Method notes & provenance</small><h1>What the evidence can establish</h1></div>
<div class="twocol"><div class="block"><h2>Time inside a closed band</h2><p><b>Hold.</b> At the start of each gap, carry the current sample to the next observation. An in-band start earns the full gap.</p><p><b>Observed span.</b> Credit each gap with two in-band endpoints. A lone hit earns zero. The difference from hold is the sum of exit gaps.</p><p><b>Linear.</b> Clip straight segments to the closed band. A segment can enter and leave the band without either endpoint inside.</p><p>No method credits time beyond the last timestamp. Repeating an amplitude at the boundary throughout a gap counts the entire gap.</p></div>
<div class="block"><h2>What counts as support?</h2><p>Exact rational arithmetic compares the duration with a symmetric tolerance in the claim unit. The display rounds long numbers. Export retains fractions.</p><p>With a declared amplitude error the calculator shrinks and expands the band. This gives conservative duration limits. Support requires the entire envelope to lie inside the claim tolerance. A disjoint envelope contradicts the claim. Any other overlap remains unresolved.</p><p>Frame indices cannot be converted to seconds without a recording rate. Changing a unit label reinterprets the numbers in that field.</p></div>
<div class="block"><h2>Local language models</h2><p>The portable classifier uses words, word pairs and short character sequences. It fits 80 bilingual examples from eight synthetic families by regularized least squares. Its score gap is not a probability.</p><p>The benchmark replays Qwen2.5 Instruct GGUF models at 0.5B and 7B. Each sees only a measurement instruction. Five scores per reading are normalized over the five available letters. Both models belong to the same family.</p><p>Only the selected convention authorizes a calculation. The calculator does not reconcile contradictions between a free-text note and a manually selected rule.</p></div>
<div class="block"><h2>Public examples</h2><p>Seiffarth, Blöbaum, Löffler, Scherr, Grünberger, Scharr, Mikut & Nöh’s data are credited in the package attribution file.</p>
<p>Source <a href="https://doi.org/10.5281/zenodo.7260137" target="_blank" rel="noreferrer">Tracking one-in-a-million, Zenodo 7260137</a>, CC BY 4.0, via the RhoDyn v0.1.0 mean-intensity subset. Selected frames are 20 indices apart. Twenty tracks have at least two observations. Four singleton tracks remain in the supplied table.</p><p>The band [13, 14.5] is an example setting. The intensity feature is not a molecular activity measure. The duration claims are constructed for teaching.</p></div></div>
</section>
<footer class="row"><strong>Renato Socodato · TraceCheck Lab</strong><span>Scientific AI Engineering &nbsp; / &nbsp; Biophysical Computation &nbsp; / &nbsp; Mathematical Modeling</span></footer>
</main><script>
const DATA=__PAYLOAD__;
__MATH__
__APP__
__BENCH__
</script></body></html>

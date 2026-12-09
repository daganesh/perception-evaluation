#!/usr/bin/env python3
"""Builds the static HTML overview into docs/site/.

    python docs/site/build.py

Standard library only. Numbers are copied by hand from the reports under docs/;
the reports stay the source of truth and every page links to its own.
"""
import base64
import html
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = "https://github.com/daganesh/perception-evaluation/blob/main/"
STATE = "8 December 2026"

VERDICTS = {
    "default": "On by default",
    "mode": "Available: --rt",
    "optin": "Opt-in flag",
    "baseline": "Baseline",
    "ceiling": "Oracle (upper bound)",
    "diagnostic": "Diagnostic",
    "rejected": "Rejected",
    "inconclusive": "Inconclusive",
    "not-adopted": "Not adopted",
    "planned": "Not built",
    "tool": "Tool",
}


def table(head, rows):
    out = ["<div class='scroll'><table><thead><tr>"]
    out += [f"<th>{h}</th>" for h in head]
    out.append("</tr></thead><tbody>")
    for r in rows:
        out.append("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>")
    out.append("</tbody></table></div>")
    return "".join(out)


def ul(items):
    return "<ul>" + "".join(f"<li>{i}</li>" for i in items) + "</ul>"


def chip(v):
    return f"<span class='chip {v}'>{VERDICTS[v]}</span>"


def src(pairs):
    return ul(f"<a href='{REPO}{p}'><code>{html.escape(p)}</code></a> &mdash; {t}" for p, t in pairs)


def img(name, caption, up=None):
    """Embeds the image so that every page is one self-contained file."""
    f = HERE.parent / "evidence" / "images" / name
    mime = "image/jpeg" if name.endswith(".jpg") else "image/png"
    data = base64.b64encode(f.read_bytes()).decode()
    return (f"<figure><img src='data:{mime};base64,{data}' alt='{html.escape(caption)}' loading='lazy'>"
            f"<figcaption>{caption}</figcaption></figure>")


def bars(title, rows, unit="", ref=None, note=""):
    """Horizontal bar chart, one series, in HTML so text keeps its size on a phone.
    rows: (label, value, value text). ref: (value, label)."""
    top = max([v for _, v, _ in rows] + ([ref[0]] if ref else []))
    refx = f"{100 * ref[0] / top:.1f}%" if ref else None
    s = [f"<figure class='viz' role='img' aria-label='{html.escape(html.unescape(title))}'>"
         f"<figcaption class='viz-title'>{title}</figcaption><div class='bars'>"]
    for label, v, text in rows:
        mark = f"<i class='ref' style='left:{refx}'></i>" if ref else ""
        s.append(f"<div class='brow' title='{html.escape(html.unescape(label + ': ' + text))}'>"
                 f"<span class='lab'>{label}</span>"
                 f"<span class='track'><i class='bar' style='width:{100 * v / top:.1f}%'></i>{mark}</span>"
                 f"<span class='val'>{text}</span></div>")
    if ref:
        s.append(f"<div class='brow reflab'><span class='lab'></span><span class='track'>"
                 f"<em style='left:{refx}'>{ref[1]}</em></span><span class='val'></span></div>")
    s.append("</div>")
    if note:
        s.append(f"<figcaption>{note}</figcaption>")
    s.append("</figure>")
    return "".join(s)


# --------------------------------------------------------------------------- detail pages
E = []


def exp(slug, title, verdict, group, one_line, body):
    E.append(dict(slug=slug, title=title, verdict=verdict, group=group, one=one_line, body=body))


M = "A. Mapping the problem"
I = "B. Ideas that were tested"

exp("exploration", "First look at the baseline", "baseline", M,
    "Detection and memory are nearly perfect; position, yaw and run time are not.",
    "<h2>Idea</h2><p>Before changing anything, measure the supplied solver on <code>session_a</code> "
    "(151 images, 15 s, 30 scored snapshots) and look at every image, not only the scored ones.</p>"
    "<h2>Result</h2>"
    + table(["Area", "Measured"], [
        ["Detection", "255 of 256 in-view objects found; 1 false positive; 13 of 13 objects discovered"],
        ["Memory", "93 of 93 out-of-view objects kept; 0 identity switches"],
        ["Position (in view)", "mean 0.113 m, p95 0.330 m; 32 of 255 over 25 cm"],
        ["Yaw (boxes)", "median 5&deg;, but p95 81&deg;: estimates jump a quarter turn and stay there for seconds"],
        ["Person", "in view 0.232 m; out of view kept 7 of 7, stated radius grows to 5.4 m"],
        ["Second person", "a phantom person in 7 images (9.8&ndash;10.4 s)"],
        ["Run time", "62&ndash;69 s for a 15 s recording; about 0.5 s per step; fitting is 99% of it"],
    ])
    + "<h2>What it led to</h2>"
    + ul(["Objectives: position and yaw first, then the phantom person, then run time.",
          "A claim that was tested and found wrong: adding the bottom-edge correction to person boxes "
          "creates a &minus;0.21 m bias instead of helping.",
          "Named failure cases, for example <code>row_5</code>, a container half hidden behind a drum, "
          "wrong by about 80&deg; for most of the run."])
    + img("fail_1_container_yaw.png", "Quarter-turn yaw errors on the containers.")
    + "<h2>Sources</h2>" + src([("docs/findings.md", "full findings"),
                                ("docs/research-directions.md", "directions derived from them")]))

exp("variants", "Benchmark: 11 variants of one recording", "baseline", M,
    "Re-orderings, speeds, later starts and noise seeds; all still one scene.",
    "<h2>Idea</h2><p>One recording gives one number. To see sensitivity, the recording is replayed as "
    "variants with ground truth rebuilt for each: <code>identity</code>, <code>loop</code>, "
    "<code>speed_1p5</code>, <code>later_start_a</code>, six noise seeds and "
    "<code>no_bottom_bias</code>. Metrics are computed at the 30 official instants and at all images.</p>"
    "<p class='note'>The variants are not independent data. They are the same scene replayed, so they "
    "measure sensitivity to order, timing and noise, and they do not protect against "
    "<a href='../index.html#limits'>overfitting</a>.</p>"
    "<h2>Result (baseline, mean of 11 variants)</h2>"
    + table(["Metric", "Value"], [
        ["Position, official / all images", "0.141 m / 0.120 m"],
        ["Wrong-yaw share (over 45&deg;, all images)", "0.182"],
        ["Extra-person images (sum)", "60"],
        ["Wrong-yaw share across the six noise seeds", "0.132 to 0.359"],
    ])
    + "<h2>What it means</h2>"
    + ul(["The restructured solver in <code>solver/</code> is byte-identical to "
          "<code>baseline/solve.py</code> on every variant when all flags are off.",
          "Three noise seeds understated the spread two- to ten-fold; six were needed.",
          "Removing the detector's bottom shortfall (<code>no_bottom_bias</code>) nearly doubles position "
          "error (0.113 &rarr; 0.223 m).",
          "The variants are not independent. One object, <code>row_5</code>, holds more than half of all "
          "wrong-yaw images."])
    + "<h2>Sources</h2>" + src([("docs/variants.md", "variants, validation and limits"),
                                ("docs/experiment-plan.md", "metrics, criteria and gates")]))

exp("ceilings", "Oracles: what could better input buy?", "ceiling", M,
    "Perfect box edges halve the error. False boxes and missing boxes matter little for accuracy.",
    "<h2>Idea</h2><p>Give the solver impossible help, one kind at a time, to learn which input defect "
    "limits it: remove false boxes (c01), replace every static box by the true silhouette (c02), fill in "
    "missing boxes with perfect ones (c03) or with realistically noisy ones (c05), all three (c04).</p>"
    "<h2>Result (8 variants)</h2>"
    + table(["Run", "Position m (official)", "Wrong-yaw share", "Extra-person images"], [
        ["baseline", "0.136", "0.148", "53"],
        ["c01 no false boxes", "0.136", "0.151", "0"],
        ["c05 missing boxes filled, detector-like noise", "0.134", "0.144", "53"],
        ["c03 missing boxes filled, perfect", "0.106", "0.079", "53"],
        ["c02 true edges", "<b>0.060</b>", "<b>0.070</b>", "53"],
        ["c04 all three", "0.058", "0.047", "0"],
    ])
    + "<h2>What it means</h2>"
    + ul(["Edge quality is the large lever for position and yaw. This is what later motivated refining "
          "the boxes from the image (<a href='box-refine.html'>box refinement</a>).",
          "The phantom person is caused entirely by false boxes.",
          "c03's gain was perfect edges, not more views: with realistic noise (c05) about 5% of it is kept. "
          "Work that only adds boxes (memory, coasting) should not be expected to improve accuracy.",
          "Surprises: with perfect edges two objects get <em>worse</em> in yaw (another position and size "
          "explain the same boxes equally well); removing false boxes <em>increases</em> misses, because a "
          "real track had borrowed evidence from a false box."])
    + "<h2>Sources</h2>" + src([("docs/phase1-results.md", "sections 1&ndash;3"),
                                ("docs/phase2-results.md", "section 2 (c05)")]))

exp("fit-cost", "Fit-cost diagnostic: is the right yaw even cheaper?", "diagnostic", M,
    "On 90% of wrong-yaw images the wrong orientation has the lower cost. The data prefer the error.",
    "<h2>Idea</h2><p>Rebuild every fit from the trace and compare the solver's own cost at the best fit "
    "in the right orientation with the best fit in the wrong one.</p>"
    "<h2>Result (1521 wrong-yaw object-images)</h2>"
    + table(["Outcome", "Share"], [
        ["wrong orientation cheaper", "<b>90%</b>"],
        ["right cheaper, within the switch margin", "10%"],
        ["right clearly cheaper (a search or selection miss)", "0.6% (9 images)"],
    ])
    + table(["Object", "Wrong images", "Character"], [
        ["row_5", "1094", "wrong is clearly cheaper on 83%: the edge hidden behind a drum is flagged, and that is not enough"],
        ["row_2, row_6, side_3", "427", "near ties: nearly square footprints or too little change of bearing"],
    ])
    + "<h2>What it means</h2><p>Better selection between hypotheses cannot fix this. Either the cost "
    "needs new information (occlusion geometry, better edges), or the remaining errors are "
    "undetermined from the views this path gives.</p>"
    + "<h2>Sources</h2>" + src([("docs/phase1-results.md", "section 4"),
                                ("experiments/results/it000_fit_cost.md", "full output")]))

exp("shortfall", "Is the bottom-edge shortfall identifiable?", "diagnostic", M,
    "A sharp minimum exists, but it sits about 2 points below the measured shortfall. Not identifiable by the declared rule.",
    "<h2>Idea</h2><p>The solver assumes the detector's box stops 5.5% short at the bottom. Position "
    "depends strongly on this constant. An earlier online estimate (it022) drifted. Before trying again: "
    "hold the shortfall at each value of a grid, refit every track, and sum the cost. Does the minimum "
    "sit at the true value?</p><h2>Result (end of recording)</h2>"
    + table(["Variant", "Shortfall measured on the boxes", "Minimum of the profile", "Passes"], [
        ["identity", "0.069", "0.049", "no"],
        ["speed_1p5", "0.074", "0.051", "no"],
        ["six noise seeds", "0.063 to 0.080", "0.047 to 0.063", "4 of 6"],
        ["no_bottom_bias", "0.012", "0.014", "yes"],
    ])
    + "<h2>What it means</h2>"
    + ul(["The profile does carry information: every variant has a sharp, bracketed minimum, and it "
          "follows the detector when the shortfall is removed.",
          "But the minimum is not the shortfall measured on the boxes, so a global online estimate would "
          "converge to a different constant. No solver change was drafted.",
          "The fixed constant stays, as a stated limitation for other detectors."])
    + "<h2>Sources</h2>" + src([("docs/shortfall-identifiability.md", "full report"),
                                ("experiments/results/it001_shortfall_profile.md", "tables")]))

exp("code-review", "Independent code review of the baseline", "diagnostic", M,
    "No significant bug. Five confirmed defects, four of which never trigger on this recording.",
    "<h2>Idea</h2><p>A separate review of the supplied solver, its restructured copy and the scorer, "
    "formed from the code and small checks before reading any of the project's reports.</p>"
    "<h2>Result</h2>"
    + table(["#", "Severity", "Finding", "On this recording"], [
        ["F1", "low", "Bottom-edge shrink is applied to an edge cut by the image", "50 of 1047 boxes; no measurable effect on the score"],
        ["F2", "medium", "A person who returns 2 to about 10 s after leaving gets a new identity", "never triggers"],
        ["F3", "low to medium", "The person filter's process noise depends on the image rate", "none (all intervals 100 ms)"],
        ["F4", "low", "The baseline reads a later robot pose when an instant has none (causality)", "never; already fixed in <code>solver/</code>"],
        ["F5", "low", "Projection is wrong for oversized prisms close to the camera", "never"],
        ["F7, F8", "info", "Two scorer figures are easy to misread (yaw coverage, discovery delay)", "always"],
    ])
    + "<h2>What it means</h2><p>Geometry, frames, pixel conventions, residuals, output conventions, "
    "causality and determinism are correct. None of the large errors (the <code>row_5</code> yaw, the "
    "person) is explained by a bug. F2 and F3 matter on recordings unlike this one and are not fixed.</p>"
    + "<h2>Sources</h2>" + src([("docs/code-review.md", "full review")]))

exp("yaw-selection", "Switch margin and axis prior (it011, it012)", "rejected", I,
    "Yaw errors are not a selection problem. Removing the axis prior hurts badly.",
    "<h2>Idea</h2><p>If the solver holds the wrong quarter turn because of hysteresis, a different switch "
    "margin should help (it011a: 0, it011b: 3, baseline 1). If the axis-alignment prior only encodes "
    "this layout, removing it should cost little (it012).</p><h2>Result (8 variants)</h2>"
    + table(["Run", "Wrong-yaw share", "Yaw flips", "Verdict"], [
        ["baseline", "0.148", "104", "&ndash;"],
        ["it011a margin 0", "0.171", "156", "rejected"],
        ["it011b margin 3", "0.156", "100", "inconclusive"],
        ["it012 no axis prior", "0.260", "197", "rejected"],
    ])
    + "<h2>What it means</h2>"
    + ul(["Neither margin reduces wrong yaw; margin tuning was dropped.",
          "Without the axis prior the biggest loser is a <em>rotated</em> container. The prior stays, and "
          "layout dependence is a stated limit."])
    + "<h2>Sources</h2>" + src([("docs/phase1-results.md", "section 3")]))

exp("phantom-person", "The phantom person (it030, it031)", "default", I,
    "Reporting a person after three boxes removes every phantom; the real person appears about two images later.",
    "<h2>Idea</h2><p>Two false boxes are enough for the baseline to report a second person. it030: "
    "report a new person only after three boxes within 0.5 s. it031: do not start a person track from a "
    "box close to the person already tracked.</p><h2>Result (11 variants)</h2>"
    + table(["Run", "Phantom-person images", "Real person missing images", "Outcome"], [
        ["baseline", "60", "4", "&ndash;"],
        ["it030 three boxes", "<b>0</b>", "26", "flag <code>person_three_boxes</code>, on by default"],
        ["it031 suppress near tracked", "60", "4", "no effect: output byte-identical"],
    ])
    + "<h2>What it means</h2>"
    + ul(["The trade: a phantom person stops a robot; the price is that a real person is reported about "
          "0.2 s (two images) later, three on one noise seed. I judge that worth it, so the flag is on "
          "by default in both modes.",
          "All static-object metrics are identical with and without the flag, and it costs no time.",
          "it031's premise was false: the phantom's boxes are about 7 m from the real person.",
          "With one real person in the scene, the cost for two real people cannot be measured here."])
    + "<h2>Sources</h2>" + src([("docs/phase2-results.md", "sections 3&ndash;4"),
                                ("docs/flags-and-combinations.md", "statistics and combinations")]))

exp("it020", "Down-weight border-cut and small boxes (it020)", "inconclusive", I,
    "Official position improves 8 mm, but one object is traded for another and memory gets worse.",
    "<h2>Idea</h2><p>Cut slivers and tiny boxes carry poor edges; give them a larger sigma in the fit.</p>"
    "<h2>Result (11 variants)</h2>"
    + table(["Metric", "Baseline", "it020"], [
        ["Position, official, m", "0.141", "0.133"],
        ["Position, all images, m", "0.120", "0.121"],
        ["Out-of-view position, m", "0.087", "0.111"],
        ["Static duplicates / id switches (sum)", "7 / 2", "22 / 8"],
        ["row_5 position, m", "0.259", "0.181"],
        ["row_1 position, m (drum cut at the image bottom)", "0.150", "0.324"],
    ])
    + "<h2>What it means</h2><p>Reading the official in-view number alone would mislead. For an object "
    "that is mostly seen cut, the cut views are most of the evidence. Not accepted.</p>"
    + "<h2>Sources</h2>" + src([("docs/phase2-results.md", "section 5")]))

exp("it022", "Estimate the bottom shortfall online (it022)", "rejected", I,
    "The estimate does not converge: 0.036 to 0.086 on the same detector.",
    "<h2>Idea</h2><p>Replace the fixed 5.5% bottom-edge shortfall by an estimate from box residuals, to "
    "protect against a detector that behaves differently.</p><h2>Result</h2>"
    + table(["Metric", "Baseline", "it022"], [
        ["Position, 10 ordinary variants, m", "0.133", "0.146"],
        ["Position, <code>no_bottom_bias</code>, m (target &le; 0.15)", "0.223", "0.192"],
        ["Noise seeds worse", "&ndash;", "6 of 6"],
    ])
    + "<h2>What it means</h2><p>The residual is measured against fits that already use the estimate; "
    "range and height absorb it. The follow-up <a href='shortfall.html'>identifiability test</a> showed "
    "why a simple estimate cannot work.</p>"
    + "<h2>Sources</h2>" + src([("docs/phase2-results.md", "section 6")]))

exp("image-feasibility", "Image evidence as a yaw selector (offline)", "not-adopted", I,
    "No silhouette, edge or photometric score passes: the two candidate fits look the same in the image.",
    "<h2>Idea</h2><p>Use the camera images to choose between the &ldquo;keep&rdquo; and "
    "&ldquo;quarter-turn&rdquo; fits: segment the object and score each candidate's projected prism "
    "against the mask, the image edges, or colour consistency across views. A score passes if it picks "
    "the right candidate on at least 60% of wrong cases and the wrong one on at most 5% of right cases.</p>"
    "<h2>Result (<code>identity</code>)</h2>"
    + table(["Score", "Wrong cases fixed (&ge; 60%)", "Right cases broken (&le; 5%)"], [
        ["solver cost (reference)", "16%", "7%"],
        ["S1 silhouette IoU", "30%", "41%"],
        ["S2 with predicted occluders ignored", "53%", "36%"],
        ["S4 outline edges", "63%", "36%"],
        ["S6 photometric", "61%", "32%"],
        ["C1 occlusion geometry inside the fit, no image", "67%", "7%"],
    ])
    + "<h2>Side questions answered</h2>"
    + ul(["<b>How many yaw hypotheses?</b> Two are enough: the truth is among the two cheapest minima at "
          "97% of instants.",
          "<b>Report <code>yaw: null</code> when unsure?</b> No rule pays: withheld estimates are mostly right.",
          "<b>Nearest face instead of centre?</b> Not better estimated, and biased 6 cm towards "
          "&ldquo;farther than it is&rdquo;, the unsafe direction.",
          "<b>Yaw by range:</b> most wrong yaw is far away (near 93%, mid 88%, far 77% within tolerance)."])
    + "<h2>What it means</h2><p>Refitted position and size absorb a quarter turn, so candidates differ by "
    "0.03 to 2 px along the outline. The one promising variant needed no image (C1) and became "
    "<a href='it060.html'>predicted occlusion</a>.</p>"
    + img("imgfeas_candidates.png", "Right and quarter-turned candidates project to almost the same silhouette.")
    + "<h2>Sources</h2>" + src([("docs/image-feasibility.md", "full study")]))

exp("it060", "Predicted occlusion in the box fit (it060)", "optin", I,
    "Position about 5 mm better on 10 of 11 variants, at three times the step time. Opt-in.",
    "<h2>Idea</h2><p>Project the world model's own nearer objects (and the person as a cylinder) into "
    "the image. Where one of them moves a box edge, compare that edge with the predicted <em>visible</em> "
    "box instead of treating it as one-sided.</p><h2>Result (11 variants)</h2>"
    + table(["Metric", "Baseline", "it060", "Note"], [
        ["Position, all images, m", "0.1204", "0.1155", "better on 10 of 11, p = 0.012"],
        ["Wrong-yaw share", "0.182", "0.164", "not distinguishable from seed swings"],
        ["row_5 wrong-yaw images", "1535", "<b>999</b>", "the container behind a drum"],
        ["side_3 wrong-yaw images", "342", "459", "regression"],
        ["Median step time", "331 ms", "744 ms", "one job"],
    ])
    + "<h2>What it means</h2>"
    + ul(["Available as the opt-in flag <code>predicted_occlusion</code>: the position gain is "
          "significant and nothing else is significantly harmed. Not the default, because the gain rests "
          "mostly on one object, one object's yaw gets worse, and it triples the step time.",
          "The position gain reproduces on a second machine; the yaw gain shrinks there.",
          "Combined with real-time mode the position gain mostly survives but the step time is no longer "
          "real-time, so the combination was not accepted."])
    + "<h2>Sources</h2>" + src([("docs/it060-results.md", "full report"),
                                ("docs/flags-and-combinations.md", "statistics and combinations")]))

exp("person-occluder", "The person as an occluder (it062, it063)", "inconclusive", I,
    "The person occluder is what harms two objects, but neither a 1 m uncertainty cap nor an arms-out silhouette repairs it.",
    "<h2>Idea</h2><p>it060 made <code>side_3</code> and <code>row_6</code> worse; both sit behind the "
    "person. Hypothesis: the person's stale, uncertain position bends their edges. Test: use the person "
    "as an occluder only while its stated uncertainty is at most 1 m (it062), with a no-person arm to "
    "isolate the effect; then model the arms-out pose (it063).</p>"
    "<h2>Result (wrong-yaw images, sum of 11 variants)</h2>"
    + table(["Arm", "side_3", "row_6", "row_5", "Wrong-yaw share"], [
        ["baseline", "344", "203", "1539", "0.183"],
        ["it060 (body column, any age)", "550", "297", "1036", "0.176"],
        ["1 m cap", "548", "296", "1036", "0.176"],
        ["arms-out silhouette", "548", "330", "946", "0.176"],
        ["no person occluder", "344", "208", "939", "<b>0.150</b>"],
    ])
    + "<h2>What it means</h2>"
    + ul(["The hypothesis was wrong in a useful way: the harm happens while the person is <em>seen</em>, "
          "not while it is stale. The cap removes the stale positions and the harm stays.",
          "Dropping the person as an occluder is the best arm on yaw, and still missed its position "
          "threshold (3.2 mm where 5 mm was required). It was not adopted.",
          "A side finding: it060 re-run on a second machine was clearly worse than its recorded run, by "
          "about as much as the effects compared here."])
    + "<h2>Sources</h2>" + src([("docs/it062-results.md", "1 m cap and ablations"),
                                ("docs/it063-results.md", "arms-out silhouette")]))

exp("mask-fit", "Mask-overlap pose fitting (offline, two rounds)", "not-adopted", I,
    "Segmentation masks inside the pose fit improve yaw, but fail position, break one object and cost 10x the time.",
    "<h2>Idea</h2><p>Add a term to the fit: overlap between the projected prism and a GrabCut mask, over "
    "up to 8 well-spread views, with predicted occluders removed. The segmentation is seeded from the "
    "model's own previous estimate.</p><h2>Result, round 1 (problem objects pooled)</h2>"
    + table(["Variant", "Wrong-yaw images", "Position m", "Needed"], [
        ["identity", "158 &rarr; 92", "0.101 &rarr; 0.088", "&minus;2 cm"],
        ["noise_s0", "267 &rarr; 160", "0.104 &rarr; 0.097", "&minus;2 cm"],
        ["later_start_a", "154 &rarr; 135", "0.100 &rarr; 0.088", "&minus;2 cm"],
    ])
    + "<h2>Round 2</h2>"
    + ul(["A changed size handling removed the loss on one pallet (<code>back_3</code> 0.191 &rarr; "
          "0.089 m) and turned another object (<code>side_1</code>) a quarter on four variants.",
          "The success definition failed on all seven variants. This was the last round."])
    + "<h2>What it means</h2><p>The mask often prefers a wrong prism to the true one, because loaded "
    "pallets do not fill their boxes. Using the mask for the <em>2D box</em> instead of the 3D pose "
    "turned out to be the simpler and better use of the image: see "
    "<a href='box-refine.html'>box refinement</a>.</p>"
    + img("maskfit_fits.png", "Largest gains (left) and losses (right) per problem object, round 1.")
    + "<h2>Sources</h2>" + src([("docs/mask-overlap-fit.md", "round 1"),
                                ("docs/mask-overlap-round2.md", "round 2")]))

exp("box-refine", "Box refinement from the image (it080)", "default", I,
    "GrabCut tightens every static box before the fit: position 0.141 to 0.127 m, better on 11 of 11 variants.",
    "<h2>Idea</h2><p>The oracles said edge quality is the lever. The baseline never looks at the image. "
    "So: before each step, segment each pallet, container, case and drum inside its detection box "
    "(GrabCut, that image only) and replace the detection box by the mask's box. Nothing else in the "
    "solver changes.</p>"
    "<h2>Step 1: are the refined boxes better? (83 clean boxes)</h2>"
    + table(["Method", "Bottom edge: median error", "Bottom edge: gross errors", "Spread (interquartile, bottom)"], [
        ["detection", "&minus;8.8%", "14%", "10.2 points"],
        ["GrabCut", "&minus;5.0%", "2%", "2.5 points"],
        ["SAM 2.1, box prompt", "&minus;6.4%", "6%", "3.5 points"],
    ])
    + "<h2>Step 2: does the solver do better with them? (11 variants)</h2>"
    + bars("Position error, official instants (lower is better)", [
        ("Baseline, mean", 0.141, "0.141 m"), ("Box refinement, mean", 0.127, "0.127 m"),
        ("Baseline, median", 0.105, "0.105 m"), ("Box refinement, median", 0.069, "0.069 m")])
    + table(["Metric", "Baseline", "Box refinement"], [
        ["Position mean", "0.141 m", "<b>0.127 m</b> (11 of 11 better)"],
        ["Position median", "0.105 m", "<b>0.069 m</b>"],
        ["Within 10 cm", "51%", "60%"],
        ["Wrong-yaw share", "0.182", "0.156"],
        ["Drum position mean", "0.131 m", "0.070 m"],
        ["Position p95", "0.385 m", "0.410 m (worse)"],
        ["Remembered (out-of-view) position", "0.087 m", "0.101 m (worse)"],
        ["Missed / false static objects, all images (sum)", "105 / 14", "130 / 35 (worse)"],
        ["Median step time", "517 ms", "638 ms"],
    ])
    + "<h2>What it means</h2>"
    + ul(["The typical object improves a lot (median &minus;36%); the mean moves less because the worst "
          "cases get somewhat worse.",
          "Drums carry much of the gain, against expectation: a mask assumes no shape.",
          "<b>Where it is on.</b> Its main cost is run time: about 120 ms more per image. So it is on for "
          "offline runs, where time does not count, and off in real-time mode, where it would drop the "
          "frame rate from 25 to 6 images per second. <code>--no-flag box_refine</code> turns it off.",
          "<b>Its accuracy trade-offs</b> are the three rows marked worse: the tail (p95), remembered "
          "positions, and missed or false static objects on some images, mostly on one noise seed. I "
          "accept them for the gain on the objects in view, which is what the robot plans on.",
          "Rendering here is clean; a real camera would segment worse."])
    + img("box_refine_grabcut_best_worst.png", "GrabCut refinement: best and worst cases.")
    + "<h2>Sources</h2>" + src([("docs/box-refine.md", "step 1: box quality"),
                                ("docs/box-refine-replay.md", "step 2: replay through the unchanged solver"),
                                ("docs/box-refine-default.md", "it080 in the solver, and the decision"),
                                ("solver/worldmodel/box_refine.py", "implementation")]))

exp("rt-mode", "Real-time mode (--rt)", "mode", I,
    "Mean step 409 ms to 58 ms on four CPUs, with no loss in any mean accuracy metric.",
    "<h2>Idea</h2><p>The baseline needs about 0.4 s per image from a 10 Hz camera. Fitting is 99% of "
    "that, and most of it is exploration that changes nothing: past six boxes the previous estimate "
    "wins 99% of fits. So choose the work per track and per image.</p>"
    + table(["Path", "When", "Optimiser runs"], [
        ["skip", "a settled track whose new box the estimate already explains", "0"],
        ["refine", "otherwise", "1, from the previous estimate"],
        ["full", "young track, unsettled, a box that contradicts the estimate, a changed viewpoint, or a backstop count", "as the baseline"],
    ])
    + "<h2>Result (11 variants)</h2>"
    + bars("Mean time per image (lower is better)", [
        ("Baseline", 409, "409 ms"), ("Path selection only", 189, "189 ms"),
        ("+ batched Jacobian", 135, "135 ms"), ("+ cheaper refine fits", 102, "102 ms"),
        ("+ leaner projection (one CPU)", 90, "90 ms"), ("+ parallel tracks (four CPUs)", 58, "58 ms")],
        ref=(100, "10 Hz"), note="x86-64 Linux, one job, paired repeats.")
    + table(["Metric, mean of 11 variants", "Baseline", "--rt"], [
        ["Position, official", "0.1412 m", "0.1408 m"],
        ["Position, all images", "0.1206 m", "0.1188 m"],
        ["Wrong-yaw share", "0.183", "0.173"],
        ["Recall, misses, false positives, id switches", "equal on every variant", ""],
    ])
    + "<h2>What it means</h2>"
    + ul(["10 Hz on average, not a hard guarantee: the 95th-percentile step is about 140 ms on four "
          "CPUs and 240 ms on one. On one CPU the original recording averages 119 ms.",
          "Two further ideas were tried and rejected: frozen sizes on the refine path (no measurable "
          "saving), and waiting for a second contradicting box before exploring (one object locked onto "
          "the wrong quarter turn on two noise seeds).",
          "A deadline-aware replay, where images are dropped when a step overruns, showed that track "
          "birth (three boxes within 0.65 s) is the next thing to break under a hard deadline.",
          "Individual objects that sit between two orientations move both ways; the means do not."])
    + "<h2>Sources</h2>" + src([("docs/rt-mode.md", "full report, every stage"),
                                ("docs/flags-and-combinations.md", "combinations with the flags")]))

# --------------------------------------------------------------------------- page shell
CSS = """
:root{color-scheme:light;--bg:#fbfaf7;--fg:#1c1b19;--muted:#6b6862;--line:#e2ded6;--card:#fff;--accent:#1f5fa8;
--series-1:#257de0;--c-default:#1d7a4c;--c-mode:#1d7a4c;--c-optin:#1f5fa8;
--c-baseline:#5b6470;--c-ceiling:#7a5ea8;--c-diagnostic:#1f5fa8;--c-rejected:#b3402f;
--c-inconclusive:#a06a00;--c-not-adopted:#a06a00;--c-planned:#5b6470;--c-tool:#1f5fa8}
@media (prefers-color-scheme:dark){:root{color-scheme:dark;--bg:#161614;--fg:#eceae4;--muted:#a09c94;
--line:#34322e;--card:#1e1e1b;--accent:#7fb2ee;--series-1:#338ced;--c-default:#6fcf9a;--c-mode:#6fcf9a;
--c-optin:#7fb2ee;--c-baseline:#9aa3ae;--c-ceiling:#b9a2e0;--c-diagnostic:#7fb2ee;--c-rejected:#ee8a79;
--c-inconclusive:#e0b25a;--c-not-adopted:#e0b25a;--c-planned:#9aa3ae;--c-tool:#7fb2ee}}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--fg);font:16px/1.55 system-ui,-apple-system,"Segoe UI",sans-serif}
main{max-width:920px;margin:0 auto;padding:28px 20px 64px}
nav{font-size:14px;margin-bottom:18px;color:var(--muted)}
nav.toc{display:flex;flex-wrap:wrap;gap:6px 16px;border-top:1px solid var(--line);border-bottom:1px solid var(--line);padding:10px 0}
a{color:var(--accent)}
h1{font-size:30px;line-height:1.2;margin:.2em 0 .3em;text-wrap:balance}
h2{font-size:21px;margin:2.2em 0 .5em;scroll-margin-top:12px}
h3{font-size:16px;margin:1.5em 0 .3em}
.lead{font-size:18px;color:var(--muted);max-width:64ch}
p,li{max-width:74ch}
code{font:13px ui-monospace,Menlo,Consolas,monospace;background:var(--line);padding:1px 4px;border-radius:3px}
.scroll{overflow-x:auto}
table{border-collapse:collapse;width:100%;margin:.6em 0 1em;font-size:14.5px}
th,td{text-align:left;padding:7px 10px;border-bottom:1px solid var(--line);vertical-align:top}
th{font-weight:600;color:var(--muted);font-size:13px}
td{font-variant-numeric:tabular-nums}
.chip{display:inline-block;font-size:12px;font-weight:600;padding:1px 8px;border-radius:10px;
border:1px solid currentColor;white-space:nowrap}
""" + "".join(f".chip.{k}{{color:var(--c-{k})}}" for k in VERDICTS) + """
.cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:12px;margin:1em 0}
.card{background:var(--card);border:1px solid var(--line);border-radius:8px;padding:12px 14px}
.card b{display:block;font-size:22px;font-variant-numeric:tabular-nums}
.card span{font-size:13px;color:var(--muted)}
.note{border-left:3px solid var(--line);padding:2px 14px;color:var(--muted);margin:1em 0}
.warn{background:var(--card);border:1px solid var(--line);border-left:4px solid var(--c-rejected);border-radius:8px;padding:4px 18px 8px;margin:1em 0}
.warn h3{margin-top:.8em}
figure{margin:1.2em 0}img{max-width:100%;border:1px solid var(--line);border-radius:6px}
figcaption{font-size:13px;color:var(--muted)}
.viz{background:var(--card);border:1px solid var(--line);border-radius:8px;padding:14px 16px}
.viz-title{font-size:14px;font-weight:600;color:var(--fg);margin-bottom:10px}
.bars{display:grid;grid-template-columns:max-content minmax(60px,1fr) max-content;gap:8px 10px;align-items:center;font-size:13.5px}
.brow{display:contents}
.brow .lab{text-align:right;max-width:200px}
.brow .val{font-weight:600;font-variant-numeric:tabular-nums;white-space:nowrap}
.track{position:relative;height:18px;border-left:1px solid var(--line)}
.track .bar{display:block;height:100%;min-width:2px;background:var(--series-1);border-radius:0 4px 4px 0}
.track .ref{position:absolute;top:-5px;bottom:-5px;border-left:1px dashed var(--muted)}
.reflab .track{height:14px;border:0}
.reflab em{position:absolute;transform:translateX(-50%);font-style:normal;font-size:12px;color:var(--muted);white-space:nowrap}
@media (max-width:520px){.bars{grid-template-columns:minmax(60px,1fr) max-content;gap:2px 10px}
.brow .lab{grid-column:1/-1;text-align:left;max-width:none;margin-top:6px}.reflab .lab{display:none}}
.grid2{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(380px,100%),1fr));gap:12px}
.grid2 figure{margin:0}
li{margin:.25em 0}
footer{margin-top:48px;font-size:13px;color:var(--muted);border-top:1px solid var(--line);padding-top:12px}
"""


def page(path, title, body, depth, home=False):
    up = "../" * depth
    crumb = "" if home else f"<nav><a href='{up}index.html'>&larr; Overview</a></nav>"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        "<!DOCTYPE html>\n<html lang='en'><head><meta charset='utf-8'>"
        "<meta name='viewport' content='width=device-width,initial-scale=1'>"
        f"<title>{html.unescape(title)}</title><style>{CSS}</style></head>"
        f"<body><main>{crumb}{body}"
        "<footer>Generated by <code>docs/site/build.py</code>. Numbers are copied from the reports under "
        f"<code>docs/</code>, which remain the source of truth. State: {STATE}.</footer>"
        "</main></body></html>\n")


def build():
    (HERE / "style.css").unlink(missing_ok=True)
    for i, e in enumerate(E):
        prev_ = f"<a href='{E[i-1]['slug']}.html'>&larr; {E[i-1]['title']}</a>" if i else ""
        next_ = f"<a href='{E[i+1]['slug']}.html'>{E[i+1]['title']} &rarr;</a>" if i + 1 < len(E) else ""
        body = (f"<h1>{e['title']}</h1><p>{chip(e['verdict'])}</p><p class='lead'>{e['one']}</p>{e['body']}"
                f"<p style='display:flex;justify-content:space-between;gap:16px;margin-top:2.5em;max-width:none'>"
                f"<span>{prev_}</span><span>{next_}</span></p>")
        page(HERE / "exp" / f"{e['slug']}.html", e["title"], body, 1)

    rows, group = [], None
    for e in E:
        if e["group"] != group:
            group = e["group"]
            rows.append([f"<b>{group}</b>", "", ""])
        rows.append([f"<a href='exp/{e['slug']}.html'>{e['title']}</a>", chip(e["verdict"]), e["one"]])

    index = (
        "<h1>A causal single-camera world model for a warehouse robot</h1>"
        "<p class='lead'>Evaluation and improvement of a supplied baseline: what the problem is, what "
        "got better, how the weak points were found, and every idea that was tried, including the ones "
        "that failed.</p>"
        "<nav class='toc'><a href='#problem'>Problem</a><a href='#summary'>Results summary</a>"
        "<a href='#measure'>How we measured</a><a href='#limits'>Known limitations</a>"
        "<a href='#results'>All results</a><a href='#tools'>Tools</a><a href='#not-taken'>Directions not taken</a><a href='#cost'>Cost</a></nav>"

        # 1 ------------------------------------------------------------------
        "<h2 id='problem'>1. Problem recap</h2>"
        "<p>A robot drives through a simulated warehouse with one camera. For each image it receives 2D "
        "detection boxes (class and confidence, no depth, no identity) and its own pose. The detections "
        "are noisy: boxes are missing, their edges are off by a few percent, and some are false. "
        "The world model must report, in the robot's frame, where each pallet, container, case, drum "
        "and person is, which way box-shaped objects face, and keep objects in memory after they leave "
        "the view. It must be causal: at each instant only data up to that instant may be used.</p>"
        "<p>The assignment supplies a working baseline, one 15-second recording with ground truth, and a "
        "scorer. The task is to decide what a meaningful improvement is, measure it, and show it.</p>"
        "<p><b>Objectives chosen</b>, in this order: position and yaw accuracy of static objects (where a "
        "robot plans around goods), no phantom people (a phantom person stops a robot), and processing "
        "time (the camera delivers 10 images per second; to carry no growing delay the algorithm must take about 100 ms per image on average, and the baseline takes about 400 ms).</p>"

        # 2 ------------------------------------------------------------------
        "<h2 id='summary'>2. Results: executive summary</h2>"
        "<div class='cards'>"
        "<div class='card'><b>0.141 &rarr; 0.127 m</b><span>position error (mean, in view); median 0.105 &rarr; 0.069 m. Box refinement, default mode</span></div>"
        "<div class='card'><b>60 &rarr; 0</b><span>images with a phantom person, over 11 test variants. Both modes</span></div>"
        "<div class='card'><b>409 &rarr; 58 ms</b><span>mean time per image with <code>--rt</code> on four CPUs, accuracy unchanged</span></div>"
        "<div class='card'><b>18.2% &rarr; 15.6%</b><span>yaw estimates wrong by more than 45&deg;. Default mode</span></div>"
        "</div>"
        "<p>One program, two modes. Both were measured on 11 variants of the development recording "
        "against the unchanged baseline. There is no separate test set, so read the accuracy gains "
        "with the <a href='#limits'>overfitting caveat</a>.</p>"
        + table(["", "Baseline", "Default mode", "Real-time mode (<code>--rt</code>)"], [
            ["What is on", "&ndash;", "box refinement from the image; person after three boxes",
             "per-track path selection and faster fitting; person after three boxes"],
            ["Position error, mean", "0.141 m", "<b>0.127 m</b>", "0.141 m"],
            ["Position error, median", "0.105 m", "<b>0.069 m</b>", "as baseline"],
            ["Wrong-yaw share", "0.182", "<b>0.156</b>", "0.173"],
            ["Phantom-person images (sum)", "60", "<b>0</b>", "<b>0</b>"],
            ["Mean time per image", "409 ms", "about 120 ms more than baseline", "<b>58 ms</b> on four CPUs, 90 ms on one"],
            ["What it costs", "&ndash;",
             "remembered positions 1.4 cm worse; more missed and false static objects on some images; "
             "a real person is reported about 0.2 s later",
             "10 Hz on average, not guaranteed (95th percentile about 140 ms); a real person about 0.2 s later"],
        ])
        + "<div class='grid2'>"
        + bars("Position error in view, mean of 11 variants", [
            ("Baseline", 0.141, "0.141 m"), ("Default mode", 0.127, "0.127 m"), ("Real-time mode", 0.141, "0.141 m")])
        + bars("Mean time per image", [
            ("Baseline", 409, "409 ms"), ("Real-time, one CPU", 90, "90 ms"), ("Real-time, four CPUs", 58, "58 ms")],
            ref=(100, "10 Hz"))
        + "</div>"
        "<p class='note'>Box refinement costs run time, about 120 ms per image. That is why it is on for "
        "offline runs and off in real-time mode. Its smaller accuracy trade-offs are in the last row; the "
        "<a href='exp/box-refine.html'>detail page</a> has every number. A third improvement, "
        "<a href='exp/it060.html'>predicted occlusion</a>, is available as an opt-in flag.</p>"

        # 3 ------------------------------------------------------------------
        "<h2 id='measure'>3. How we measured the current state and found what to optimise</h2>"
        "<h3>Step 1: measure more than the scorer does</h3>"
        "<p>The supplied scorer looks at 30 instants of one recording. We added metrics on all 151 "
        "images, and replayed the recording as 11 variants (looped, faster, later starts, six noise "
        "seeds, a detector without its bottom-edge shortfall), with ground truth rebuilt for each. "
        "The baseline turned out nearly perfect at detection and memory, and weak in four places: "
        "position (0.141 m), yaw that jumps a quarter turn and stays wrong for seconds (18% of "
        "estimates), a phantom second person, and time. "
        "<a href='exp/exploration.html'>First look</a> &middot; <a href='exp/variants.html'>Variants</a></p>"
        "<h3>Step 2: ask what better input could buy</h3>"
        "<p>Oracle experiments hand the solver impossible help, one kind at a time. Only one kind matters "
        "for accuracy: the quality of the box edges. <a href='exp/ceilings.html'>Oracles</a></p>"
        + bars("Position error with oracle inputs (8 variants)", [
            ("Baseline", 0.136, "0.136 m"), ("No false boxes", 0.136, "0.136 m"),
            ("Missing boxes restored, noisy", 0.134, "0.134 m"), ("Missing boxes restored, perfect", 0.106, "0.106 m"),
            ("True box edges", 0.060, "0.060 m"), ("All three", 0.058, "0.058 m")])
        + "<h3>Step 3: ask why the yaw is wrong</h3>"
        "<p>On 90% of wrong-yaw images the solver's own cost is lower for the wrong orientation: position "
        "and size absorb a quarter turn. So choosing better between hypotheses cannot help; the fit needs "
        "better evidence. <a href='exp/fit-cost.html'>Fit-cost diagnostic</a></p>"
        "<h3>Step 4: check the foundations</h3>"
        "<p>An independent <a href='exp/code-review.html'>code review</a> found no significant bug, so the "
        "errors are not implementation mistakes. A <a href='exp/shortfall.html'>profile test</a> showed "
        "that the detector's bottom-edge constant cannot simply be estimated from the data.</p>"
        "<h3>Step 5: one rule for judging an idea</h3>"
        "<p>Each idea is written down with its hypothesis before it is run, and compared with the "
        "baseline variant by variant. It becomes a switchable flag if at least one objective improves "
        "significantly and none is significantly harmed. &ldquo;Significantly&rdquo; is judged against "
        "the spread between noise seeds, because that spread is larger than most effects. Processing "
        "time counts only in real-time mode. <a href='flags.html'>Flags and acceptance rule</a></p>"

        # 4 ------------------------------------------------------------------
        "<h2 id='limits'>4. Known limitations</h2>"
        "<div class='warn'><h3>The biggest one: overfitting</h3>"
        "<p>The improvements above are probably overstated, and I cannot say by how much.</p>"
        + ul([
            "<b>The 11 variants are practically one sequence.</b> They replay the same 15-second "
            "recording: the same objects in the same places, the same person, the same path. Re-ordering, "
            "speed and noise seeds change the details, not the scene. A gain that holds on all 11 has "
            "been confirmed on one warehouse, eleven times.",
            "<b>Tens of experiments were scored on those same variants.</b> Every idea on this page, "
            "every threshold and every decision to keep or drop something was judged against the same "
            "data. When that many attempts are compared on one test, the best ones are partly the ones "
            "that happen to suit this test. The reported gains therefore contain a selection effect on "
            "top of any real effect.",
            "<b>There is no real test set.</b> No recording was kept apart, and none exists that shows a "
            "different scene. So nothing here measures how much of each gain would survive elsewhere.",
            "<b>What limits the damage, but does not remove it.</b> Each hypothesis and its threshold "
            "were written down before the run; effects are judged against the spread between noise "
            "seeds; failed ideas are reported and not retried until they pass. This guards against "
            "noise, not against fitting the scene.",
        ])
        + "<p><b>The remedy</b> is independent data: new layouts, paths and people with exact ground "
        "truth, never used for tuning. That is the purpose of the "
        "<a href='generator.html'>synthetic sequence generator</a>, which I planned and did not build. "
        "Until it exists, the results should be read as &ldquo;works on this scene&rdquo;. The "
        "real-time speed-up is the least affected, because it is a property of the computation more "
        "than of the scene.</p></div>"
        "<h3>Other limitations</h3>"
        + ul([
            "<b>One object dominates the yaw numbers.</b> One container behind one drum carries more "
            "than half of all yaw errors.",
            "<b>Constants tuned on this recording.</b> The baseline's size priors and its 5.5% bottom-edge "
            "shortfall were tuned on this recording's ground truth by the baseline's author. Without the "
            "shortfall in the detections, position error doubles.",
            "<b>The defaults carry trade-offs.</b> Box refinement costs run time (so it is off in "
            "real-time mode) and makes remembered positions slightly worse; the three-box person rule "
            "reports a real person about 0.2 s later. A different operation could weigh these "
            "differently, which is why both are flags.",
            "<b>Clean rendering.</b> GrabCut works well on this simulator's flat floor and saturated "
            "colours. A real camera would segment worse.",
            "<b>Real-time is an average.</b> 58 ms mean on four CPUs; one step in several still exceeds "
            "100 ms, and behaviour under a hard deadline with dropped images is not solved.",
            "<b>Machine dependence.</b> The same program gives results that differ by up to 1 mm between "
            "arm64 macOS and x86 Linux, and one yaw result (predicted occlusion) shrank on the second machine.",
            "<b>Layout assumption.</b> The solver's axis-alignment prior helps on this layout; it could "
            "not be removed without large losses, and its effect on a differently arranged warehouse is unknown.",
        ])

        # 5 ------------------------------------------------------------------
        + "<h2 id='results'>5. Results overview</h2>"
        "<p>Each row links to a short page with the idea, the key numbers and the full report.</p>"
        + table(["Experiment", "Outcome", "In one line"], rows)

        # 6 ------------------------------------------------------------------
        + "<h2 id='tools'>6. Tools</h2>"
        + table(["Tool", "What it is for"], [
            ["Solver interfaces (&ldquo;seams&rdquo;)",
             "The baseline was restructured into a package with seven named interfaces (observation model, "
             "association, start generation, yaw selection, person measurement, person tracks, reporting). "
             "An idea is one strategy on one seam. With every flag off the output is byte-identical to the "
             f"supplied baseline, and a test checks it. <a href='{REPO}docs/architecture.md'>Architecture</a>"],
            ["<a href='viewer.html'>Debug viewer</a>",
             "A local web app: video with overlays, a top-down map and a per-frame table against ground "
             "truth, for several runs side by side."],
            ["<a href='exp/variants.html'>Variants and oracles</a>",
             "Builds the 11 test variants and the oracle inputs, with ground truth rebuilt for each."],
            ["<a href='flags.html'>Flags mechanism and acceptance rule</a>",
             "Accepted ideas become named switches (<code>--flag</code>, <code>--no-flag</code>), so they "
             "can be combined and their combined effect measured."],
            ["<a href='generator.html'>Synthetic sequence generator</a> " + chip("planned"),
             "New layouts, paths and people with exact ground truth. In a real project I would build this "
             "first. I skipped it here because of the time limit: from past experience it looks easy and "
             "then has many nuances."],
        ])

        # 7 ------------------------------------------------------------------
        + "<h2 id='not-taken'>7. More directions that were not taken</h2>"
        + table(["Direction", "Why it looked worthwhile", "Why not"], [
            ["Two yaw hypotheses kept in parallel", "the truth is among the two cheapest fits at 97% of instants",
             "what is missing is evidence to choose, not hypotheses; drafted, never run"],
            ["No person occluder inside predicted occlusion", "the best arm on yaw in the ablation (0.183 &rarr; 0.150)",
             "missed its position threshold; would need its own evaluation as a flag"],
            ["SAM 2.1 instead of GrabCut for box refinement", "better top edges on clean boxes",
             "CPU time; worse on the one variant replayed"],
            ["Refine boxes only at key frames", "would cut the 120 ms cost of refinement, perhaps enough for real-time mode",
             "not measured"],
            ["Hard-deadline real-time", "the honest operational test: drop images when a step overruns",
             "a first replay showed track birth breaks first; needs a redesign of the track lifecycle"],
            ["Analytic Jacobian", "removes most of the remaining fitting cost", "the 10 Hz average was reached without it"],
            ["Tighter out-of-view person radius", "the stated radius averages 3 m while the actual error is under 1 m",
             "one person and seven samples per variant: too little to tune on"],
            ["Person measurement near image borders; border handling in association", "named failure cases in the first findings",
             "lower priority than position and yaw; never run"],
            ["Person identity after a long absence; frame-rate-dependent filter noise", "confirmed defects from the code review",
             "never trigger on this recording, so a fix could not be evaluated here"],
        ])
        # 8 ------------------------------------------------------------------
        + "<h2 id='cost'>8. What the work cost</h2>"
        "<p>The work was done with an AI coding assistant, in several sessions, mostly one per task. <b>The real bill is the 100-dollar monthly subscription, and the work "
        "fitted comfortably within it.</b> The table shows the <b>API cost</b>: what the same usage "
        "would have cost at pay-per-use list prices, as reported by the sessions themselves. It is a "
        "measure of the size of the effort, not money spent.</p>"
        + table(["Session", "API cost", "Active hours"], [
            ["Main development (12 transcripts, mostly sub-agents)", "$201", "10.2"],
            ["Further development in a separate work tree", "$58", "2.2"],
            ["Knowledge base for the repository", "$3", "0.1"],
            ["Debug viewer", "$1", "0.1"],
            ["Real-time mode", "$32", "2.0"],
            ["Person as occluder", "$26", "0.7"],
            ["Shortfall identifiability", "$22", "0.3"],
            ["Acceptance statistics, flags and combinations", "$69", "1.2"],
            ["Independent code review", "$20", "0.4"],
            ["Results review, coordination of the sessions, this overview", "$46", "0.4"],
            ["<b>Total API cost</b>", "<b>about $480</b>", "<b>about 17.5</b>"],
            ["<b>Real bill</b>", "<b>$100 monthly subscription</b>", ""],
        ])
        + "<p class='note'>Active hours are the assistant's working time and are approximate. For most "
        "sessions they are the sum of the recorded turn durations, which leaves out the time spent "
        "waiting for long solver runs between turns, so those figures are lower bounds. Most of the tokens "
        "are re-reads of the same context in long sessions, which are priced at a fraction of the "
        "normal rate.</p>")
    page(HERE / "index.html", "World model: evaluation and improvement", index, 0, home=True)

    flags = (
        "<h1>Flags and the acceptance rule</h1><p>" + chip("tool") + "</p>"
        "<p class='lead'>An accepted idea becomes a named switch. The supplied baseline stays reachable, "
        "and combinations can be measured instead of assumed.</p>"
        "<h2>The flags</h2>"
        + table(["Flag", "Default", "With <code>--rt</code>", "Effect"], [
            ["<code>box_refine</code>", "on", "off", "static boxes refined from the image; position 0.141 &rarr; 0.127 m"],
            ["<code>person_three_boxes</code>", "on", "on", "no phantom person; a real person about two images later"],
            ["<code>predicted_occlusion</code>", "off", "off", "position about 5 mm better; three times the step time"],
        ])
        + "<p><code>python solver/solve.py IN OUT [--rt] [--flag NAME] [--no-flag NAME]</code>. With "
        "<code>--no-flag person_three_boxes --no-flag box_refine</code> the output is the supplied "
        "baseline's, byte for byte. Two flags on the same interface are refused.</p>"
        "<h2>The acceptance rule</h2>"
        + table(["Question", "Rule", "Why"], [
            ["Does an idea become a flag?",
             "At least one primary objective (position, wrong yaw, phantom person; step time in real-time mode) "
             "improves significantly, and no other objective or guardrail is significantly harmed.",
             "One clear gain is useful if it can be switched on where it matters, and flags can be combined."],
            ["What is &ldquo;significantly&rdquo;?",
             "Paired per-variant differences against the baseline: a sign test over the 11 variants, with "
             "tolerances taken from the spread between the six noise seeds.",
             "Wrong-yaw share alone ranges from 0.13 to 0.36 across seeds; a threshold on the mean is finer than the noise."],
            ["Does processing time count?", "Only in real-time mode, where a lower step time is itself a gain.",
             "Without a deadline, accuracy is the objective."],
            ["Does a flag become the default?",
             "A separate, stricter step: the gain must not rest on one object, and the trade-off must be worth it for the robot.",
             "A default affects every run; a flag only those who ask for it."],
        ])
        + "<p><code>box_refine</code> is the case the time rule was made for: its main cost is run time, so "
        "it is on offline and off with <code>--rt</code>. Both defaults also carry a smaller accuracy "
        "trade-off that I accept: <code>person_three_boxes</code> reports a real person about 0.2 s later, "
        "and <code>box_refine</code> makes remembered positions and some detection counts slightly worse. "
        "The detail pages give the numbers.</p>"
        "<h2>Combinations</h2><p>Declared before they were run.</p>"
        + table(["Combination", "Result", "Do the effects add?"], [
            ["person after three boxes + predicted occlusion", "accepted", "exactly: no interaction on any variant or metric"],
            ["real-time + person after three boxes", "accepted", "exactly; the person rule costs no time"],
            ["real-time + predicted occlusion", "not accepted", "position gain mostly survives, but the step time is no longer real-time"],
            ["real-time + box refinement", "off in real-time mode", "frame rate falls from 25 to 6 images per second"],
        ])
        + "<h2>Sources</h2>" + src([("docs/flags-and-combinations.md", "statistics and combinations"),
                                    ("docs/experiment-plan.md", "criteria, section 5"),
                                    ("solver/flags.json", "the flags")]))
    page(HERE / "flags.html", "Flags and acceptance rule", flags, 0)

    viewer = (
        "<h1>The debug viewer</h1><p>" + chip("tool") + "</p>"
        "<p class='lead'>A local web app for looking at a world model against ground truth, frame by frame. "
        "It answers &ldquo;what did the model believe at this instant, and why was it scored that way?&rdquo; "
        "without writing a script.</p>"
        + img("viewer_overview.jpg", "The whole viewer at snapshot 13 (t = 7.0 s) with three runs loaded: "
              "baseline, default mode and real-time mode. Top: video with overlays and the top-down map. "
              "Middle: totals per run for this snapshot and for the recording. Bottom: one row per object per run.")
        + img("viewer_player_map.jpg", "Player and map with one run shown. Green: ground truth as projected "
              "3D boxes and cylinders. Thin boxes: input detections, red when false. Orange: the run's "
              "estimates with floor marker, post and uncertainty circle.")
        + img("viewer_detections.jpg", "The detections tab: every input box of the frame, the object it "
              "belongs to, and whether it is true, false or a missed object.")
        + "<h2>Run it</h2><p><code>python viewer/server.py --inputs . --outputs &lt;dir&gt;</code>, then open "
        "<code>http://127.0.0.1:8765/</code>. Runs are read from "
        "<code>&lt;outputs&gt;/&lt;session&gt;/&lt;run&gt;.jsonl</code> in the submission schema. Standard "
        "library server, plain HTML and JavaScript, no build step.</p>"
        "<h2>What it shows</h2>"
        + table(["Panel", "Content"], [
            ["Player", "The frame with input detections (true, false, duplicate), ground truth as projected 3D "
                       "boxes and cylinders, and each run as a floor marker, post, yaw arrow and uncertainty "
                       "circle. Between snapshots the last one is held, re-projected with the current pose and "
                       "dimmed, with its age."],
            ["World map", "Top-down view: robot, path, field of view, ground truth, every run, and a line from "
                          "each prediction to its matched object."],
            ["Table", "One row per due object per run plus unmatched predictions, with selectable columns "
                      "(outcome, errors, status, uncertainty). A second tab lists the input detections."],
            ["Totals", "For the current snapshot and the whole recording. The recording totals equal the "
                       "official scorer's <code>summary.json</code>; a test checks this."],
            ["Export", "Every frame to PNG, and MP4 if <code>ffmpeg</code> is installed."],
        ])
        + "<h2>Design choices</h2>"
        + ul(["Matching and errors come from the official scorer, so the viewer cannot disagree with it.",
              "Run outputs carry no size or height, so none is invented when drawing them.",
              "Metrics are never computed against interpolated ground truth.",
              "It reads ground truth, so it is a development tool; nothing in the solver imports it.",
              "Several runs can be shown side by side, one colour each: baseline, default and "
              "<code>--rt</code> outputs can be compared on the same frame."])
        + "<h2>Sources</h2>" + src([("viewer/README.md", "usage"), ("docs/debug-viewer/plan.md", "design")]))
    page(HERE / "viewer.html", "Debug viewer", viewer, 0)

    gen = (
        "<h1>Plan: a synthetic sequence generator</h1><p>" + chip("planned") + "</p>"
        "<p class='lead'>Every conclusion here rests on one scene. A generator would produce new "
        "warehouses, paths and people in the kit's own input format, with exact ground truth.</p>"
        "<h2>Why it matters most: overfitting</h2>"
        "<p>All 11 test variants replay one recording, and tens of experiments were judged on them. "
        "The best results are therefore partly fitted to this specific test, and there is no real test "
        "set to show by how much (see <a href='index.html#limits'>known limitations</a>). Generated "
        "scenes would be split in two: one set to develop on, and one that is only run once, on the "
        "final program, to report the numbers.</p>"
        "<p class='note'>In a real project I would build this first. I skipped it here because of the "
        "time limit: from past experience it looks easy and then has many nuances.</p>"
        "<h2>What it would settle</h2>"
        + table(["Open question", "What generated scenes must contain"], [
            ["Are yaw errors behind occluders typical, or is it one container?",
             "Many containers behind occluders with random relative pose, occluder size and approach path"],
            ["Is &ldquo;edges, not views&rdquo; general?",
             "Occlusion from a depth buffer; detector noise as separate switches (bias, jitter, correlated, heavy-tailed)"],
            ["Does box refinement hold up?", "Rendered images with textured floors, lighting and loads that do not fill their boxes"],
            ["Near-square pallets", "Varied aspect ratios and sizes, random yaw, paths with and without an oblique view"],
            ["Is the axis prior safe?", "Floor plans with objects at arbitrary yaw"],
            ["Cost of the three-box person rule", "Two or more real people, close pairs, recurring false person boxes"],
            ["Other detectors", "Known, different bottom-edge shortfalls"],
        ])
        + "<h2>Proposed stages</h2>"
        + table(["Stage", "Content", "Status"], [
            ["1. Boxes only", "Floor plan of prisms and cylinders, a robot path, walking people; a depth buffer "
                              "decides the visible part of each object; 2D boxes come from that.", "not built"],
            ["2. Detector model", "Per-edge bias and jitter, misses, false and duplicate boxes, the bottom "
                                  "shortfall. A first version exists from the noisy-fill oracle "
                                  "(<code>benchmark/detector_noise.py</code>), fitted on this recording.",
             "partly built"],
            ["3. Validation", "Regenerate this recording's layout and compare box statistics and baseline "
                              "scores with the real one before trusting any new scene.", "not built"],
            ["4. Rendered images", "Needed now that the default mode reads the image (box refinement). "
                                   "Simple shaded prisms would be optimistic.", "open"],
        ])
        + "<h2>The nuances</h2>"
        + ul(["A generator built from the solver's own assumptions (prisms, flat floor, pinhole) cannot expose "
              "errors in those assumptions.",
              "A noise model fitted on the one real recording carries that recording's detector into every scene.",
              "The true objects here are slightly smaller than their ground-truth prisms (about 2 px on every "
              "edge); a generator has to decide which of the two it reproduces.",
              "People: the simulator's fixed arms-out pose, walking speed limits, and when a person counts as "
              "in view all affect scoring."])
        + "<h2>Sources</h2>" + src([("docs/experiment-plan.md", "when generated scenes are needed"),
                                    ("docs/phase1-results.md", "section 7"), ("docs/phase2-results.md", "section 9")]))
    page(HERE / "generator.html", "Synthetic sequence generator plan", gen, 0)

    # GitHub Pages serves docs/: send its root to the site and skip Jekyll.
    (HERE.parent / "index.html").write_text(
        "<!DOCTYPE html>\n<meta charset='utf-8'><title>World model overview</title>"
        "<meta http-equiv='refresh' content='0; url=site/index.html'>"
        "<a href='site/index.html'>Overview</a>\n")
    (HERE.parent / ".nojekyll").write_text("")
    stale = {p.name for p in (HERE / "exp").glob("*.html")} - {e["slug"] + ".html" for e in E}
    for name in stale:
        (HERE / "exp" / name).unlink()
    print(f"wrote {4 + len(E)} pages to {HERE}; removed {sorted(stale)}")


if __name__ == "__main__":
    build()

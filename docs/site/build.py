#!/usr/bin/env python3
"""Builds the static HTML overview of the experiments into docs/site/.

    python docs/site/build.py

Standard library only. All numbers are copied from the reports under docs/;
the reports stay the source of truth and every page links to its own.
"""
import html
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = "https://github.com/daganesh/perception-evaluation/blob/main/"

VERDICTS = {
    "baseline": "Baseline",
    "ceiling": "Oracle (upper bound)",
    "diagnostic": "Diagnostic",
    "rejected": "Rejected",
    "inconclusive": "Inconclusive",
    "not-adopted": "Not adopted",
    "running": "In progress",
    "planned": "Planned, on hold",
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


def img(name, caption):
    return (f"<figure><img src='../../evidence/images/{name}' alt='{html.escape(caption)}'>"
            f"<figcaption>{caption}</figcaption></figure>")


# --------------------------------------------------------------------------- experiments
E = []


def exp(slug, title, verdict, group, one_line, body):
    E.append(dict(slug=slug, title=title, verdict=verdict, group=group, one=one_line, body=body))


exp("exploration", "First look at the baseline", "baseline", "1. Understand",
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
    + ul(["Priorities set by the owner: position and yaw first, then the phantom person; run time deferred.",
          "A claim that was tested and found wrong: adding the bottom-edge correction to person boxes "
          "creates a &minus;0.21 m bias instead of helping.",
          "Named failure cases G1&ndash;G10 (for example <code>row_5</code>, a container half hidden "
          "behind a drum, wrong by about 80&deg; for most of the run)."])
    + img("fail_1_container_yaw.png", "Quarter-turn yaw errors on the containers.")
    + "<h2>Sources</h2>" + src([("docs/findings.md", "full findings"),
                                ("docs/research-directions.md", "directions derived from them"),
                                ("docs/evidence/notes.md", "raw evidence notes")]))

exp("variants", "Benchmark: 11 variants of one recording", "baseline", "1. Understand",
    "Re-orderings, speeds, later starts and noise seeds; all still one scene.",
    "<h2>Idea</h2><p>One recording gives one number. To see sensitivity, the recording is replayed as "
    "variants with ground truth rebuilt for each: <code>identity</code>, <code>loop</code>, "
    "<code>speed_1p5</code>, <code>later_start_a</code>, six noise seeds and "
    "<code>no_bottom_bias</code>. Two more (<code>reversed</code>, <code>later_start_b</code>) are held "
    "out and have never been run. Metrics are computed at the 30 official instants and at all images.</p>"
    "<h2>Result (baseline, mean of 11 variants)</h2>"
    + table(["Metric", "Value"], [
        ["Position, official / all images", "0.141 m / 0.120 m"],
        ["Wrong-yaw share (over 45&deg;, all images)", "0.182"],
        ["Extra-person images (sum)", "60"],
        ["Wrong-yaw share across the six noise seeds", "0.132 to 0.359"],
    ])
    + "<h2>What it means</h2>"
    + ul(["The refactored solver in <code>solver/</code> is byte-identical to <code>baseline/solve.py</code> "
          "on every variant.",
          "Three noise seeds understated the spread two- to ten-fold; six were needed.",
          "Removing the detector's bottom shortfall (<code>no_bottom_bias</code>) nearly doubles position "
          "error (0.113 &rarr; 0.223 m): the fixed 5.5% constant is a generalisation risk.",
          "The variants are not independent. One object, <code>row_5</code>, holds more than half of all "
          "wrong-yaw images."])
    + "<h2>Sources</h2>" + src([("docs/variants.md", "variants, validation and limits"),
                                ("docs/experiment-plan.md", "metrics, criteria and gates"),
                                ("experiments/results/it001_baseline_dev11.compare.md", "baseline tables")]))

exp("ceilings", "Oracles c01&ndash;c04: what could better input buy?", "ceiling", "2. Where is the error?",
    "Perfect box edges halve the error. False boxes and missing boxes matter little for accuracy.",
    "<h2>Idea</h2><p>Give the solver impossible help, one kind at a time, to learn which input defect "
    "limits it: remove false boxes (c01), replace every static box by the true silhouette (c02), fill in "
    "missing boxes (c03), all three (c04).</p><h2>Result (8 variants)</h2>"
    + table(["Run", "Position m (official)", "Wrong-yaw share", "Extra-person images"], [
        ["baseline", "0.136", "0.148", "53"],
        ["c01 no false boxes", "0.136", "0.151", "0"],
        ["c02 true edges", "<b>0.060</b>", "<b>0.070</b>", "53"],
        ["c03 missing boxes filled (perfect)", "0.106", "0.079", "53"],
        ["c04 all three", "0.058", "0.047", "0"],
    ])
    + "<h2>What it means</h2>"
    + ul(["Edge quality is the large lever for position and yaw.",
          "The phantom person is caused entirely by false boxes.",
          "Surprises: with perfect edges <code>side_3</code> and <code>side_1</code> get <em>worse</em> in "
          "yaw (another position and size explain the same boxes equally well); removing false boxes "
          "<em>increases</em> misses, because a real track had borrowed evidence from a false box.",
          "c03's gain looked like a case for memory work. The follow-up <a href='c05.html'>c05</a> "
          "showed it was not."])
    + "<h2>Sources</h2>" + src([("docs/phase1-results.md", "sections 1&ndash;3"),
                                ("experiments/results/c02_ceiling_true_edges.compare.md", "c02 tables")]))

exp("c05", "Oracle c05: missing boxes restored with realistic noise", "ceiling", "2. Where is the error?",
    "With detector-like edges, restored boxes keep about 5% of the gain. It was edge quality, not more views.",
    "<h2>Idea</h2><p>c03 filled gaps with <em>perfect</em> boxes. c05 fills the same gaps with the box of "
    "the visible part plus the detector's measured per-edge bias and jitter, to separate "
    "&ldquo;more views&rdquo; from &ldquo;perfect views&rdquo;.</p><h2>Result (8 shared variants)</h2>"
    + table(["Metric", "Baseline", "c03 perfect", "c05 noisy"], [
        ["Position, all images, m", "0.114", "0.085", "0.112"],
        ["Wrong-yaw share", "0.148", "0.079", "0.144"],
        ["Static misses (sum)", "64", "45", "45"],
        ["Static duplicates (sum)", "5", "211", "73"],
    ])
    + "<h2>What it means</h2>"
    + ul(["Work that only adds boxes (memory, coasting, looser association) should not be expected to "
          "improve accuracy here, and would need a guard against duplicates.",
          "A by-product: a per-edge detector noise model and a depth-tested visible box, both reusable "
          "by the <a href='../generator.html'>scene generator</a>."])
    + "<h2>Sources</h2>" + src([("docs/phase2-results.md", "section 2"),
                                ("experiments/results/c05_fill_missing_noisy.compare.md", "tables")]))

exp("yaw-selection", "it011a/b, it012: switch margin and axis prior", "rejected", "3. Yaw",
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
          "Without the axis prior the biggest loser is a <em>rotated</em> container (<code>back_2</code>, "
          "64 &rarr; 700 wrong-yaw images). The prior stays, and layout dependence is a stated limit."])
    + "<h2>Sources</h2>" + src([("docs/phase1-results.md", "section 3"),
                                ("experiments/results/it012_probe_no_axis_prior.compare.md", "it012 tables")]))

exp("fit-cost", "Fit-cost diagnostic: is the right yaw even cheaper?", "diagnostic", "3. Yaw",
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
    "needs new information (occlusion geometry, image evidence), or the remaining errors are "
    "undetermined from the views this path gives.</p>"
    + "<h2>Sources</h2>" + src([("docs/phase1-results.md", "section 4"),
                                ("experiments/results/it000_fit_cost.md", "full output"),
                                ("experiments/fit_cost.py", "tool")]))

exp("phantom-person", "it030, it031: the phantom person", "rejected", "4. Person",
    "Cause confirmed (two false boxes); neither remedy is acceptable.",
    "<h2>Idea</h2><p>it030: report a new person only after three boxes within 0.5 s. it031: do not start "
    "a person track from a box close to the person already tracked.</p><h2>Result (11 variants)</h2>"
    + table(["Run", "Extra-person images", "Real person missing images", "Verdict"], [
        ["baseline", "60", "4", "&ndash;"],
        ["it030 three boxes", "0", "26", "rejected: the real person appears 2&ndash;3 images late"],
        ["it031 suppress near tracked", "60", "4", "inconclusive: output byte-identical"],
    ])
    + "<h2>What it means</h2>"
    + ul(["it031's premise is false here: the phantom's boxes are about 7 m from the real person.",
          "A variant of it030 that keeps the one-confident-box rule was not tried.",
          "With one real person in the scene, the cost of any such rule for two real people cannot be "
          "measured; this needs generated scenes."])
    + "<h2>Sources</h2>" + src([("docs/phase2-results.md", "sections 3&ndash;4"),
                                ("experiments/results/it030_report_person_three_boxes.compare.md", "it030 tables")]))

exp("it020", "it020: down-weight border-cut and small boxes", "inconclusive", "5. Observation model",
    "Official position improves 8 mm, but one object is traded for another and memory gets worse.",
    "<h2>Idea</h2><p>Cut slivers and tiny boxes carry poor edges; give them a larger sigma in the fit.</p>"
    "<h2>Result (11 variants)</h2>"
    + table(["Metric", "it001", "it020"], [
        ["Position, official, m", "0.141", "0.133"],
        ["Position, all images, m", "0.120", "0.121"],
        ["Out-of-view position, m", "0.087", "0.111"],
        ["Wrong-yaw share", "0.182", "0.186"],
        ["Static duplicates / id switches (sum)", "7 / 2", "22 / 8"],
        ["row_5 position, m", "0.259", "0.181"],
        ["row_1 position, m (drum cut at the image bottom)", "0.150", "0.324"],
    ])
    + "<h2>What it means</h2><p>Reading the official in-view number alone would mislead. For an object "
    "that is mostly seen cut, the cut views are most of the evidence. The two factors (border, size) "
    "were not separated.</p>"
    + "<h2>Sources</h2>" + src([("docs/phase2-results.md", "section 5"),
                                ("experiments/results/it020_obs_view_quality.compare.md", "tables")]))

exp("it022", "it022: estimate the bottom shortfall online", "rejected", "5. Observation model",
    "The estimate does not converge: 0.036 to 0.086 on the same detector.",
    "<h2>Idea</h2><p>Replace the fixed 5.5% bottom-edge shortfall by an estimate from box residuals, to "
    "protect against a detector that behaves differently.</p><h2>Result</h2>"
    + table(["Metric", "it001", "it022"], [
        ["Position, 10 ordinary variants, m", "0.133", "0.146"],
        ["Position, <code>no_bottom_bias</code>, m (target &le; 0.15)", "0.223", "0.192"],
        ["Noise seeds worse", "&ndash;", "6 of 6"],
    ])
    + "<h2>What it means</h2><p>The residual is measured against fits that already use the estimate; "
    "range and height absorb it. A follow-up session is testing whether the shortfall is identifiable at "
    "all from a profile over fixed values (see <a href='../index.html#next'>next steps</a>).</p>"
    + "<h2>Sources</h2>" + src([("docs/phase2-results.md", "section 6"),
                                ("experiments/results/it022_obs_online_bottom_shortfall.compare.md", "tables")]))

exp("image-feasibility", "Image evidence as a yaw selector (offline)", "not-adopted", "6. Images and 3D projection",
    "No silhouette, edge or photometric score passes: the two candidate fits look the same in the image.",
    "<h2>Idea</h2><p>Use the camera images, which the baseline ignores, to choose between the "
    "&ldquo;keep&rdquo; and &ldquo;quarter-turn&rdquo; fits: segment the object (GrabCut) and score each "
    "candidate's projected prism against the mask, the image edges, or colour consistency across views. "
    "A score passes if it picks the right candidate on at least 60% of wrong cases and the wrong one on "
    "at most 5% of right cases.</p><h2>Result (<code>identity</code>)</h2>"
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
          "<b>Yaw by range</b> (assumed tolerances): near 93%, mid 88%, far 77% within tolerance. Most "
          "wrong yaw is far away."])
    + "<h2>What it means</h2><p>Refitted position and size absorb a quarter turn, so candidates differ by "
    "0.03 to 2 px along the outline. The one promising variant needed no image at all (C1) and became "
    "<a href='it060.html'>it060</a>.</p>"
    + img("imgfeas_candidates.png", "Right and quarter-turned candidates project to almost the same silhouette.")
    + "<h2>Sources</h2>" + src([("docs/image-feasibility.md", "full study"),
                                ("experiments/results/image_feasibility_selectors.md", "per-object tables"),
                                ("experiments/image_feasibility/", "code")]))

exp("it060", "it060: predicted occlusion in the box fit", "rejected", "6. Images and 3D projection",
    "The best accuracy gain so far, concentrated on one object; rejected on run time.",
    "<h2>Idea</h2><p>Project the world model's own nearer objects (and the person as a cylinder) into "
    "the image. Where one of them moves a box edge, compare that edge with the predicted <em>visible</em> "
    "box instead of treating it as one-sided.</p><h2>Result (11 variants)</h2>"
    + table(["Metric", "it001", "it060", "Threshold"], [
        ["Wrong-yaw share", "0.182", "0.164", "&minus;0.03: missed"],
        ["Position, all images, m", "0.1204", "0.1155", "&minus;5 mm: missed by 0.1 mm"],
        ["row_5 wrong-yaw images", "1535", "<b>999</b>", ""],
        ["row_5 position, m", "0.259", "0.222", ""],
        ["side_3 wrong-yaw images", "342", "459", "regression"],
        ["Median step time, 6 jobs / 1 job", "563 / 331 ms", "1171 / 744 ms", "+500 ms: fired with 6 jobs only"],
    ])
    + "<h2>What it means</h2>"
    + ul(["The only rejection rule that fired was run time, and it flips with machine load.",
          "The gain is far away (far-band yaw 74% &rarr; 80%); the mid band got slightly worse.",
          "<code>side_3</code> and <code>row_6</code>, both behind the person, get worse. The person's "
          "coasting position is used as an occluder however old it is. A follow-up session is isolating "
          "this (see <a href='../index.html#next'>next steps</a>)."])
    + "<h2>Sources</h2>" + src([("docs/it060-results.md", "full report"),
                                ("experiments/results/it060_obs_predicted_occlusion.compare.md", "tables"),
                                ("solver/worldmodel/occlusion.py", "implementation")]))

exp("mask-fit", "Mask-overlap pose fitting (offline)", "not-adopted", "6. Images and 3D projection",
    "First image-based gain that repeats on all three variants (yaw), but position falls short and it is 10x slower.",
    "<h2>Idea</h2><p>Add a term to the fit: overlap between the projected prism and a segmentation mask, "
    "over up to 8 well-spread views, with predicted occluders removed. The segmentation is seeded from "
    "the model's own previous estimate.</p><h2>Result (problem objects pooled)</h2>"
    + table(["Variant", "Wrong-yaw images", "Position m", "Needed"], [
        ["identity", "158 &rarr; 92", "0.101 &rarr; 0.088", "&minus;2 cm"],
        ["noise_s0", "267 &rarr; 160", "0.104 &rarr; 0.097", "&minus;2 cm"],
        ["later_start_a", "154 &rarr; 135", "0.100 &rarr; 0.088", "&minus;2 cm"],
    ])
    + "<h2>What it means</h2>"
    + ul(["The overlap term and the projected segmentation start matter; the confidence-driven "
          "exploration showed no effect.",
          "<code>back_3</code> (a square pallet, always far) gets 10 cm worse: its size is set early "
          "near the class prior and held.",
          "The mask often prefers a wrong prism to the true one: loaded pallets do not fill their boxes, "
          "or GrabCut is biased.",
          "About 2 s per fit against the baseline's 0.5 s per step."])
    + img("maskfit_fits.png", "Largest gains (left) and losses (right) per problem object.")
    + "<h2>Sources</h2>" + src([("docs/mask-overlap-fit.md", "full report"),
                                ("experiments/results/mask_fit_objects.md", "per-object tables"),
                                ("experiments/mask_fit/", "code")]))

# --------------------------------------------------------------------------- page shell
CSS = """
:root{--bg:#fbfaf7;--fg:#1c1b19;--muted:#6b6862;--line:#e2ded6;--card:#fff;--accent:#1f5fa8;
--c-baseline:#5b6470;--c-ceiling:#7a5ea8;--c-diagnostic:#1f5fa8;--c-rejected:#b3402f;
--c-inconclusive:#a06a00;--c-not-adopted:#a06a00;--c-running:#1d7a4c;--c-planned:#5b6470;--c-tool:#1f5fa8}
@media (prefers-color-scheme:dark){:root{--bg:#161614;--fg:#eceae4;--muted:#a09c94;--line:#34322e;
--card:#1e1e1b;--accent:#7fb2ee;--c-baseline:#9aa3ae;--c-ceiling:#b9a2e0;--c-diagnostic:#7fb2ee;
--c-rejected:#ee8a79;--c-inconclusive:#e0b25a;--c-not-adopted:#e0b25a;--c-running:#6fcf9a;
--c-planned:#9aa3ae;--c-tool:#7fb2ee}}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--fg);font:16px/1.55 system-ui,-apple-system,"Segoe UI",sans-serif}
main{max-width:920px;margin:0 auto;padding:28px 20px 64px}
nav{font-size:14px;margin-bottom:18px;color:var(--muted)}
a{color:var(--accent)}
h1{font-size:30px;line-height:1.2;margin:.2em 0 .3em;text-wrap:balance}
h2{font-size:20px;margin:1.8em 0 .5em}
h3{font-size:16px;margin:1.4em 0 .3em;color:var(--muted);text-transform:uppercase;letter-spacing:.04em}
.lead{font-size:18px;color:var(--muted);max-width:62ch}
code{font:13px ui-monospace,Menlo,Consolas,monospace;background:var(--line);padding:1px 4px;border-radius:3px}
.scroll{overflow-x:auto}
table{border-collapse:collapse;width:100%;margin:.6em 0 1em;font-size:14.5px}
th,td{text-align:left;padding:7px 10px;border-bottom:1px solid var(--line);vertical-align:top}
th{font-weight:600;color:var(--muted);font-size:13px}
td{font-variant-numeric:tabular-nums}
.chip{display:inline-block;font-size:12px;font-weight:600;padding:1px 8px;border-radius:10px;
border:1px solid currentColor;white-space:nowrap}
""" + "".join(f".chip.{k}{{color:var(--c-{k})}}" for k in VERDICTS) + """
.cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(190px,1fr));gap:12px;margin:1em 0}
.card{background:var(--card);border:1px solid var(--line);border-radius:8px;padding:12px 14px}
.card b{display:block;font-size:24px;font-variant-numeric:tabular-nums}
.card span{font-size:13px;color:var(--muted)}
figure{margin:1.2em 0}img{max-width:100%;border:1px solid var(--line);border-radius:6px}
figcaption{font-size:13px;color:var(--muted)}
li{margin:.25em 0}
footer{margin-top:48px;font-size:13px;color:var(--muted);border-top:1px solid var(--line);padding-top:12px}
"""


def page(path, title, body, depth):
    up = "../" * depth
    crumb = "" if depth == 0 and path.name == "index.html" else f"<nav><a href='{up}index.html'>&larr; Overview</a></nav>"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        "<!DOCTYPE html>\n<html lang='en'><head><meta charset='utf-8'>"
        "<meta name='viewport' content='width=device-width,initial-scale=1'>"
        f"<title>{html.unescape(title)}</title><link rel='stylesheet' href='{up}style.css'></head>"
        f"<body><main>{crumb}{body}"
        "<footer>Generated by <code>docs/site/build.py</code>. Numbers are copied from the reports under "
        "<code>docs/</code>, which remain the source of truth. State: 5 December 2026.</footer>"
        "</main></body></html>\n")


def build():
    (HERE / "style.css").write_text(CSS)
    for i, e in enumerate(E):
        prev_ = f"<a href='{E[i-1]['slug']}.html'>&larr; {E[i-1]['title']}</a>" if i else ""
        next_ = f"<a href='{E[i+1]['slug']}.html'>{E[i+1]['title']} &rarr;</a>" if i + 1 < len(E) else ""
        body = (f"<h1>{e['title']}</h1><p>{chip(e['verdict'])}</p><p class='lead'>{e['one']}</p>{e['body']}"
                f"<p style='display:flex;justify-content:space-between;gap:16px;margin-top:2.5em'>"
                f"<span>{prev_}</span><span>{next_}</span></p>")
        page(HERE / "exp" / f"{e['slug']}.html", e["title"], body, 1)

    rows, group = [], None
    for e in E:
        if e["group"] != group:
            group = e["group"]
            rows.append([f"<b>{group}</b>", "", ""])
        rows.append([f"<a href='exp/{e['slug']}.html'>{e['title']}</a>", chip(e["verdict"]), e["one"]])

    index = (
        "<h1>A causal single-camera world model: what was tested and what it showed</h1>"
        "<p class='lead'>A robot drives through a simulated warehouse with one camera. The world model "
        "turns noisy 2D detections and robot poses into object positions in the robot frame, and "
        "remembers objects that leave the view. This page summarises eight sessions of evaluating the "
        "supplied baseline and trying to improve it.</p>"
        "<div class='cards'>"
        "<div class='card'><b>0</b><span>solver changes accepted so far; settings are still the baseline's</span></div>"
        "<div class='card'><b>0.141 m</b><span>baseline position error, mean of 11 variants (official instants)</span></div>"
        "<div class='card'><b>18%</b><span>of yaw estimates wrong by more than 45&deg; (all images)</span></div>"
        "<div class='card'><b>0.5 s</b><span>per step on a 10 Hz camera: 4&ndash;5x slower than real time</span></div>"
        "</div>"
        "<h2>The ideas that were tested</h2>"
        "<p>Each idea was written down with its hypothesis and pass/fail thresholds before it was run. "
        "Follow a link for the idea, the numbers and the sources.</p>"
        + table(["Experiment", "Outcome", "In one line"], rows) +
        "<h2>Final results</h2>"
        + ul([
            "<b>Detection and memory were already near perfect</b> (255 of 256 found, no identity switch). "
            "The room for improvement is in position, yaw, the phantom person and run time.",
            "<b>Wrong yaw is what the data prefer.</b> On 90% of wrong-yaw images the wrong quarter turn has "
            "the lower cost; position and size absorb the turn. Tuning the selection, more hypotheses and "
            "image scores all failed for this one reason.",
            "<b>Only edge quality moves accuracy.</b> Perfect edges cut position error from 0.136 to 0.060 m. "
            "Restoring missing boxes with realistic noise keeps about 5% of the perfect-fill gain.",
            "<b>Two 3D-projection ideas produced a real signal.</b> Predicted occlusion (it060) cut the worst "
            "object's wrong-yaw images from 1535 to 999; the mask-overlap fit improved yaw on all three "
            "variants. Both were stopped mainly by processing time and by thresholds finer than the noise.",
            "<b>The fixed 5.5% bottom-edge constant is the main generalisation risk.</b> Without the "
            "shortfall in the detections, position error doubles. Estimating it online failed.",
            "<b>One scene limits every conclusion.</b> The 11 variants replay the same recording; one "
            "container behind one drum carries more than half of the yaw errors.",
        ])
        + table(["Run (11 variants unless noted)", "Position m, official", "Position m, all images", "Wrong-yaw share", "Decision"], [
            ["it001 baseline", "0.141", "0.120", "0.182", "reference"],
            ["it020 view-quality weights", "0.133", "0.121", "0.186", "inconclusive"],
            ["it022 online shortfall", "0.150", "0.127", "0.185", "rejected"],
            ["it060 predicted occlusion", "0.137", "0.115", "0.164", "rejected on run time"],
            ["c02 true edges (oracle, 8 variants; baseline 0.136 / 0.114 / 0.148)", "0.060", "0.044", "0.070", "upper bound"],
        ]) +
        "<h2 id='next'>Next steps</h2>"
        + table(["Work", "State", "What it does"], [
            ["Real-time mode (<code>--rt</code>)", chip("running"),
             "Per-frame thresholds choose between skipping the refit, refitting from the previous estimate, "
             "and the full multi-start, using what the runs showed: the previous estimate wins 99% of fits "
             "on older tracks, and extra starts are 64% of optimizer runs."],
            ["Person as occluder", chip("running"),
             "Follow-up to it060: the person occludes only while its stated uncertainty is at most 1 m, as a "
             "body column without arms, also when partly visible. Ablations isolate the person's effect on "
             "<code>side_3</code> and <code>row_6</code>."],
            ["Shortfall identifiability", chip("running"),
             "A profile of total fit cost over fixed shortfall values, to decide whether the constant can be "
             "estimated at all before another attempt."],
            ["Acceptance statistics", chip("running"),
             "Paired per-variant tests and guardrail tolerances taken from the seed spread; run time counts "
             "only when real-time mode is on. Earlier iterations are re-judged, labelled as such."],
            ["<a href='generator.html'>Synthetic scene generator</a>", chip("planned"),
             "New layouts, paths and people, to turn one scene into a population."],
            ["Submission package", chip("planned"), "README, report and <code>submission_a.jsonl</code>, once the above settle."],
        ]) +
        "<h2>Tools</h2>"
        + table(["Tool", "", "Purpose"], [
            ["<a href='viewer.html'>Debug viewer</a>", chip("tool"),
             "Local web app: video with overlays, top-down map and a per-frame table against ground truth."],
            ["Experiment framework", chip("tool"),
             "<code>experiments/run_iteration.py</code> and <code>compare.py</code>: pre-declared definitions, "
             "11 variants, per-object tables, guardrails."],
            ["Variant and oracle builder", chip("tool"),
             "<code>benchmark/</code>: rebuilds inputs and ground truth for each variant and ceiling."],
        ]))
    page(HERE / "index.html", "World model: experiments overview", index, 0)

    viewer = (
        "<h1>The debug viewer</h1><p>" + chip("tool") + "</p>"
        "<p class='lead'>A local web app for looking at a world model against ground truth, frame by frame. "
        "It answers &ldquo;what did the model believe at this instant, and why was it scored that way?&rdquo; "
        "without writing a script.</p>"
        "<h2>Run it</h2><p><code>python viewer/server.py --inputs . --outputs &lt;dir&gt;</code>, then open "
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
              "Several runs can be shown side by side, one colour each, which makes it the natural place to "
              "compare the default and <code>--rt</code> outputs once that mode exists."])
        + "<h2>Sources</h2>" + src([("viewer/README.md", "usage"), ("docs/debug-viewer/plan.md", "design"),
                                    ("viewer/tests/test_viewer.py", "tests")]))
    page(HERE / "viewer.html", "Debug viewer", viewer, 0)

    gen = (
        "<h1>Plan: a synthetic 3D scene generator</h1><p>" + chip("planned") + "</p>"
        "<p class='lead'>Every conclusion so far rests on one scene. The generator would produce new "
        "warehouses, paths and people in the kit's own input format, with exact ground truth. It is "
        "deliberately on hold: it may become a long task, and the current follow-ups come first.</p>"
        "<h2>Why it is needed</h2>"
        + table(["Open question", "What generated scenes must contain"], [
            ["Are yaw errors behind occluders typical, or is it one container?",
             "Many containers behind occluders with random relative pose, occluder size and approach path"],
            ["Is &ldquo;edges, not views&rdquo; general?",
             "Occlusion from a depth buffer; detector noise as separate switches (bias, jitter, correlated, heavy-tailed)"],
            ["Near-square pallets", "Varied aspect ratios and sizes, random yaw, paths with and without an oblique view"],
            ["Is the axis prior safe?", "Floor plans with objects at arbitrary yaw"],
            ["Cost of any phantom-person rule", "Two or more real people, close pairs, recurring false person boxes"],
            ["Can the bottom shortfall be estimated?", "Detectors with known, different shortfalls and enough range variety"],
            ["Does a change hold on unseen recordings?", "Scenes that share nothing with <code>session_a</code>"],
        ])
        + "<h2>Proposed stages</h2>"
        + table(["Stage", "Content", "Status"], [
            ["1. Boxes only", "Floor plan of prisms and cylinders, a robot path, walking people; a depth buffer "
                              "decides the visible part of each object; 2D boxes come from that. Output: "
                              "<code>calibration.json</code>, <code>robot_poses.jsonl</code>, "
                              "<code>detections.jsonl</code>, evaluation timestamps, ground truth.", "planned"],
            ["2. Detector model", "Per-edge bias and jitter, misses, false and duplicate boxes, the bottom "
                                  "shortfall. A first version exists from the c05 oracle "
                                  "(<code>benchmark/detector_noise.py</code>), fitted on <code>session_a</code>.",
             "partly built"],
            ["3. Validation", "Regenerate <code>session_a</code>'s layout and compare box statistics and "
                              "baseline scores with the real recording before trusting any new scene.", "planned"],
            ["4. Rendered images", "Only if image-based fitting is pursued (the mask-overlap fit needs pixels). "
                                   "Simple shaded prisms would be optimistic; loaded pallets that do not fill "
                                   "their boxes should be modelled.", "open"],
        ])
        + "<h2>Risks</h2>"
        + ul(["A generator built from the solver's own assumptions (prisms, flat floor, pinhole) cannot expose "
              "errors in those assumptions.",
              "A noise model fitted on the one real recording carries that recording's detector into every scene.",
              "Scope: stage 1 to 3 is the useful minimum; stage 4 is where it becomes long."])
        + "<h2>Sources</h2>" + src([("docs/experiment-plan.md", "section 6: when generated scenes are needed"),
                                    ("docs/phase1-results.md", "section 7"), ("docs/phase2-results.md", "section 9"),
                                    ("benchmark/detector_noise.py", "existing noise model")]))
    page(HERE / "generator.html", "Scene generator plan", gen, 0)
    print(f"wrote {3 + len(E)} pages to {HERE}")


if __name__ == "__main__":
    build()

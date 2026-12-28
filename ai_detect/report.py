"""Report export helpers for ai_detect."""
import json
import csv
import io
import html


def _cell(value):
    """Stop a spreadsheet treating scanned text as a formula."""
    if isinstance(value, str) and value[:1] in ("=", "+", "-", "@"):
        return "'" + value
    return value


def to_json(report) -> str:
    """Serialize the report dict to JSON text."""
    return json.dumps(report, indent=2, ensure_ascii=False)


def to_csv(report) -> str:
    """One CSV row per sentence."""
    models = report.get("models", [])
    buf = io.StringIO()
    writer = csv.writer(buf, lineterminator="\n")
    header = ["index", "kind", "label", "ai_prob", "calibrated_prob", "agreement"]
    header += ["score_" + m for m in models]
    header += ["perplexity", "patterns", "matches", "sentence"]
    writer.writerow(header)
    for s in report.get("sentences", []):
        row = [s.get("index", ""), s.get("kind", ""), s.get("label", ""),
               s.get("ai_prob", ""), s.get("calibrated_prob", ""), s.get("agreement", "")]
        scores = s.get("scores", {})
        row += [scores.get(m, "") for m in models]
        row += ["", "; ".join(d.get("pattern", "") for d in s.get("diagnostics", [])),
                "; ".join(d.get("match", "") for d in s.get("diagnostics", [])),
                s.get("sentence", "")]
        writer.writerow([_cell(v) for v in row])
    return buf.getvalue()


def batch_to_csv(rows) -> str:
    """One CSV row per batch dict."""
    keys = ["label", "verdict", "confidence", "calibrated_document_pct", "document_ai_pct",
            "sentence_ai_pct", "raw_scale",
            "words", "flagged", "tells", "scan_id", "error"]
    buf = io.StringIO()
    writer = csv.writer(buf, lineterminator="\n")
    writer.writerow(keys)
    for r in rows:
        writer.writerow([_cell("" if r.get(k) is None else r.get(k)) for k in keys])
    return buf.getvalue()


def _heat(prob):
    if prob < 0.2:
        return 0
    if prob < 0.4:
        return 1
    if prob < 0.6:
        return 2
    if prob < 0.8:
        return 3
    return 4


def to_html(report) -> str:
    """Self-contained HTML5 report page."""
    src = report.get("source", {})
    title = html.escape(str(src.get("title") or src.get("label") or ""))
    models = report.get("models", [])
    model_str = ", ".join(html.escape(m) for m in models)
    created = report.get("created", "")
    words = report.get("words", "")
    assessment = report.get("assessment", {})
    from .analyze import headline  # analyze loads the detectors, so not at import time
    label = html.escape(str(headline(assessment)))
    # The figure the verdict is read from, as on the dashboard's result page.
    raw_pct = report.get("document_ai_pct", "")
    doc_pct = assessment.get("ai_pct", raw_pct)
    conf = html.escape(str(assessment.get("confidence", "")))
    notes = assessment.get("notes", [])
    bd = assessment.get("breakdown", {})
    ai_w = bd.get("ai", 0)
    unc_w = bd.get("uncertain", 0)
    hum_w = bd.get("human", 0)
    mi = report.get("model_info", {})
    pm = report.get("per_model")
    sents = report.get("sentences", [])
    tells = report.get("tells", {})
    perplexity = report.get("perplexity")
    op = report.get("operating_point")

    # docs/DESIGN.md, sections 2, 4 and 10. The page is one file with nothing to
    # fetch, so the Houtini typefaces are used if installed.
    css = (
        ":root{--canvas:#fafafa;--surface:#fff;--text:#18181b;--body:#3f3f46;--muted:#5b5b66;--line:#e4e4e7;"
        "--h1:#fdf3d9;--h2:#fbdda6;--h3:#f7bfa0;--h4:#ee9c97;--hl:#8a3b22;--ai:#d2451e;--mid:#b77a0b;--human:#8e8e99}"
        "@media(prefers-color-scheme:dark){:root{--canvas:#09090b;--surface:#141417;--text:#fafafa;--body:#c9c9d1;--muted:#a1a1ac;--line:#27272a;"
        "--h1:#29241a;--h2:#453413;--h3:#5c321d;--h4:#702b2b;--hl:#f0a58c;--ai:#f0704a;--mid:#d9a03a;--human:#7c7c87}}"
        "body{background:var(--canvas);color:var(--body);font:400 14px/21px 'Schibsted Grotesk',system-ui,sans-serif;max-width:860px;margin:0 auto;padding:32px 24px}"
        "header{margin-bottom:24px}header small,.meta,.note,.legend,footer{color:var(--muted);font-size:13px;line-height:18px}"
        "h1{margin:4px 0 8px;font-size:20px;line-height:28px;color:var(--text)}b{color:var(--text);font-weight:600}"
        ".verdict{background:var(--surface);border:1px solid var(--line);border-radius:10px;padding:20px;margin:0 0 24px}"
        ".verdict h2{margin:0 0 8px;font-size:28px;line-height:34px;font-weight:600;color:var(--text)}"
        ".verdict .row{margin:4px 0}.verdict p{margin:4px 0}"
        ".bar{display:flex;gap:2px;height:8px;border-radius:4px;overflow:hidden;margin:16px 0 8px}.bar span{display:block;height:100%}"
        ".ai{background:var(--ai)}.mid{background:var(--mid)}.human{background:var(--human)}"
        ".legend i{display:inline-block;width:8px;height:8px;border-radius:2px;margin:0 6px 0 0}.legend span{margin-right:14px}"
        "section{margin:0 0 28px}section h2{font-size:17px;line-height:24px;font-weight:600;color:var(--text);margin:0 0 12px}"
        "table{width:100%;border-collapse:collapse;text-align:left}"
        "th,td{border-bottom:1px solid var(--line);padding:9px 10px;vertical-align:top}"
        "th{color:var(--muted);font-weight:500;font-size:13px}"
        ".num{font-family:'JetBrains Mono',ui-monospace,monospace;font-variant-numeric:tabular-nums}"
        ".text p:not(.note){font:400 17px/30px Newsreader,Georgia,serif;color:var(--text);margin:0 0 16px;max-width:70ch}"
        "h3{font-size:17px;line-height:24px;margin:24px 0 8px;color:var(--text)}"
        ".s{padding:1px 0;border-radius:2px}"
        ".s2{background:var(--h2);border-bottom:1px dotted var(--hl)}"
        ".s3{background:var(--h3);border-bottom:1px dashed var(--hl)}"
        ".s4{background:var(--h4);border-bottom:2px solid var(--hl)}"
        ".key span{color:var(--text);padding:1px 6px;margin-right:10px}"
        ".skip{color:var(--muted)}"
        "ul{margin:4px 0 12px;padding-left:20px}li{margin:2px 0}"
        ".note{margin:0 0 12px}"
        "footer{margin-top:32px;padding-top:14px;border-top:1px solid var(--line)}"
        "@media print{body{max-width:none;padding:0}*{print-color-adjust:exact;-webkit-print-color-adjust:exact}}"
    )

    out = []
    out.append("<!DOCTYPE html>")
    out.append('<html lang="en">')
    out.append("<head>")
    out.append('<meta charset="utf-8">')
    out.append('<meta name="viewport" content="width=device-width, initial-scale=1">')
    out.append("<title>AI Detect report</title>")
    out.append("<style>" + css + "</style>")
    out.append("</head>")
    out.append("<body>")

    out.append("<header>")
    out.append('<small>Houtini AI Detect report</small>')
    out.append("<h1>" + title + "</h1>")
    out.append('<div class="meta">Created: ' + html.escape(str(created)) + "</div>")
    out.append('<div class="meta">Models: <span>' + model_str + "</span></div>")
    out.append('<div class="meta">Words: <span>' + html.escape(str(words)) + "</span></div>")
    out.append("</header>")

    out.append('<div class="verdict">')
    out.append("<h2>" + label + "</h2>")
    out.append('<div class="row">Document score: <b>' + html.escape(str(doc_pct)) + "% AI</b>, for the whole text</div>")
    if len(models) == 1:
        out.append('<div class="row">Document score, raw (the probability the model itself '
                   "gave, before calibration): <b>" + html.escape(str(raw_pct)) + "%</b></div>")
    out.append('<div class="row">Confidence: <b>' + conf + "</b></div>")
    for n in notes:
        out.append("<p>" + html.escape(str(n)) + "</p>")
    out.append('<div class="bar">')
    out.append('<span style="width:' + str(ai_w) + '%" class="ai"></span>')
    out.append('<span style="width:' + str(unc_w) + '%" class="mid"></span>')
    out.append('<span style="width:' + str(hum_w) + '%" class="human"></span>')
    out.append("</div>")
    out.append('<div class="legend">How the words read: '
               f'<span><i class="ai"></i>{ai_w}% like AI</span><span><i class="mid"></i>{unc_w}% uncertain</span>'
               f'<span><i class="human"></i>{hum_w}% like a person</span></div>')
    out.append("</div>")

    out.append("<section>")
    out.append("<h2>Models</h2>")
    out.append("<table>")
    cols = ["Model", "Licence", "RAID rank"]
    if pm is not None:
        # Each model's own document probability, before calibration: say so in the heading.
        cols += ["Doc score (raw)", "Flagged"]
    out.append("<tr>" + "".join("<th>" + html.escape(c) + "</th>" for c in cols) + "</tr>")
    for mid in models:
        info = mi.get(mid, {})
        raid = info.get("raid")
        if raid:
            rank_text = str(raid.get("rank", "")) + " of " + str(raid.get("of", "")) + " (" + str(raid.get("read", "")) + ")"
        else:
            rank_text = "not ranked"
        cells = [mid, info.get("licence", ""), rank_text]
        if pm is not None:
            pm_row = pm.get(mid, {})
            cells.append(str(pm_row.get("document_ai_pct", "")))
            cells.append(str(pm_row.get("flagged_sentences", "")))
        tds = []
        for i, c in enumerate(cells):
            if i in (3, 4):
                tds.append('<td class="num">' + html.escape(str(c)) + "</td>")
            else:
                tds.append("<td>" + html.escape(str(c)) + "</td>")
        out.append("<tr>" + "".join(tds) + "</tr>")
    out.append("</table>")
    out.append("</section>")

    out.append("<section class=\"text\">")
    out.append("<h2>Text</h2>")
    out.append('<p class="note key">How machine-written a sentence reads: <span class="s2">40 to 59%</span>'
               '<span class="s3">60 to 79%</span><span class="s4">80% or more</span></p>')
    prev_block = None
    open_p = False
    for s in sents:
        kind = s.get("kind")
        block = s.get("block")
        text = html.escape(str(s.get("sentence", "")))
        if kind == "heading":
            if open_p:
                out.append("</p>")
                open_p = False
            out.append("<h3>" + text + "</h3>")
            prev_block = None
            continue
        prob = s.get("calibrated_prob", s.get("ai_prob", 0)) or 0
        if s.get("label") == "Skipped":
            cls = "skip"
            pct = 0
        else:
            cls = "s" + str(_heat(float(prob)))
            pct = int(round(float(prob) * 100))
        title_attr = str(pct) + "% (calibrated)"
        span = '<span class="s ' + cls + '" title="' + title_attr + '">' + text + "</span>"
        if open_p and block == prev_block:
            out.append(" ")
            out.append(span)
        else:
            if open_p:
                out.append("</p>")
            out.append("<p>")
            out.append(span)
            open_p = True
        prev_block = block
    if open_p:
        out.append("</p>")
    out.append("</section>")

    out.append("<section>")
    out.append("<h2>Flagged sentences</h2>")
    flagged_any = False
    for s in sents:
        prob = s.get("calibrated_prob", s.get("ai_prob", 0)) or 0
        if float(prob) < 0.5:
            continue
        flagged_any = True
        out.append("<div>")
        out.append("<p>" + html.escape(str(s.get("sentence", ""))) + ": <b class='num'>" + str(int(round(float(prob) * 100))) + "%</b></p>")
        why = s.get("why", [])
        if why:
            out.append("<ul>")
            for w in why:
                out.append("<li>" + html.escape(str(w)) + "</li>")
            out.append("</ul>")
        out.append("</div>")
    if not flagged_any:
        out.append("<p>No sentence is over the flagging threshold.</p>")
    out.append("</section>")

    out.append("<section>")
    out.append("<h2>Structure and style</h2>")
    note = tells.get("note")
    if note:
        out.append('<p class="note">' + html.escape(str(note)) + "</p>")
    rows = list(tells.get("structure", [])) + list(tells.get("visual", []))
    if not rows:
        out.append("<p>No structure or style tells detected.</p>")
    else:
        out.append("<table>")
        out.append("<tr><th>Label</th><th>Severity</th><th>Example</th><th>Detail</th></tr>")
        for r in rows:
            out.append("<tr>")
            out.append("<td>" + html.escape(str(r.get("label", ""))) + "</td>")
            out.append("<td>" + html.escape(str(r.get("severity", ""))) + "</td>")
            out.append("<td>" + html.escape(str(r.get("example", ""))) + "</td>")
            out.append("<td>" + html.escape(str(r.get("detail", ""))) + "</td>")
            out.append("</tr>")
        out.append("</table>")
    out.append("</section>")

    if perplexity:
        out.append("<section>")
        out.append("<h2>Perplexity</h2>")
        # Keys as ai_detect/perplexity.py returns them.
        for row_label, key in (("Document perplexity", "document"),
                               ("Mean sentence perplexity", "mean"),
                               ("Burstiness", "burstiness"),
                               ("Burstiness (coefficient of variation)", "burstiness_cv")):
            value = perplexity.get(key)
            shown = "not available" if value is None else str(value)
            out.append('<div class="row">' + row_label + ': <b class="num">' + html.escape(shown) + "</b></div>")
        if perplexity.get("note"):
            out.append('<p class="note">' + html.escape(str(perplexity.get("note"))) + "</p>")
        out.append("</section>")

    out.append("<footer>")
    out.append("<p>Generated locally by ai-detect. A detector score is evidence, not proof.</p>")
    if op and op.get("note"):
        out.append("<p>" + html.escape(str(op.get("note"))) + "</p>")
    out.append("</footer>")

    out.append("</body>")
    out.append("</html>")
    return "\n".join(out)

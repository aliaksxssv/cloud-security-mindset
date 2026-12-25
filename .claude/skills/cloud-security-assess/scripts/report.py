"""Builds the assessment report: one HTML file, no external requests, light and dark theme."""
import math
import textwrap
from html import escape

from assess import LAYERS, LEVELS, MAX_P0, PRIORITIES, domain_score, domains, roadmap

# Every fixed text on the page. An assessment can translate any of them with a "labels" object.
LABELS = {
    'title': 'Security maturity report', 'demo': 'Example with invented data',
    'summary': '{scored} of {total} measures are assessed. {gaps} are below the target, {p0} of them need action first.',
    'summary_clear': '{scored} of {total} measures are assessed, and all of them are at the target level.',
    'start': 'Start with', 'radar': 'Maturity by domain', 'initial': 'Initial', 'present': 'Present', 'desired': 'Desired',
    'domain': 'Domain', 'not_assessed': 'not assessed',
    'scale': '0 No adoption, 1 Low, 2 Medium, 3 High. Averages are weighted by impact and effort, as on ThinkCNAP.',
    'layers': 'Gaps by layer', 'layers_note': 'Each layer relies on the one around it.', 'assessed': '{n} of {total} assessed',
    'cloud': 'Cloud', 'cluster': 'Cluster', 'container': 'Container', 'code': 'Code',
    'risks': 'Risks to close first', 'risks_note': 'High impact and nothing in place today.',
    'no_risks': 'No high-impact measure is completely missing.', 'evidence': 'Based on',
    'roadmap': 'Roadmap', 'P0': 'Within 30 days', 'P1': 'Within 3 months', 'P2': 'Later',
    'P0_note': f'High impact, nothing in place. {MAX_P0} at most.', 'P1_note': 'Other high-impact gaps.',
    'P2_note': 'Medium and low impact.', 'empty': 'Nothing here.',
    'measure': 'What to do', 'level': 'Level', 'effort': 'Effort', 'layer': 'Layer', 'low': 'low', 'medium': 'medium', 'high': 'high',
    'open': 'Not assessed yet', 'open_note': 'These measures are unknown, which does not mean they are fine.',
    'open_none': 'Every applicable measure is assessed.', 'na': '{n} measures are marked as not applicable.',
    'footer': 'Framework: ThinkCNAP, aligned with the AWS Well-Architected Security Pillar and the 4C model. '
              'This report describes security weaknesses. Share it only with people who need it.',
}

CSS = '''
/* Layout: summary, then radar beside nested 4C layers, then one reading column of risks and a dated roadmap. */
:root {
  --bg: #F3F6F9; --surface: #FFFFFF; --ink: #16222F; --muted: #55657A; --line: #D5DEE8; --accent: #1F78BE;
  --initial: #1F78BE; --present: #D6336C; --desired: #A87900; --p0: #B42318; --p0-bg: #FDECEA; --layer: 31 120 190;
  --body: "Avenir Next", "Segoe UI Variable Text", "Segoe UI", system-ui, sans-serif;
  --mono: ui-monospace, "SF Mono", "Cascadia Mono", Consolas, monospace;
  color-scheme: light;
}
@media (prefers-color-scheme: dark) { :root:not([data-theme="light"]) {
  --bg: #111A25; --surface: #1B2736; --ink: #E6ECF3; --muted: #A0AFC1; --line: #32435A; --accent: #6DB6E3;
  --initial: #2F8FD6; --present: #F0527A; --desired: #B98A12; --p0: #FF9A8F; --p0-bg: #43232A; --layer: 91 168 208;
  color-scheme: dark; } }
:root[data-theme="dark"] {
  --bg: #111A25; --surface: #1B2736; --ink: #E6ECF3; --muted: #A0AFC1; --line: #32435A; --accent: #6DB6E3;
  --initial: #2F8FD6; --present: #F0527A; --desired: #B98A12; --p0: #FF9A8F; --p0-bg: #43232A; --layer: 91 168 208;
  color-scheme: dark; }
* { box-sizing: border-box; }
body { margin: 0; background: var(--bg); color: var(--ink); font: 16px/1.55 var(--body); }
main { max-width: 1120px; margin: 0 auto; padding: 40px 20px 56px; display: grid; grid-template-columns: minmax(0, 1fr); gap: 48px; }
h1, h2, h3, p { margin: 0; }
h1 { font-size: 2.1rem; line-height: 1.15; font-weight: 650; letter-spacing: -.015em; text-wrap: balance; }
h2 { font-size: 1.3rem; line-height: 1.3; font-weight: 650; text-wrap: balance; }
h3 { font-size: 1rem; line-height: 1.4; font-weight: 650; }
.muted, .note { color: var(--muted); }
.note { font-size: .9rem; margin-top: 4px; max-width: 65ch; }
header { display: grid; gap: 14px; }
.meta { display: flex; flex-wrap: wrap; gap: 4px 18px; color: var(--muted); font-size: .95rem; }
.demo { color: var(--ink); font-weight: 600; }
.lead { font-size: 1.15rem; max-width: 62ch; }
.first { border-left: 4px solid var(--p0); padding: 2px 0 2px 16px; max-width: 75ch; }
.first ol { margin: 4px 0 0; padding-left: 1.3em; }
.overview { display: grid; grid-template-columns: minmax(0, 1.25fr) minmax(0, 1fr); gap: 20px; align-items: stretch; }
.wide { grid-column: 1 / -1; }
.wide .scroll { margin-top: 0; }
.wide .note { margin-top: 12px; max-width: none; }
.panel { background: var(--surface); border: 1px solid var(--line); border-radius: 10px; padding: 20px; min-width: 0; }
.radar { display: block; width: 100%; max-width: 600px; height: auto; margin: 4px auto 0; }
.radar text { fill: var(--ink); font: 13px var(--body); }
.radar .tick { fill: var(--muted); font-size: 11px; }
.radar .dim { fill: var(--muted); }
.radar .flag { fill: var(--p0); font-weight: 700; }
.radar .grid { fill: none; stroke: var(--line); }
.legend { display: flex; flex-wrap: wrap; gap: 6px 20px; justify-content: center; font-size: .9rem; }
.legend span { display: inline-flex; align-items: center; gap: 8px; }
.legend svg { width: 26px; height: 10px; }
.scroll { overflow-x: auto; margin-top: 16px; }
table { border-collapse: collapse; width: 100%; font-size: .9rem; }
th { text-align: left; font-weight: 600; color: var(--muted); }
th, td { padding: 7px 12px 7px 0; border-bottom: 1px solid var(--line); vertical-align: top; }
.num { text-align: right; font-variant-numeric: tabular-nums; white-space: nowrap; }
.layer { border: 1px solid rgb(var(--layer) / .45); background: rgb(var(--layer) / .08); border-radius: 10px; padding: 12px 14px 14px; margin-top: 14px; }
.layer-head { display: flex; flex-wrap: wrap; align-items: center; gap: 4px 10px; justify-content: space-between; }
.counts { display: flex; flex-wrap: wrap; gap: 6px; }
.tag { font-size: .8rem; line-height: 1.5; font-weight: 650; padding: 1px 8px; border-radius: 5px; border: 1px solid var(--line); background: var(--surface); white-space: nowrap; }
.tag.P0 { color: var(--p0); background: var(--p0-bg); border-color: currentColor; }
.tag.zero { color: var(--muted); font-weight: 400; background: none; }
.small { font-size: .85rem; }
.risks { list-style: none; margin: 18px 0 0; padding: 0; }
.risk { display: grid; grid-template-columns: 150px minmax(0, 1fr); gap: 4px 24px; padding: 18px 0; border-top: 1px solid var(--line); }
.risk > div { display: grid; gap: 6px; align-content: start; max-width: 72ch; }
.where { font-size: .9rem; color: var(--muted); }
.id { font: .78rem var(--mono); color: var(--muted); overflow-wrap: anywhere; }
.phase { margin-top: 28px; }
.phase-head { display: flex; flex-wrap: wrap; align-items: baseline; gap: 6px 12px; padding-bottom: 8px; border-bottom: 2px solid var(--ink); }
.phase .scroll { margin-top: 0; }
.phase table { min-width: 620px; table-layout: fixed; }
.phase th:nth-child(1) { width: 58%; }
.do { display: grid; gap: 2px; }
.step { display: inline-flex; gap: 3px; vertical-align: middle; margin-right: 8px; }
.step i { width: 9px; height: 13px; border-radius: 2px; border: 1px solid var(--muted); }
.step .has { background: var(--muted); }
.step .goal { background: var(--accent); border-color: var(--accent); }
.open { columns: 2; column-gap: 32px; margin: 14px 0 0; padding: 0; list-style: none; font-size: .9rem; }
.open li { break-inside: avoid; padding: 3px 0; }
details { margin-top: 12px; }
summary { cursor: pointer; font-weight: 600; }
summary:focus-visible { outline: 2px solid var(--accent); outline-offset: 4px; }
footer { border-top: 1px solid var(--line); padding-top: 16px; font-size: .85rem; color: var(--muted); max-width: 80ch; }
@media (max-width: 860px) { .overview { grid-template-columns: minmax(0, 1fr); } }
@media (max-width: 600px) { h1 { font-size: 1.7rem; } .risk { grid-template-columns: minmax(0, 1fr); } .open { columns: 1; } .panel { padding: 16px; } }
@media print { body { background: none; } .risk, tr { break-inside: avoid; } }
'''


def render(assessment, measures):
    labels = {**LABELS, **assessment.get('labels', {})}

    def t(key, **values):
        return escape(labels[key].format(**values) if values else labels[key])

    scored = [m for m in measures if m['state'] == 'scored']
    na = [m for m in measures if m['state'] == 'na']
    todo = [m for m in measures if m['state'] == 'todo']
    plan = {p: roadmap(measures, p) for p in PRIORITIES}
    gaps = sum(map(len, plan.values()))
    summary = t('summary' if gaps else 'summary_clear', scored=len(scored), total=len(measures) - len(na), gaps=gaps, p0=len(plan['P0']))
    first = ''.join(f"<li>{escape(m['action'] or m['title'])}</li>" for m in (plan['P0'] + plan['P1'] + plan['P2'])[:3])
    meta = [f"<span>{escape(str(assessment[key]))}</span>" for key in ('company', 'date') if assessment.get(key)]
    if assessment.get('demo'):
        meta.append(f"<span class=\"demo\">{t('demo')}</span>")

    return f'''<!DOCTYPE html>
<html lang="{escape(assessment.get('language', 'en'), quote=True)}">
<head>
<meta charset="utf-8">
<title>{t('title')}</title>
<meta name="claude:search" content="Cloud native security maturity report. Shows a radar of seven security domains, gaps in the cloud, cluster, container and code layers, the main risks, and a roadmap with P0, P1 and P2 priorities.">
<meta name="viewport" content="width=device-width, initial-scale=1">
<style>{CSS}</style>
</head>
<body>
<main>
<header>
<h1>{t('title')}</h1>
<div class="meta">{''.join(meta)}</div>
<p class="lead">{summary}</p>
{f'<div class="first"><h3>{t("start")}</h3><ol>{first}</ol></div>' if first else ''}
</header>
<div class="overview">
<section class="panel"><h2>{t('radar')}</h2>{radar(measures, t)}</section>
<section class="panel"><h2>{t('layers')}</h2><p class="note">{t('layers_note')}</p>{nested_layers(measures, t)}</section>
<section class="panel wide">{domain_table(measures, t)}<p class="note">{t('scale')}</p></section>
</div>
<section><h2>{t('risks')}</h2><p class="note">{t('risks_note') if plan['P0'] else t('no_risks')}</p>
{f'<ol class="risks">{"".join(risk(m, t) for m in plan["P0"])}</ol>' if plan['P0'] else ''}</section>
<section><h2>{t('roadmap')}</h2>{''.join(phase(p, plan[p], t) for p in PRIORITIES)}</section>
<section><h2>{t('open')}</h2>{unknown(todo, t)}{f'<p class="note">{t("na", n=len(na))}</p>' if na else ''}</section>
<footer>{t('footer')}</footer>
</main>
</body>
</html>
'''


def radar(measures, t):
    names = domains(measures)
    width, cx, cy, radius = 600, 300, 218, 148
    series = [('desired', '7 4', 0), ('initial', '2 4', 0), ('present', '', .18)]

    def point(index, value):
        angle = 2 * math.pi * index / len(names) - math.pi / 2
        return cx + radius * value / 3 * math.cos(angle), cy + radius * value / 3 * math.sin(angle)

    def polygon(values):
        return ' '.join(f'{x:.1f},{y:.1f}' for x, y in (point(i, v) for i, v in enumerate(values)))

    rows = {name: [m for m in measures if m['domain'] == name] for name in names}
    parts = [f'<polygon class="grid" points="{polygon([level] * len(names))}"/>' for level in (1, 2, 3)]
    for i in range(len(names)):
        x, y = point(i, 3)
        parts.append(f'<line class="grid" x1="{cx}" y1="{cy}" x2="{x:.1f}" y2="{y:.1f}"/>')
    for field, dash, fill in series:
        values = [domain_score(rows[name], field) for name in names]
        parts.append(f'<polygon points="{polygon(values)}" fill="var(--{field})" fill-opacity="{fill}" stroke="var(--{field})" '
                     f'stroke-width="2" stroke-linejoin="round" stroke-dasharray="{dash}"/>')
        for i, (name, value) in enumerate(zip(names, values)):
            x, y = point(i, value)
            parts.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="4" fill="var(--{field})" stroke="var(--surface)" stroke-width="2">'
                         f'<title>{escape(name)}: {t(field)} {value:.1f}</title></circle>')
    for level in (1, 2, 3):
        parts.append(f'<text class="tick" x="{cx + 5}" y="{cy - radius * level / 3 + 12:.1f}">{level}</text>')
    for i, name in enumerate(names):
        x, y = point(i, 3.3)
        cos = math.cos(2 * math.pi * i / len(names) - math.pi / 2)
        anchor = 'middle' if abs(cos) < .3 else 'start' if cos > 0 else 'end'
        lines = [(line, '') for line in textwrap.wrap(name, 20)]
        p0 = sum(m['priority'] == 'P0' for m in rows[name])
        if not any(m['state'] == 'scored' for m in rows[name]):
            lines.append((t('not_assessed'), 'dim'))
        elif p0:
            lines.append((f'● P0: {p0}', 'flag'))
        top = y - (len(lines) - 1) * 16 if y < cy - radius / 2 and anchor == 'middle' else y - (len(lines) - 1) * 8 + 4
        parts += [f'<text class="{style}" x="{x:.1f}" y="{top + n * 16:.1f}" text-anchor="{anchor}">{escape(line) if not style else line}</text>'
                  for n, (line, style) in enumerate(lines)]
    legend = ''.join(f'<span><svg viewBox="0 0 26 10" aria-hidden="true"><line x1="0" y1="5" x2="26" y2="5" stroke="var(--{field})" '
                     f'stroke-width="3" stroke-dasharray="{dash}"/></svg>{t(field)}</span>'
                     for field, dash, _ in (series[1], series[2], series[0]))
    return (f'<svg class="radar" viewBox="0 0 {width} 420" role="img" aria-label="{t("radar")}">{"".join(parts)}</svg>'
            f'<div class="legend">{legend}</div>')


def domain_table(measures, t):
    body = ''
    for name in domains(measures):
        rows = [m for m in measures if m['domain'] == name]
        if any(m['state'] == 'scored' for m in rows):
            cells = ''.join(f'<td class="num">{domain_score(rows, f):.1f}</td>' for f in ('initial', 'present', 'desired'))
            p0 = sum(m['priority'] == 'P0' for m in rows)
            cells += f'<td class="num">{f'<span class="tag P0">{p0}</span>' if p0 else "0"}</td>'
        else:
            cells = f'<td class="num muted" colspan="3">{t("not_assessed")}</td><td></td>'
        body += f'<tr><td>{escape(name)}</td>{cells}</tr>'
    head = ''.join(f'<th class="num">{t(f)}</th>' for f in ('initial', 'present', 'desired'))
    return f'<div class="scroll"><table><thead><tr><th>{t("domain")}</th>{head}<th class="num">P0</th></tr></thead><tbody>{body}</tbody></table></div>'


def count(priority, n):
    return f'<span class="tag {priority if n else "zero"}">{priority}: {n}</span>'


def nested_layers(measures, t):
    html = ''
    for layer in reversed(LAYERS):
        rows = [m for m in measures if m['layer'] == layer]
        counts = ''.join(count(p, sum(m['priority'] == p for m in rows)) for p in PRIORITIES)
        applicable = sum(m['state'] != 'na' for m in rows)
        progress = t('assessed', n=sum(m['state'] == 'scored' for m in rows), total=applicable)
        html = (f'<div class="layer"><div class="layer-head"><h3>{t(layer)}</h3><div class="counts">{counts}</div></div>'
                f'<div class="small muted">{progress}</div>{html}</div>')
    return html


def risk(m, t):
    evidence = f'<p class="small muted">{t("evidence")}: {escape(m["evidence"])}</p>' if m['evidence'] else ''
    texts = ''.join(f'<p>{escape(m[key])}</p>' for key in ('finding', 'risk') if m[key])
    return (f'<li class="risk"><div class="where"><strong>{t(m["layer"])}</strong><span>{escape(m["domain"])}</span></div>'
            f'<div><h3>{escape(m["title"])}</h3>{texts}{evidence}<span class="id">{m["id"]}</span></div></li>')


def phase(priority, rows, t):
    body = ''
    for m in rows:
        boxes = ''.join(f'<i class="{"has" if n <= m["present"] else "goal" if n <= m["desired"] else ""}"></i>' for n in (1, 2, 3))
        # the finding of a P0 measure is already in the risks above
        detail = m['title'] if m['action'] and (priority == 'P0' or not m['finding']) else m['finding']
        body += (f'<tr><td><div class="do"><strong>{escape(m["action"] or m["title"])}</strong>'
                 f'{f"<span>{escape(detail)}</span>" if detail else ""}<span class="id">{m["id"]}</span></div></td>'
                 f'<td>{t(m["layer"])}</td><td>{t(m["effort"])}</td>'
                 f'<td class="num" title="{LEVELS[m["present"]]} → {LEVELS[m["desired"]]}"><span class="step" aria-hidden="true">{boxes}</span>{m["present"]} → {m["desired"]}</td></tr>')
    table = (f'<div class="scroll"><table><thead><tr><th>{t("measure")}</th><th>{t("layer")}</th><th>{t("effort")}</th>'
             f'<th class="num">{t("level")}</th></tr></thead><tbody>{body}</tbody></table></div>') if rows else f'<p class="note">{t("empty")}</p>'
    return (f'<div class="phase"><div class="phase-head"><span class="tag {priority}">{priority}</span><h3>{t(priority)}</h3>'
            f'<span class="small muted">{t(priority + "_note")}</span></div>{table}</div>')


def unknown(todo, t):
    if not todo:
        return f'<p class="note">{t("open_none")}</p>'
    html = f'<p class="note">{t("open_note")}</p>'
    for layer in LAYERS:
        rows = [m for m in todo if m['layer'] == layer]
        if rows:
            items = ''.join(f'<li>{escape(m["title"])}{f" <span class=muted>({escape(m["skipped"])})</span>" if m["skipped"] else ""}</li>' for m in rows)
            html += f'<details><summary>{t(layer)}: {len(rows)}</summary><ul class="open">{items}</ul></details>'
    return html

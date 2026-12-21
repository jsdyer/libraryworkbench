"""Render the four reviewed branch histories using the explorer's Toronto snapshot."""
from datetime import date
from html import escape
import json
from pathlib import Path
from string import Template

from toronto import validate

# Each branch has a distinct comparison period and a source for the intervening event.
PROFILES = {
    "CL": ("north-york-central", "What changed during renovations?", 2015, 2017, 2019,
           "North York Central operated at a temporary location in 2017. Compare that year with "
           "2015, before the move, and use 2019 for a view after the first three floors reopened."),
    "SC": ("scarborough-civic-centre", "Which year makes a fair starting point?", 2016, 2019, 2016,
           "The branch opened in May 2015, so the first row covers only part of a year. "
           "Use 2016, its first full calendar year, to see how the two measures changed by 2019."),
    "PK": ("parkdale", "Why does the starting year matter?", 2018, 2019, 2018,
           "Toronto Public Library proposed closing Parkdale for two to three months in 2019. "
           "The proposal does not establish the actual closure dates. Compare the latest "
           "counts against both 2019 and the preceding year."),
    "AB": ("albion", "How do the years on either side of the move compare?", 2016, 2018, 2018,
           "Albion opened at its current location in June 2017. The branch code spans both locations. "
           "The calendar years on either side of 2017 keep the move itself out of the comparison."),
}
TEMPLATE = Template(Path(__file__).with_name("branch_report.html").read_text(encoding="utf-8"))


def change(old, new):
    if old == new:
        return "held steady"
    verb = "rose" if new > old else "fell"
    if old == 0:
        return f"{verb} from zero to {new:,}"
    percent = abs(new - old) * 100 / old
    return f"{verb} " + (f"{percent:.1f}%" if percent >= 0.1 else "less than 0.1%")


def comparison(rows, start, end):
    visits, loans = [change(old, new) for old, new in zip(rows[start], rows[end])]
    return f"From {start} to {end}, visits {visits} and physical borrowing {loans}."


def metric(title, new, old, year):
    difference = new - old
    detail = "Same count as" if not difference else f"{abs(difference):,} {'more' if difference > 0 else 'fewer'} than"
    return (f'<div class="metric"><span>{title} · {year}</span><strong>{new:,}</strong>'
            f'{detail} in {year - 1}</div>')


def timeline(rows, code):
    high = max(n for values in rows.values() for n in values if n is not None)
    body = []
    together = pairs = 0
    for year in sorted(rows, reverse=True):
        current = rows[year]
        prior = rows.get(year - 1, (None, None))
        result = "First year shown" if year == min(rows) else "No comparison"
        if None not in current + prior:
            pairs += 1
            visits, loans = [new - old for new, old in zip(current, prior)]
            if visits * loans > 0:
                together += 1
                result = "Both rose" if visits > 0 else "Both fell"
            elif visits * loans < 0:
                result = "Visits rose, borrowing fell" if visits > 0 else "Visits fell, borrowing rose"
            else:
                result = "Both steady" if visits == loans else ("Visits steady" if not visits else "Borrowing steady")
        cells = []
        for count in current:
            if count is None:
                cells.append('<td>Unreported</td>')
                continue
            width = count * 100 / (high or 1)
            cells.append(f'<td>{count:,}<span aria-hidden="true" style="--fill:{width:.3f}%"></span></td>')
        body.append(f'<tr><th scope="row"><a href="../?branch={code}&amp;year={year}">{year}</a></th>'
                    f'{"".join(cells)}<td>{result}</td></tr>')
    return "".join(body), together, pairs


def notes(context, code):
    links = []
    for key, start, end, text, *source in context["branches"]:
        if key == code:
            years = str(start) if start == end else f"{start}–{end}"
            url = source[0] if source else f"https://tpl.ca/locations/{code}/"
            links.append(f'<li><a href="{escape(url)}">{years}</a> · {escape(text)}</li>')
    return "".join(links)


def render(stage, root_url):
    data = json.loads((stage / "data/toronto.json").read_text(encoding="utf-8"))
    validate(data)
    checked = date.fromisoformat(data["retrieved"]).isoformat()
    folder = stage / "toronto-branches"
    context = json.loads((folder / "context.json").read_text(encoding="utf-8"))
    branches = data["branches"]
    latest = max(row[0] for branch in branches.values() for row in branch["rows"])
    routes = []
    links = {}
    for code, (slug, *_) in PROFILES.items():
        if code not in branches or not branches[code]["physical"]:
            raise ValueError(f"Review missing physical branch {code}")
        links[code] = f'<a href="./{slug}/">{escape(branches[code]["name"])}</a>'

    for code, (slug, heading, start, end, baseline, intro) in PROFILES.items():
        branch = branches[code]
        rows = {year: (visits, loans) for year, visits, loans in branch["rows"]}
        required = {latest, latest - 1, start, end, baseline}
        if any(y not in rows or None in rows[y] for y in required):
            raise ValueError(f"Review missing comparison counts for {code}")
        body, together, pairs = timeline(rows, code)
        if pairs < 8:
            raise ValueError(f"Review insufficient branch history for {code}")
        name = escape(branch["name"])
        title = name if name.endswith("Library") else name + " Library"
        visits, loans = rows[latest]
        summary = comparison(rows, latest - 1, latest)
        route = f"toronto-branches/{slug}/"
        other = " ".join(link.replace('href="./', 'href="../') for key, link in links.items() if code != key)
        html = TEMPLATE.substitute(
            name=name, title=title, code=code, canonical=root_url + route,
            period=f"{min(rows)}–{latest}", year=latest, visits=f"{visits:,}", loans=f"{loans:,}",
            summary=summary, heading=heading, intro=intro, event=comparison(rows, end, latest) if code == "PK" else comparison(rows, start, end),
            benchmark=comparison(rows, baseline, latest), notes=notes(context, code), checked=checked,
            stats=metric("Visits", visits, rows[latest - 1][0], latest)
                  + metric("Checkouts and renewals", loans, rows[latest - 1][1], latest),
            body=body, together=together, pairs=pairs, other=other,
            restrictions=escape(context["city"]["2020"][1]), incident=escape(context["city"]["2024"][1]))
        (stage / route).mkdir(parents=True, exist_ok=True)
        (stage / route / "index.html").write_text(html, encoding="utf-8")
        routes.append(root_url + route)

    index = folder / "index.html"
    selector = index.read_text(encoding="utf-8")
    marker = "<!-- BRANCH_HISTORIES -->"
    if selector.count(marker) != 1:
        raise ValueError("Missing Toronto branch histories navigation")
    index.write_text(selector.replace(marker, " ".join(links.values())), encoding="utf-8")
    return routes

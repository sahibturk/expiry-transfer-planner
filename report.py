"""Local review page with a spreadsheet-safe CSV companion."""
import csv
from html import escape
from pathlib import Path


def safe(value):
    if str(value).lstrip().startswith(('=', '+', '-', '@')):
        return "'" + str(value)
    return value


def publish(title, policy, headers, rows, metrics):
    out = Path('out')
    out.mkdir(exist_ok=True)
    with (out / 'review.csv').open('w', newline='', encoding='utf-8-sig') as f:
        writer = csv.writer(f)
        writer.writerow(headers)
        writer.writerows([safe(x) for x in row] for row in rows)
    cards = ''.join(f'<article>{escape(k)}<strong>{v}</strong></article>' for k, v in metrics)
    head = ''.join(f'<th>{escape(h)}</th>' for h in headers)
    body = ''.join('<tr>' + ''.join(f'<td>{escape(str(x))}</td>' for x in row)
                   + '</tr>' for row in rows)
    (out / 'index.html').write_text(f"""<!doctype html><html lang="en">
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title>
<style>
body{{margin:6vh auto;padding:0 5%;max-width:1060px;background:#f7f6f0;color:#173a38;font:16px system-ui}}
h1{{font:clamp(32px,5vw,56px) Georgia;margin:25px 0 10px}}a{{color:inherit}}
section{{display:grid;grid-template-columns:repeat(auto-fit,minmax(155px,1fr));gap:2px;margin:32px 0}}
article{{padding:22px;background:#123f3a;color:#d4eee6}}strong{{display:block;color:#f8dc8c;font-size:32px}}
div{{overflow:auto}}table{{width:100%;border-collapse:collapse;background:white;font-size:14px}}
td,th{{padding:14px;text-align:left;border-bottom:1px solid #ddd;white-space:nowrap}}
td:first-child{{font-weight:700}}th{{background:#e2eae4}}tr:hover{{background:#fff7da}}
input{{padding:12px;border:1px solid #9aa;margin-bottom:16px}}
</style>
<a href="review.csv" download>Download CSV ↓</a><h1>{title}</h1>{escape(policy)}
<section>{cards}</section><input type="search" aria-label="Filter rows" placeholder="Filter rows…">
<div><table><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></div>
<p>Totals cover all rows.</p><script>
document.querySelector('input').oninput = e => {{
  for (const row of document.querySelectorAll('tbody tr'))
    row.hidden = !row.textContent.toLowerCase().includes(e.target.value.trim().toLowerCase())
}}
</script></html>""", encoding='utf-8')

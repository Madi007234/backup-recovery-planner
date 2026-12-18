"""CLI and self-contained report rendering for a local portfolio tool."""
import argparse
import csv
import html
import json
import sys
from pathlib import Path

def render_markdown(title, result):
    rows=result["rows"]
    lines=[f"# {title}", "", result["summary"], ""]
    if rows:
        keys=list(dict.fromkeys(k for row in rows for k in row))
        lines += ["| " + " | ".join(keys) + " |", "| " + " | ".join("---" for _ in keys) + " |"]
        for row in rows:
            lines.append("| " + " | ".join(str(row.get(k,"")).replace("|", "\\|").replace("\n"," ") for k in keys) + " |")
    return "\n".join(lines)+"\n"

def render_html(title,result):
    escape=lambda x:html.escape(str(x),quote=True)
    rows=result["rows"]; keys=list(dict.fromkeys(k for row in rows for k in row))
    head="".join(f"<th>{escape(k.replace('_',' ').title())}</th>" for k in keys)
    body="".join("<tr>"+"".join(f"<td>{escape(row.get(k,''))}</td>" for k in keys)+"</tr>" for row in rows)
    cards="".join(f'<div class="card"><span>{escape(k.replace("_"," ").title())}</span><strong>{escape(v)}</strong></div>' for k,v in result.get("metrics",{}).items())
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{escape(title)}</title><style>
    *{{box-sizing:border-box}}body{{font:15px system-ui;color:#e2e8f0;background:#0c1220;margin:0}}main{{max-width:1200px;margin:auto;padding:40px 24px}}h1{{font-size:clamp(24px,4vw,40px);margin:0 0 12px}}p{{color:#a9b8cc;line-height:1.5}}.cards{{display:grid;grid-template-columns:repeat(auto-fit,minmax(160px,1fr));gap:12px;margin:24px 0}}.card{{background:#172338;border:1px solid #2e4664;border-radius:12px;padding:20px}}.card span{{display:block;color:#a9b8cc}}.card strong{{font-size:26px;color:#7dd3fc;display:block;margin-top:8px}}input{{background:#172338;color:white;border:1px solid #36516f;padding:12px;border-radius:8px;width:min(100%,400px);margin:12px 0}}.table{{overflow:auto;border:1px solid #2e4664;border-radius:10px}}table{{border-collapse:collapse;width:100%}}th,td{{padding:12px;text-align:left;border-bottom:1px solid #26364b;white-space:nowrap}}th{{background:#172338;color:#7dd3fc}}tr:hover{{background:#182740}}@media(max-width:600px){{main{{padding:24px 12px}}}}
    </style></head><body><main><h1>{escape(title)}</h1><p>{escape(result['summary'])}</p><section class="cards">{cards}</section><label for="filter">Filter results</label><br><input id="filter" placeholder="Search rows"><div class="table"><table><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></div><p>Generated locally. Review findings before acting.</p></main><script>document.getElementById('filter').addEventListener('input',e=>{{const q=e.target.value.toLowerCase();document.querySelectorAll('tbody tr').forEach(r=>r.hidden=!r.textContent.toLowerCase().includes(q));}});</script></body></html>"""

def main(title, analyze, argv=None):
    parser=argparse.ArgumentParser(description=title)
    parser.add_argument("file",type=Path,help="JSON input file")
    parser.add_argument("--format",choices=["json","markdown","html","csv"],default="json")
    parser.add_argument("--output",type=Path,help="Write report to a file instead of stdout")
    parser.add_argument("--strict",action="store_true",help="Exit 2 when an actionable finding is present")
    args=parser.parse_args(argv)
    try:
        result=analyze(json.loads(args.file.read_text(encoding="utf-8")))
        if args.format=="json":out=json.dumps(result,indent=2)+"\n"
        elif args.format=="markdown":out=render_markdown(title,result)
        elif args.format=="html":out=render_html(title,result)
        else:
            import io
            stream=io.StringIO();keys=list(dict.fromkeys(k for row in result["rows"] for k in row))
            writer=csv.DictWriter(stream,fieldnames=keys);writer.writeheader();writer.writerows(result["rows"]);out=stream.getvalue()
        if args.output:args.output.write_text(out,encoding="utf-8")
        else:sys.stdout.write(out)
        return 2 if args.strict and result.get("actionable",0) else 0
    except (OSError,ValueError,TypeError,KeyError) as exc:
        print(f"Input error: {exc}",file=sys.stderr);return 1

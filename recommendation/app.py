"""Local MySQL UI and a self-contained, read-only HTML export."""
import errno
import secrets
import sys
from html import escape
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs
from database import connect
from recommender import DEMO, recommend, query, save_snapshot

TOKEN = secrets.token_urlsafe()
HEADER = """<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Yelp | Personalized picks</title>
<style>
*{box-sizing:border-box}body{background:#f5f4ee;color:#193634;font:16px/1.5 system-ui;margin:auto;max-width:1040px;padding:4vw}
header{border-bottom:1px solid #b9c8bf;padding-bottom:16px;display:flex;justify-content:space-between}
small,label,header{font-size:12px;font-weight:650;letter-spacing:.06em}
h1{font:normal clamp(34px,5vw,58px) Georgia;margin:26px 0 6px}h2{font:normal 28px Georgia}
form,.stats{display:flex;gap:12px;flex-wrap:wrap;margin:24px 0;align-items:end}
label{flex:1}input,button{border:1px solid #bccdc6;border-radius:7px;padding:12px;font:15px system-ui}
input{display:block;margin-top:6px;width:100%;min-width:135px}label:first-child{flex:2;min-width:260px}
button,.stats{background:#104b46;color:white}button,summary{cursor:pointer}button:hover{background:#20685f}
.stats{padding:18px;justify-content:space-around;border-radius:10px}.stats b{display:block;font-size:25px}
details{background:white;border:1px solid #dae1db;border-radius:9px;padding:15px;margin:8px 0;overflow:auto}
summary::marker{color:#b73c21}summary strong{color:#b73c21;float:right}small{color:#48625e;display:block;margin:5px 0 0 18px;letter-spacing:0}
table{border-collapse:collapse;width:100%;font-size:14px}th,td{padding:8px;border-bottom:1px solid #dedede;text-align:left}
p{color:#46635d}code{overflow-wrap:anywhere}footer{margin:28px 0}
</style><body><header>YELP / BUSINESS DISCOVERY <span>MENGYANG YI &nbsp; · &nbsp; PHASE II</span></header>
<h1>Personalized picks</h1>"""


def fmt(x):
    return f'{x:.4f}' if isinstance(x,float) else escape(str(x if x is not None else '—'))


def table(rows, keys):
    return ('<table><tr>'+''.join(f'<th>{k.replace("_"," ").title()}</th>' for k in keys)+'</tr>'+
            ''.join('<tr>'+''.join(f'<td>{fmt(r[k])}</td>' for k in keys)+'</tr>' for r in rows)+'</table>')


def cards(items, votes):
    html = ''
    for i in items:
        pos = i['position_no']
        support = [v for v in votes if v['position_no']==pos]
        html += f"""<details><summary><strong>★ {i['predicted']:.2f}</strong>
        <b>{pos:02} &nbsp; {fmt(i['name'])}</b>
        <small>{fmt(i['city'])}, {fmt(i['state'])} &nbsp; · &nbsp; Yelp {fmt(i['yelp_stars'])}
        &nbsp; · &nbsp; {len(support)} reviewers</small></summary>
        <p>{fmt(i['categories'])}</p>
        <b>Why this business?</b> Each rating below is weighted by cosine similarity.
        {table(support,['supporter','similarity','rating'])}</details>"""
    return html or '<p>No eligible businesses. Try broader filters or a user with more shared reviews.</p>'


def search_form(uid, city, category):
    page = '<form method="post">'+''.join(
        f'<label>{label}<input name="{key}" maxlength="{length}" value="{fmt(value)}" {req}></label>'
        for key,label,value,length,req in [('uid','Yelp user ID',uid,32,'required'),
            ('city','City (optional)',city,120,''),('category','Category (optional)',category,255,'')])
    page += f"""<input type="hidden" name="token" value="{TOKEN}"><button>Find picks</button></form>"""
    return page.replace('<form method="post">', """<form method="post" onsubmit="this.querySelector('button').disabled=true;this.querySelector('button').textContent='Searching…'">""")


def render(db, uid, city='', category='', save=False, offline=False):
    history = query(db, 'history', uid=uid)
    neighbors, items, votes = recommend(db, uid, city, category)
    page = HEADER
    if offline:
        page += f'<p>Yelp sample · 300,000 reviews · User <code>{fmt(uid)}</code></p>'
    else:
        page += search_form(uid, city, category)
    page += f"""<div class="stats"><div><b>{len(history)}</b>Reviewed businesses</div>
    <div><b>{len(neighbors)}</b>Similar users</div><div><b>{len(items)}</b>Recommendations</div></div>"""
    if not history:
        page += '<p>No reviews found. Check the user ID.</p>'
    if save and history:
        save_snapshot(db,uid,items)
        page += f'<b>Saved {len(items)} recommendations in MySQL.</b>'
    page += '<h2>Ranked by predicted stars</h2><p>Expand a business to inspect the ratings behind its score.</p>'+cards(items,votes)
    if offline:
        _, filtered, evidence = recommend(db, uid, 'Philadelphia', 'Restaurants')
        page += '<h2>Philadelphia · Restaurants</h2>'+cards(filtered,evidence)
    elif history:
        page += '<form method="post">'+''.join(
            f'<input type="hidden" name="{k}" value="{fmt(v)}">' for k,v in
            dict(uid=uid,city=city,category=category,token=TOKEN,save='yes').items())
        page += '<button>Replace saved list</button> Recomputes this selection and replaces your previous list, even if empty.</form>'
    page += f'<details><summary>Similar users ({len(neighbors)})</summary>'+table(neighbors,['user_id','shared','similarity'])+'</details>'
    page += f'<details><summary>Review history ({len(history)})</summary>'+table(history,['name','city','rating','last_visit'])+'</details>'
    return page+'<footer>Minimum overlap · 3 businesses &nbsp; / &nbsp; Minimum support · 2 reviewers</footer></body></html>'


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        port = self.server.server_port
        if self.path not in ('/', '/demo.html') or self.headers.get('Host') not in (f'127.0.0.1:{port}', f'localhost:{port}'):
            return self.send_error(404)
        form = {}
        if self.command=='POST':
            n = int(self.headers.get('Content-Length',0))
            if not 0 < n <= 8192:
                return self.send_error(400)
            form = {k:v[0].strip() for k,v in parse_qs(self.rfile.read(n).decode(),keep_blank_values=True).items()}
            if form.get('token')!=TOKEN or not form.get('uid'):
                return self.send_error(403)
        if self.path == '/demo.html' and self.command == 'GET':
            body = Path(__file__).with_name('results').joinpath('demo.html').read_bytes()
        elif self.command == 'GET':
            body = (HEADER + search_form(DEMO, '', '') +
                    '<p>Choose Find picks to query MySQL. Large review histories can take a while.</p>'
                    '<p><a href="/demo.html">View the offline sample instantly</a></p></body></html>').encode()
        else:
            try:
                with connect() as db:
                    body = render(db,form.get('uid',DEMO),form.get('city',''),form.get('category',''),
                                  form.get('save')=='yes').encode()
            except Exception:
                import traceback
                traceback.print_exc()
                return self.send_error(500,'Query failed. Check the terminal and database settings.')
        self.send_response(200)
        self.send_header('Content-Type','text/html; charset=utf-8')
        self.send_header('Cache-Control','no-store')
        self.send_header('X-Frame-Options','DENY')
        self.end_headers()
        self.wfile.write(body)

    do_POST = do_GET


def local_server():
    for port in (8765, 8766, 0):
        try:
            return ThreadingHTTPServer(('127.0.0.1', port), Handler)
        except OSError as exc:
            if exc.errno != errno.EADDRINUSE or not port:
                raise
            print(f'Port {port} is busy. Trying another local port.')


if __name__ == '__main__':
    with connect() as db:
        if '--export' in sys.argv:
            if db.database != 'yi_yelp_sample':
                raise SystemExit('Use the yi_yelp_sample database for the labeled sample export')
            Path('results').mkdir(exist_ok=True)
            Path('results/demo.html').write_text(render(db,DEMO,offline=True),encoding='utf8')
            sys.exit()
    with local_server() as server:
        print(f'Open http://127.0.0.1:{server.server_port}/  ·  Ctrl+C to stop')
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass

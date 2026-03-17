"""
Sonatrach IT Infrastructure Monitor
Flask Backend — Real TCP/PING/HTTP Checks
"""
import base64, csv, json, os, socket, subprocess, threading, time
from typing import Dict, Any, List, Tuple
from urllib.parse import urlparse
from flask import Flask, jsonify, render_template, request, Response

CONFIG_FILE  = "targets.json"
DATA_DIR     = "data"
HISTORY_FILE = os.path.join(DATA_DIR, "history.csv")
STATE_FILE   = os.path.join(DATA_DIR, "state.json")
PORT         = 8080
app          = Flask(__name__)

# ─── Utilities ────────────────────────────────────────
def now_str(): return time.strftime("%Y-%m-%d %H:%M:%S")

def ensure_data():
    os.makedirs(DATA_DIR, exist_ok=True)
    if not os.path.exists(HISTORY_FILE):
        with open(HISTORY_FILE, "w", newline="", encoding="utf-8") as f:
            csv.writer(f).writerow(["time","name","from_state","to_state","target","detail"])

def load_config():
    with open(CONFIG_FILE, encoding="utf-8") as f:
        return json.load(f)

def load_state():
    ensure_data()
    try:
        with open(STATE_FILE, encoding="utf-8") as f: return json.load(f)
    except: return {}

def save_state(s):
    with open(STATE_FILE, "w", encoding="utf-8") as f:
        json.dump(s, f, ensure_ascii=False, indent=2)

def log_transition(name, target, fr, to, detail):
    ensure_data()
    with open(HISTORY_FILE, "a", newline="", encoding="utf-8") as f:
        csv.writer(f).writerow([now_str(), name, fr, to, target, detail])

# ─── Network Checks ───────────────────────────────────
def ping_check(host, timeout_ms=1500):
    try:
        t0 = time.time()
        cmd = (["ping","-n","1","-w",str(timeout_ms),host] if os.name=="nt"
               else ["ping","-c","1","-W",str(max(1,timeout_ms//1000)),host])
        ok = subprocess.run(cmd, capture_output=True, timeout=5).returncode == 0
        return ok, int((time.time()-t0)*1000), "ok" if ok else "timeout"
    except Exception as e: return False, 0, str(e)[:50]

def tcp_check(host, port, timeout=2):
    try:
        t0 = time.time()
        with socket.create_connection((host, port), timeout=timeout):
            return True, int((time.time()-t0)*1000), "open"
    except socket.timeout: return False, 0, "timeout"
    except ConnectionRefusedError: return False, 0, "connection refused"
    except Exception as e: return False, 0, str(e)[:50]

def http_check(url, timeout=4):
    try:
        p = urlparse(url)
        port = p.port or (443 if p.scheme=="https" else 80)
        ok, ms, d = tcp_check(p.hostname, port, timeout)
        return ok, ms, f"{p.scheme} {d}"
    except Exception as e: return False, 0, str(e)[:50]

# ─── Auth ─────────────────────────────────────────────
def check_auth(cfg):
    a = cfg.get("auth", {})
    if not a.get("enabled"): return True
    hdr = request.headers.get("Authorization","")
    if not hdr.startswith("Basic "): return False
    try:
        u, p = base64.b64decode(hdr.split()[1]).decode().split(":",1)
        return u == a.get("username","admin") and p == a.get("password","admin")
    except: return False

def auth_response():
    return Response("Auth required", 401,
                    {"WWW-Authenticate":'Basic realm="Sonatrach IT Monitor"'})

# ─── Run Checks ───────────────────────────────────────
def run_one(c):
    t, name = c.get("type","").lower(), c.get("name","?")
    if   t=="ping": ok,ms,d=ping_check(c.get("host","")); tgt=c.get("host","")
    elif t=="tcp":  ok,ms,d=tcp_check(c.get("host",""),int(c.get("port",0))); tgt=f"{c.get('host','')}:{c.get('port','')}"
    elif t=="http": ok,ms,d=http_check(c.get("url","")); tgt=c.get("url","")
    else: ok,ms,d,tgt=False,0,"unknown type","-"
    return {"name":name,"type":t,"target":tgt,"ok":ok,"ms":ms,"detail":d,"checked_at":now_str()}

def run_all(cfg):
    prev, new_state = load_state(), {}
    groups_out, up, down = [], 0, 0
    for g in cfg.get("groups",[]):
        buf, lock = {}, threading.Lock()
        checks = g.get("checks",[])
        def worker(i, c):
            r = run_one(c)
            with lock: buf[i] = r
        threads = [threading.Thread(target=worker, args=(i,c), daemon=True)
                   for i,c in enumerate(checks)]
        for t in threads: t.start()
        for t in threads: t.join(timeout=7)
        results = [buf.get(i, {"name":checks[i].get("name","?"),"type":"?","target":"-",
                               "ok":False,"ms":0,"detail":"timeout","checked_at":now_str()})
                   for i in range(len(checks))]
        g_up = g_dn = 0
        for r in results:
            k = f"{r['type']}|{r['name']}|{r['target']}"
            s = "OK" if r["ok"] else "DOWN"
            new_state[k] = s
            if k in prev and prev[k] != s:
                log_transition(r["name"], r["target"], prev[k], s, r["detail"])
            if r["ok"]: up+=1; g_up+=1
            else: down+=1; g_dn+=1
        results.sort(key=lambda r:(r["ok"],r["name"]))
        groups_out.append({"title":g.get("title","Group"),"icon":g.get("icon","📡"),
                           "summary":{"up":g_up,"down":g_dn},"results":results})
    save_state(new_state)
    return {"generated_at":now_str(),"refresh_seconds":int(cfg.get("refresh_seconds",30)),
            "summary":{"up":up,"down":down,"total":up+down},"groups":groups_out}

# ─── Routes ───────────────────────────────────────────
@app.route("/")
def index():
    cfg = load_config()
    if not check_auth(cfg): return auth_response()
    return render_template("index.html")

@app.route("/api/status")
def api_status():
    cfg = load_config()
    if not check_auth(cfg): return auth_response()
    return jsonify(run_all(cfg))

@app.route("/api/history")
def api_history():
    cfg = load_config()
    if not check_auth(cfg): return auth_response()
    ensure_data()
    rows = []
    if os.path.exists(HISTORY_FILE):
        with open(HISTORY_FILE, encoding="utf-8") as f:
            rows = list(csv.DictReader(f))[::-1][:500]
    return jsonify(rows)

if __name__ == "__main__":
    ensure_data()
    print("\n" + "="*52)
    print("  Sonatrach IT Infrastructure Monitor")
    print(f"  http://0.0.0.0:{PORT}")
    print("  Login: admin / Sonatrach@2024")
    print("="*52 + "\n")
    app.run(host="0.0.0.0", port=PORT, threaded=True)

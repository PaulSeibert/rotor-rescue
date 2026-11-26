"""Retro Diffusion client for the World 3 style pass (Windows Python; WSL cannot reach api.retrodiffusion.ai).

    python w3rd.py balance
    python w3rd.py price  NAME STYLE W H N "prompt"           # free check_cost
    python w3rd.py gen    NAME STYLE W H N "prompt" SEED [palette=hex,hex,..] [tile_x] [keepbg]

Every paid call is price-checked first, appended to art/world4/spend.log (name, style, size, n, seed, cost, balance after,
prompt) and its raw PNGs are saved to art/world4/raw/NAME_i.png. The key is read from the WSL credentials file and never printed.
Hard cap for the whole job: CAP dollars.
"""
import base64, io, json, os, sys, time, uuid, urllib.request, urllib.error
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
W3 = os.path.normpath(os.path.join(HERE, ".."))
RAW = os.path.join(W3, "raw")
LOG = os.path.join(W3, "spend.log")          # the ledger: CSV date,game,world,round,model,purpose,usd,balance_after
DETAIL = os.path.join(W3, "spend-detail.tsv")   # name, style, size, n, seed, cost, balance, prompt
ROUND = os.environ.get("W4_ROUND", "3")
API = "https://api.retrodiffusion.ai/v2"
CRED = r"\\wsl.localhost\Ubuntu-24.04\home\amiga\.config\agk\credentials"
CAP = 2.08  # 1.08 spent in rounds 1-2 + 1.00 hard cap for round 3 (balance 3.71 at its start)   # 1.32 spent in rounds 1-2 + 1.50 hard cap for the round-3 job (balance 5.03 at its start)


def key():
    if os.environ.get("RD_API_KEY"):
        return os.environ["RD_API_KEY"]
    for line in open(CRED):
        k, _, v = line.strip().partition("=")
        if k == "RD_API_KEY":
            return v
    raise SystemExit("no RD key")


def req(method, path, body=None, headers=None):
    r = urllib.request.Request(API + path, method=method,
                               data=json.dumps(body).encode() if body is not None else None,
                               headers={"X-RD-Token": key(), "Content-Type": "application/json",
                                        "User-Agent": "dps-w3-style", **(headers or {})})
    try:
        with urllib.request.urlopen(r, timeout=90) as f:
            return json.loads(f.read())
    except urllib.error.HTTPError as e:
        raise SystemExit("HTTP %s: %s" % (e.code, e.read().decode(errors="replace")[:400]))


def rgb12(c):
    return (((c >> 8) & 15) * 17, ((c >> 4) & 15) * 17, (c & 15) * 17)


def pal_b64(cols):
    im = Image.new("RGB", (len(cols), 1))
    for i, c in enumerate(cols):
        im.putpixel((i, 0), rgb12(c))
    b = io.BytesIO(); im.save(b, "PNG")
    return base64.b64encode(b.getvalue()).decode()


def spent():
    t = 0.0
    if os.path.exists(LOG):
        for l in open(LOG):
            p = l.strip().split(",")
            if len(p) >= 8 and p[0] != "date":
                t += float(p[6])
    return t


def body_for(prompt, style, w, h, n, seed=None, pal=None, tile_x=False, keepbg=False):
    b = {"prompt": prompt if keepbg else prompt + ", on a plain white background", "prompt_style": style,
         "width": w, "height": h, "num_images": n, "remove_bg": not keepbg}
    if tile_x:
        b["tile_x"] = True
    if pal:
        b["input_palette"] = pal_b64(pal)
    if seed is not None:
        b["seed"] = seed
    return b


def price(prompt, style, w, h, n, **kw):
    b = body_for(prompt, style, w, h, n, **kw)
    b["check_cost"] = True
    r = req("POST", "/inferences", b)
    return r.get("balance_cost"), r.get("remaining_balance")


def gen(name, prompt, style, w, h, n, seed, **kw):
    cost, bal = price(prompt, style, w, h, n, seed=seed, **kw)
    if spent() + float(cost or 0) > CAP + 1e-9:
        raise SystemExit("BUDGET STOP: %s costs %s, spent %.3f of %.2f" % (name, cost, spent(), CAP))
    b = body_for(prompt, style, w, h, n, seed=seed, **kw)
    acc = req("POST", "/inferences", b, {"Idempotency-Key": str(uuid.uuid4())})
    tid = acc["task_id"]
    for _ in range(90):
        t = req("GET", "/inferences/tasks/" + tid)
        if t["status"] in ("pending", "running", "accepted"):
            time.sleep(2); continue
        if t["status"] == "failed":
            raise SystemExit("failed (refunded): %s" % t.get("error"))
        res = t["result"]
        outs = []
        for i, bb in enumerate(res.get("base64_images", [])):
            p = os.path.join(RAW, "%s_%d.png" % (name, i))
            open(p, "wb").write(base64.b64decode(bb)); outs.append(p)
        real, rem = res.get("balance_cost"), res.get("remaining_balance")
        import datetime
        with open(LOG, "a") as f:
            f.write("%s,rotor-rescue,4,%s,%s,%s,%s,%s\n" % (datetime.date.today().isoformat(), ROUND, style, name + " " + prompt[:60].replace(",", ";"), real, rem))
        with open(DETAIL, "a") as f:
            f.write("\t".join(str(x) for x in (name, style, "%dx%d" % (w, h), n, seed, real, rem, prompt)) + "\n")
        return outs, real, rem
    raise SystemExit("still running")


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "balance":
        c, bal = price("x", "rd_plus__low_res", 32, 32, 1)
        print("balance", bal)
    elif a[0] == "price":
        name, style, w, h, n, prompt = a[1], a[2], int(a[3]), int(a[4]), int(a[5]), a[6]
        print(price(prompt, style, w, h, n))
    elif a[0] == "gen":
        name, style, w, h, n, prompt, seed = a[1], a[2], int(a[3]), int(a[4]), int(a[5]), a[6], int(a[7])
        kw = {}
        for x in a[8:]:
            if x.startswith("palette="):
                kw["pal"] = [int(v, 16) for v in x[8:].split(",")]
            elif x == "tile_x":
                kw["tile_x"] = True
            elif x == "keepbg":
                kw["keepbg"] = True
        print(gen(name, prompt, style, w, h, n, seed, **kw))

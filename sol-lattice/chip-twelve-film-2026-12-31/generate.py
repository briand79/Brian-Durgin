import json, subprocess, sys, os, glob
from concurrent.futures import ThreadPoolExecutor

BASE = os.path.expanduser("~/workspace/video-projects/chip-twelve-2026-12-31")
STYLE = ", cinematic, rich depth, real materials, volumetric light, photorealistic, no text, no letters, no words, no logos"
stop = {"flag": False, "reason": ""}

def run(job):
    jid, prompt = job
    outdir = os.path.join(BASE, "clips", jid)
    if glob.glob(os.path.join(outdir, "*.mp4")):
        return (jid, "SKIP-exists")
    if stop["flag"]:
        return (jid, "NOT-RUN-stopped")
    os.makedirs(outdir, exist_ok=True)
    conv = json.dumps([{"text": prompt + STYLE}])
    cmd = ["/opt/hatch/bin/media-generation", "--media-subagent-output-type", "video",
           "--orientation", "landscape", "--output-dir", outdir,
           "--timeout-secs", "900", "--conversation-json", conv]
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=960)
        out = (r.stdout or "") + (r.stderr or "")
    except Exception as e:
        out = "EXCEPTION " + str(e)
    with open(os.path.join(BASE, "build", "genlog_" + jid + ".txt"), "w") as f:
        f.write(out)
    low = out.lower()
    if "budget" in low or "daily" in low and "limit" in low or "video_daily_budget_exhausted" in low:
        stop["flag"] = True
        stop["reason"] = out[-500:]
        return (jid, "BUDGET-BLOCK: " + out[-300:])
    if glob.glob(os.path.join(outdir, "*.mp4")) and '"ok":true' in out.replace(" ", ""):
        return (jid, "OK")
    return (jid, "FAIL: " + out[-300:])

jobs = []
with open(os.path.join(BASE, "build", "jobs.tsv")) as f:
    for line in f:
        line = line.rstrip("\n")
        if not line.strip():
            continue
        jid, prompt = line.split("\t", 1)
        jobs.append((jid, prompt))

only = sys.argv[1:] if len(sys.argv) > 1 else None
if only:
    jobs = [j for j in jobs if j[0] in only]

with ThreadPoolExecutor(max_workers=4) as ex:
    for jid, status in ex.map(run, jobs):
        print(jid, status, flush=True)
        if stop["flag"]:
            print("STOPPED:", stop["reason"], flush=True)
print("DONE")

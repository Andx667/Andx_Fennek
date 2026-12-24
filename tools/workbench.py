"""Talk to a running Arma Reforger Workbench (NET API, 127.0.0.1:5775) or start it with this addon.

  python tools/workbench.py start            start Workbench with addon.gproj and wait until it answers
  python tools/workbench.py status           is it running, do the scripts compile
  python tools/workbench.py validate         list script errors and warnings
  python tools/workbench.py import           register and build textures, materials, models, animations, prefabs (in this order)
  python tools/workbench.py eval "return 1;" run a line of script and print the result
  python tools/workbench.py log              errors and warnings of the newest Workbench log
"""
import json
import os
import re
import socket
import struct
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TOOLS = Path(os.environ.get("REFORGER_TOOLS", r"C:\Program Files (x86)\Steam\steamapps\common\Arma Reforger Tools"))
EXE = TOOLS / "Workbench" / "ArmaReforgerWorkbenchSteamDiag.exe"
PROFILE = Path(os.environ.get("REFORGER_PROFILE", Path.home() / "Documents" / "My Games" / "ArmaReforgerWorkbench"))
ADDRESS = ("127.0.0.1", 5775)


def call(func, timeout=600, **params):
    def pack(text):
        raw = text.encode("utf-8")
        return struct.pack("<I", len(raw)) + raw

    with socket.create_connection(ADDRESS, timeout=5) as s:
        s.settimeout(timeout)
        s.sendall(struct.pack("<I", 1) + pack("TTT_Fennek_tools") + pack("JsonRPC") + pack(json.dumps({"APIFunc": func, **params})))

        def read(n):
            data = b""
            while len(data) < n:
                chunk = s.recv(n - len(data))
                if not chunk:
                    raise ConnectionError("Workbench closed the connection")
                data += chunk
            return data

        text = lambda: read(struct.unpack("<I", read(4))[0]).decode("utf-8")
        code, payload = text(), text()
    return code, json.loads(payload) if payload.strip() else {}


def evaluate(body, timeout=600):
    """Run the body of a script function inside Workbench and return its text result."""
    code, r = call("EvaluateScript", timeout, Script="string Main()\n{\n" + body + "\n}")
    return r.get("ReturnValue", code) if code == "Ok" else f"{code}: {r}"


def status():
    try:
        return call("IsWorkbenchRunning", 10)
    except OSError as e:
        return "not reachable", {"error": str(e)}


def start(wait=900):
    if status()[0] != "Ok":
        subprocess.Popen([str(EXE), "-gproj", str(ROOT / "addon.gproj"), "-addonsDir", str(ROOT.parent), "-noThrow"], cwd=EXE.parent)
    end = time.time() + wait
    while time.time() < end:
        code, r = status()
        if code == "Ok" and r.get("IsRunning"):
            return code, r
        time.sleep(5)
    sys.exit("Workbench did not answer in time")


def newest_log():
    logs = sorted(PROFILE.glob("logs/*/console.log"), key=lambda f: f.stat().st_mtime)
    return logs[-1] if logs else None


def build_order():
    """Every resource with a meta file, dependencies first."""
    order = (".edds", ".emat", ".xob", ".siga", ".pap", ".conf", ".et")
    files = [f for f in ROOT.rglob("*.meta") if ".git" not in f.parts]
    key = lambda f: (order.index(f.with_suffix("").suffix), "Base" not in f.name if f.name.endswith(".et.meta") else 0, str(f))
    for m in sorted((f for f in files if f.with_suffix("").suffix in order), key=key):
        source = re.search(r'SourceFile "([^"]+)"', m.read_text(encoding="utf-8"))
        yield m.parent / source.group(1) if source else m.with_suffix("")


def import_all():
    failed = 0
    for f in build_order():
        path = str(f).replace("\\", "\\\\")
        r = evaluate(f'ResourceManager rm = Workbench.GetModule(ResourceManager);\nif (!rm) return "no resource manager";\nif (rm.RegisterResourceFile("{path}", true)) return "ok";\nreturn "failed";')
        if r != "ok":
            failed += 1
        print(f"{r:8} {f.relative_to(ROOT)}", flush=True)
    return failed


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "status"
    if cmd == "start":
        print(*start())
    elif cmd == "status":
        print(*status())
    elif cmd == "validate":
        code, r = call("ValidateScripts", Configuration=sys.argv[2] if len(sys.argv) > 2 else "PC")
        for kind in ("Errors", "Warnings"):
            for e in r.get(kind, []):
                if kind == "Errors" or e.get("addon") == "TTT_Fennek":
                    print(kind[:-1], e.get("file"), e.get("line"), e.get("error"))
        print(code, "success" if r.get("Success") else "failed")
        sys.exit(not r.get("Success"))
    elif cmd == "import":
        sys.exit(import_all() > 0)
    elif cmd == "eval":
        print(evaluate(sys.argv[2]))
    elif cmd == "log":
        log = newest_log()
        print(log)
        if log:
            print("\n".join(x[:300] for x in log.read_text(errors="replace").splitlines() if re.search(r"\((E|W)\)|error", x, re.I))[-15000:])
    else:
        sys.exit(__doc__)

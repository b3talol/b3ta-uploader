"""b3ta — interactive menu to upload files to the b3ta.lol file host.

Run `b3ta` for the menu, or `b3ta <file>...` to upload straight away.
"""
import json, os, shlex, subprocess, sys, urllib.error, urllib.parse, urllib.request
from getpass import getpass

BASE = "https://b3ta.lol/api/files"
VIOLET, GREEN, RED, DIM, BOLD, OFF = "\033[38;5;99m", "\033[32m", "\033[31m", "\033[2m", "\033[1m", "\033[0m"

if os.name == "nt":
    os.system("")  # turns on ANSI colours in the Windows console


def config_path():
    root = os.environ.get("APPDATA") if os.name == "nt" else os.environ.get("XDG_CONFIG_HOME") or os.path.expanduser("~/.config")
    return os.path.join(root or os.path.expanduser("~"), "b3ta", "config.json")


def load():
    try:
        with open(config_path(), encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return {}


def save(cfg):
    p = config_path()
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8") as f:
        json.dump(cfg, f, indent=2)
    try:
        os.chmod(p, 0o600)  # only you can read the key (no effect on Windows)
    except OSError:
        pass


def call(path, key, data, ctype, query=None):
    url = BASE + path + ("?" + urllib.parse.urlencode(query) if query else "")
    req = urllib.request.Request(url, data=data, method="POST", headers={
        "Authorization": "Bearer " + key, "Content-Type": ctype, "User-Agent": "b3ta-cli/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=300) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        try:
            msg = json.load(e).get("error")
        except Exception:
            msg = None
        raise RuntimeError(msg or f"HTTP {e.code}")
    except urllib.error.URLError as e:
        raise RuntimeError("Can't reach b3ta.lol: " + str(e.reason))


def check_key(key):
    """Asks to delete a file that can't exist: a good key answers ok, a bad one is refused. Nothing is changed."""
    r = call("/delete", key, json.dumps({"id": "000000000000"}).encode(), "application/json")
    return bool(r.get("ok"))


def upload(path, key):
    with open(path, "rb") as f:
        data = f.read()
    r = call("/upload", key, data, "application/octet-stream", {"name": os.path.basename(path)})
    if not r.get("url"):
        raise RuntimeError(r.get("error") or "Upload failed.")
    return r["url"]


def copy(text):
    cmds = [["clip"], ["pbcopy"], ["wl-copy"], ["xclip", "-selection", "clipboard"]]
    for c in cmds:
        try:
            subprocess.run(c, input=text.encode(), check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            return True
        except (OSError, subprocess.CalledProcessError):
            continue
    return False


def clean_path(raw):
    raw = raw.strip()
    try:
        parts = shlex.split(raw, posix=(os.name != "nt"))
    except ValueError:
        parts = [raw]
    p = (parts[0] if len(parts) == 1 else raw).strip('"\'')
    return os.path.expanduser(p)


def banner(cfg):
    os.system("cls" if os.name == "nt" else "clear")
    state = f"{GREEN}key saved{OFF}" if cfg.get("key") else f"{RED}no key yet{OFF}"
    print(f"\n  {VIOLET}{BOLD}b3ta{OFF}{BOLD}.lol uploader{OFF}   {DIM}[{OFF}{state}{DIM}]{OFF}\n")
    print(f"  {VIOLET}1{OFF}  Set / change my API key")
    print(f"  {VIOLET}2{OFF}  Upload a file")
    print(f"  {VIOLET}3{OFF}  My last links")
    print(f"  {VIOLET}0{OFF}  Quit\n")


def set_key(cfg):
    print(f"\n  {DIM}Dashboard > Files > Make an upload key. Paste it here (it stays hidden).{OFF}")
    key = getpass("  API key: ").strip()
    if not key:
        return
    print("  Checking...", end=" ", flush=True)
    try:
        ok = check_key(key)
    except RuntimeError as e:
        print(f"{RED}refused: {e}{OFF}")
        return
    if ok:
        cfg["key"] = key
        save(cfg)
        print(f"{GREEN}valid, saved.{OFF}")
    else:
        print(f"{RED}this key doesn't work.{OFF}")


def do_upload(cfg, path=None):
    if not cfg.get("key"):
        print(f"\n  {RED}Set your API key first (option 1).{OFF}")
        return
    path = clean_path(path if path is not None else input(f"\n  Path to your file {DIM}(or drag it here){OFF}: "))
    if not path:
        return
    if not os.path.isfile(path):
        print(f"  {RED}File not found: {path}{OFF}")
        return
    print("  Uploading...", end=" ", flush=True)
    try:
        url = upload(path, cfg["key"])
    except RuntimeError as e:
        print(f"{RED}{e}{OFF}")
        return
    cfg.setdefault("history", []).insert(0, url)
    cfg["history"] = cfg["history"][:20]
    save(cfg)
    print(f"{GREEN}done!{OFF}\n\n  {BOLD}{url}{OFF}")
    if copy(url):
        print(f"  {DIM}Link copied to the clipboard.{OFF}")


def history(cfg):
    items = cfg.get("history") or []
    print()
    if not items:
        print("  No uploads yet.")
    for u in items[:10]:
        print("  " + u)


def menu():
    cfg = load()
    while True:
        banner(cfg)
        try:
            c = input("  > ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            return
        if c == "1":
            set_key(cfg)
        elif c == "2":
            do_upload(cfg)
        elif c == "3":
            history(cfg)
        elif c in ("0", "q", "quit", "exit"):
            return
        else:
            continue
        try:
            input(f"\n  {DIM}Press Enter to go back to the menu{OFF}")
        except (EOFError, KeyboardInterrupt):
            return


def main():
    args = sys.argv[1:]
    if args:  # b3ta file1 file2 -> straight upload (uses the saved key or B3TA_KEY)
        cfg = load()
        if os.environ.get("B3TA_KEY"):
            cfg["key"] = os.environ["B3TA_KEY"]
        for a in args:
            do_upload(cfg, a)
        return
    menu()

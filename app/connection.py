"""Loopback-only client and a per-user interactive model selector."""
import argparse, http.client, json, os, sys
from pathlib import Path
from urllib.parse import urlsplit

DATA = Path(os.environ["LOCALAPPDATA"]) / ("JarvisLocal" if Path(__file__).resolve().parent.name=="outputs" else "JarvisLocalBeta")
CONFIG = DATA / "connection.json"
DEFAULT = {"base_url": "http://127.0.0.1:1234/v1", "model": "", "planner": False}

def endpoint(url):
    u = urlsplit(url.strip().rstrip("/"))
    if (u.scheme != "http" or u.hostname not in {"localhost", "127.0.0.1"}
            or not u.port or u.username is not None or u.password is not None
            or u.path not in {"", "/v1"} or u.query or u.fragment):
        raise ValueError("Use http://127.0.0.1:PORT/v1 on this PC.")
    return f"http://127.0.0.1:{u.port}/v1"

def load():
    if not CONFIG.exists():
        return DEFAULT.copy()
    try:
        config = json.loads(CONFIG.read_text("utf-8-sig"))
        return dict(base_url=endpoint(config["base_url"]), model=str(config["model"]).strip(),
                    planner=config.get("planner") is True)
    except (KeyError, ValueError, OSError, TypeError, AttributeError):
        return DEFAULT.copy()

def send(config, path, body=None, timeout=90):
    port = urlsplit(endpoint(config["base_url"])).port
    headers = {"Content-Type": "application/json"}
    if os.getenv("JARVIS_API_KEY"):
        headers["Authorization"] = "Bearer " + os.environ["JARVIS_API_KEY"]
    conn = http.client.HTTPConnection("127.0.0.1",port,timeout=timeout)
    payload = None if body is None else json.dumps(body).encode()
    conn.request("GET" if body is None else "POST",path,payload,headers)
    response = conn.getresponse()
    if response.status != 200:
        response.close()
        raise RuntimeError(f"Local API returned HTTP {response.status}. Check the model, port and authentication.")
    return response

def list_ids(config):
    with send(config,"/v1/models",timeout=5) as response:
        rows = json.load(response)["data"]
    return [row["id"] for row in rows if isinstance(row.get("id"),str) and row["id"].isprintable()]

def check(config):
    if not config["model"]:
        raise ValueError("Run Connect Model.cmd to choose a local chat model, then restart Jarvis.")
    if config["model"] not in list_ids(config):
        raise ValueError("The configured model isn't listed. Run Connect Model.cmd again.")

def probe(config):
    check(config)
    body = dict(model=config["model"], messages=[dict(role="user",content="Reply with only OK.")],
                max_tokens=96,stream=True)
    with send(config,"/v1/chat/completions",body,timeout=120) as response:
        for line in response:
            if not line.startswith(b"data:"): continue
            data = line[5:].strip()
            if data == b"[DONE]": break
            choices = json.loads(data).get("choices",[])
            if choices and choices[0].get("delta",{}).get("content"): return
    raise ValueError("No streamed reply. Choose a chat or instruct model that supports streaming.")

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--url")
    parser.add_argument("--model")
    parser.add_argument("--check",action="store_true")
    parser.add_argument("--planner",action="store_true",help="Enable JSON Schema action planning")
    args = parser.parse_args()
    config = load()
    if not args.check or args.url:
        print("\nJarvis Local    /    Connect a model\n")
        print("Start the server and load a chat model first.")
        print("LM Studio often uses 1234. Use 1235 if shown in Bionic. Ollama uses 11434.")
        raw = args.url or input(f"Port or local URL [{config['base_url']}]: ").strip()
        config["base_url"] = endpoint(f"http://127.0.0.1:{raw}/v1" if raw.isdecimal() else raw or config["base_url"])
    if args.model:
        config["model"] = args.model
    elif not args.check:
        ids = list_ids(config)
        if not ids: raise ValueError("The server reports no models. Load a local model first.")
        print("\nChoose a chat model, not an embedding or cloud model.")
        for i, name in enumerate(ids,1):print(f"  {i:2}. {name}")
        choice = input("\nModel number: ").strip()
        if not choice.isdecimal() or not 1 <= int(choice) <= len(ids):
            raise ValueError("Choose a number from the list.")
        config["model"] = ids[int(choice)-1]
    if not args.check: config["planner"] = args.planner
    print("Testing a short streamed response from",config["model"],flush=True)
    probe(config)
    if not args.check:
        DATA.mkdir(parents=True,exist_ok=True)
        tmp = CONFIG.with_suffix(".tmp")
        tmp.write_text(json.dumps(config,indent=2)+"\n","utf-8")
        tmp.replace(CONFIG)
        print("Saved. Restart Jarvis to use this model.")
    print("Connection passed.")
if __name__=="__main__":
    try:main()
    except (ValueError,RuntimeError,OSError,KeyError,http.client.HTTPException,EOFError) as e:
        print("Unable to connect:",e)
        print("Check docs/MODELS.md. No settings were changed.")
        sys.exit(1)


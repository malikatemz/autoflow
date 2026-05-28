"""
AutoFlow runner - Execute YAML-defined automation pipelines.
Usage: python run.py --pipeline pipelines/example.yaml
"""
import argparse, yaml, importlib, os, sys
from datetime import datetime

NODE_REGISTRY = {}

def register(name):
    def decorator(cls):
        NODE_REGISTRY[name] = cls
        return cls
    return decorator

@register("http_request")
class HttpRequestNode:
    def run(self, data, config):
        import requests
        method = config.get("method", "GET").upper()
        url = config["url"]
        headers = config.get("headers", {})
        r = requests.request(method, url, headers=headers, timeout=15)
        r.raise_for_status()
        try:
            return r.json()
        except Exception:
            return r.text

@register("filter")
class FilterNode:
    def run(self, data, config):
        if not isinstance(data, list):
            return data
        field = config["field"]
        value = config["value"]
        return [item for item in data if item.get(field) == value]

@register("transform")
class TransformNode:
    def run(self, data, config):
        expr = config["expression"]
        return eval(expr, {"data": data, "__builtins__": {}})

@register("file_write")
class FileWriteNode:
    def run(self, data, config):
        import json
        path = config["path"]
        with open(path, "w") as f:
            if isinstance(data, (dict, list)):
                json.dump(data, f, indent=2)
            else:
                f.write(str(data))
        print(f"  Wrote to {path}")
        return data

@register("slack")
class SlackNode:
    def run(self, data, config):
        import requests
        webhook = os.environ.get("SLACK_WEBHOOK_URL", "")
        if not webhook:
            print("  [skip] SLACK_WEBHOOK_URL not set")
            return data
        count = len(data) if isinstance(data, list) else 1
        msg = config.get("message", "AutoFlow notification").replace("{count}", str(count))
        requests.post(webhook, json={"text": msg}, timeout=10)
        return data

def run_pipeline(config_path):
    with open(config_path) as f:
        config = yaml.safe_load(f)

    name = config.get("name", "Unnamed")
    steps = config.get("steps", [])
    print(f"\n[AutoFlow] Running: {name} ({len(steps)} steps) — {datetime.now():%H:%M:%S}\n")

    data = None
    for i, step in enumerate(steps, 1):
        node_name = step["node"]
        step_name = step.get("name", node_name)
        node_config = step.get("config", {})

        if node_name not in NODE_REGISTRY:
            print(f"  [{i}] ERROR: Unknown node '{node_name}'")
            sys.exit(1)

        print(f"  [{i}/{len(steps)}] {step_name}...")
        node = NODE_REGISTRY[node_name]()
        data = node.run(data, node_config)

    print(f"\n[AutoFlow] Done.\n")
    return data

if __name__ == "__main__":
    p = argparse.ArgumentParser(description="AutoFlow Pipeline Runner")
    p.add_argument("--pipeline", required=True)
    p.add_argument("--list-nodes", action="store_true")
    args = p.parse_args()

    if args.list_nodes:
        print("Available nodes:", ", ".join(NODE_REGISTRY.keys()))
    else:
        run_pipeline(args.pipeline)

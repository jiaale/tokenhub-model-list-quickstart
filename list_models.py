"""List TokenHub model IDs and status through the regular Singapore API."""

import argparse
import getpass
import json
import os
import ssl
import sys
import urllib.error
import urllib.request


API_URL = "https://tokenhub-intl.tencentcloudmaas.com/v1/models"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model", help="Show one model ID instead of the full list")
    parser.add_argument("--prompt-key", action="store_true", help="Read the key from a hidden prompt")
    args = parser.parse_args()

    key = getpass.getpass("Regular TokenHub API key: ") if args.prompt_key else os.environ.get("TOKENHUB_API_KEY", "")
    if not key:
        print("Set TOKENHUB_API_KEY or use --prompt-key.", file=sys.stderr)
        return 2
    if key.startswith("sk-tp-"):
        print("A Personal Token Plan key cannot be used with this regular API endpoint.", file=sys.stderr)
        return 2

    request = urllib.request.Request(API_URL, headers={"Authorization": f"Bearer {key}", "Accept": "application/json"})
    cafile = "/etc/ssl/cert.pem" if os.path.isfile("/etc/ssl/cert.pem") else None
    context = ssl.create_default_context(cafile=cafile)
    try:
        with urllib.request.urlopen(request, context=context, timeout=30) as response:
            payload = json.load(response)
    except urllib.error.HTTPError as exc:
        print(f"TokenHub returned HTTP {exc.code}; check the key, region, and endpoint.", file=sys.stderr)
        return 1
    except urllib.error.URLError as exc:
        print(f"Could not reach TokenHub securely ({type(exc.reason).__name__}). Check network and CA certificates.", file=sys.stderr)
        return 1
    except (json.JSONDecodeError, UnicodeDecodeError):
        print("TokenHub returned a response that was not valid JSON.", file=sys.stderr)
        return 1

    models = payload.get("data") if isinstance(payload, dict) else None
    if not isinstance(models, list):
        print("The response did not contain a model list.", file=sys.stderr)
        return 1

    print(f"Model records: {len(models)}")
    selected = [model for model in models if isinstance(model, dict) and (args.model is None or model.get("id") == args.model)]
    if args.model and not selected:
        print(f"Model ID not found: {args.model}", file=sys.stderr)
        return 3
    for model in selected:
        print(f"{model.get('id', '<missing id>')}\t{model.get('status', '<missing status>')}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

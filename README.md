# Mock two TokenHub model calls with one OpenAI SDK client

Use the OpenAI Python SDK to check how your application switches between Hy4 flash and DeepSeek V4.1 Flash. Both requests use the same client, base URL, and prompt. Only the `model` field changes.

The SDK builds real Chat Completions request objects. A local mock intercepts them and supplies simulated responses. After installing the packages, you can run the example offline without a TokenHub account, API key, or billing setup.

## 1. Install the SDK

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install "openai==3.65.0" "httpx2==2.18.0"
```

On Windows PowerShell, activate the environment with `.venv\Scripts\Activate.ps1`. The example was checked with Python 3.14.2.

## 2. Run both model IDs through one client

Save this as `mock_tokenhub.py`. The mock checks the outgoing endpoint and message payload before returning a fixed response. The SDK sends the request through `MockTransport`, which never opens a network connection.

```python
import argparse
import json

from httpx2 import Client, MockTransport, Response
from openai import APIStatusError, OpenAI

BASE_URL = "https://tokenhub-intl.tencentcloudmaas.com/v1"
MODELS = ("hy4-flash", "deepseek-v4.1-flash")
MESSAGES = [{"role": "user", "content": "Reply with only the word READY."}]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--simulate-service-error", action="store_true")
    args = parser.parse_args()

    def mock_response(request):
        body = json.loads(request.content)
        model = body["model"]
        assert request.method == "POST"
        assert str(request.url) == f"{BASE_URL}/chat/completions"
        assert body["messages"] == MESSAGES
        assert model in MODELS

        if args.simulate_service_error and model == MODELS[1]:
            return Response(400, json={
                "error": {
                    "code": "401006",
                    "message": "Simulated service ID mismatch",
                    "type": "gateway_error",
                },
            })

        return Response(200, json={
            "id": "chatcmpl-local-mock",
            "object": "chat.completion",
            "created": 0,
            "model": model,
            "choices": [{
                "index": 0,
                "message": {"role": "assistant", "content": "READY"},
                "finish_reason": "stop",
            }],
        })

    transport = MockTransport(mock_response)
    with OpenAI(
        api_key="local-mock-placeholder",
        base_url=BASE_URL,
        http_client=Client(transport=transport),
        max_retries=0,
    ) as client:
        for model in MODELS:
            result = {"source": "local_mock", "model": model}
            try:
                response = client.chat.completions.with_raw_response.create(
                    model=model,
                    messages=MESSAGES,
                )
                completion = response.parse()
                result.update(http=response.status_code, text=completion.choices[0].message.content)
            except APIStatusError as exc:
                result.update(http=exc.status_code, error_code=exc.code)
            print(json.dumps(result))


if __name__ == "__main__":
    main()
```

```bash
python mock_tokenhub.py
```

The following output comes from the local mock.

```jsonl
{"source": "local_mock", "model": "hy4-flash", "http": 200, "text": "READY"}
{"source": "local_mock", "model": "deepseek-v4.1-flash", "http": 200, "text": "READY"}
```

## 3. Try the error path

```bash
python mock_tokenhub.py --simulate-service-error
```

The first mock call still succeeds. The second shows how to capture both the HTTP status and the platform error code from an SDK exception.

```jsonl
{"source": "local_mock", "model": "hy4-flash", "http": 200, "text": "READY"}
{"source": "local_mock", "model": "deepseek-v4.1-flash", "http": 400, "error_code": "401006"}
```

This exercise verifies request construction, switching model IDs, response parsing, and error handling. A live call is needed to verify that a specific inference service accepts requests for your account.

## If you later connect to TokenHub

Use a regular TokenHub API key through `TOKENHUB_API_KEY`, remove the mock HTTP client, and verify that both inference services show **Running** in the Singapore console. Pass the regular key explicitly as `api_key=os.environ["TOKENHUB_API_KEY"]` after importing `os`. Check available quota and billing before sending requests. The existing [model-list script](list_models.py) can look up catalog IDs once you have a key. [API setup](https://www.tencentcloud.com/document/product/1300/78941) · [Model IDs and supported protocols](https://www.tencentcloud.com/document/product/1300/80632)

| Live API result | Where to look |
| --- | --- |
| `401006` | Compare the request's `model` value with the service ID in **Online Inference**, then check the service status. |
| HTTP 401 | Check the regular key, its validity, and the region in the base URL. |
| HTTP 402 | Check service activation, trial quota, and billing status. |
| HTTP 429 | Reduce request frequency and follow `Retry-After` when present. |

See the [TokenHub error reference](https://www.tencentcloud.com/document/product/1300/82348) for the full status and code mapping. The [TokenHub product page](https://www.tencentcloud.com/act/pro/tokenhub?fromSource=intl.25923849.25923849.25923849&utm_medium=cpc&utm_id=intl.25923849.25923849.25923849) lists access options and includes GitHub campaign tracking.

This repository uses a personal GitHub account to publish educational and promotional examples for Tencent Cloud.

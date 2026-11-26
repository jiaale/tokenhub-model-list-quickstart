# Discover TokenHub models before your first inference request

Use a **regular Tencent Cloud TokenHub API key** to list model IDs and their current status in the Singapore region. This is a small, reproducible check before you configure an application or choose a model for inference.

**Scope:** This guide checks `GET /v1/models`. It does not send a prompt, activate a model, claim a trial, purchase a plan, or verify that inference is available to your account.

## What you need

- A Tencent Cloud account with a regular TokenHub API key in the Singapore region. Create or manage one in the [API Key console](https://console.tencentcloud.com/tokenhub/apikey).
- Python 3.10 or later. The script uses only the standard library.
- Network access to `https://tokenhub-intl.tencentcloudmaas.com`.

**Do not use a Personal Token Plan key** (often prefixed `sk-tp-`) for this request. Token Plan is a separate subscription and endpoint route for supported AI tools. See the [official Token Plan overview](https://www.tencentcloud.com/document/product/1300/81315) if that is what you intend to use.

## Run the check

Clone this repository, then enter the key through a hidden prompt:

```bash
python3 list_models.py --prompt-key --model hy4-flash
```

Alternatively, if your shell already has `TOKENHUB_API_KEY` set, omit `--prompt-key`. To inspect every returned model ID and status:

```bash
python3 list_models.py --prompt-key
```

The script sends a Bearer header to the [Singapore TokenHub API domain](https://www.tencentcloud.com/document/product/1300/78941) and parses the JSON response. It prints the number of entries and each selected model's `id` and `status`. It never prints the key or the raw error response.

Do not put the key in a command argument, commit it, or share it in an issue. The hidden prompt avoids storing the key in shell history.

## What we observed

On **November 26, 2026**, one regular API key received **HTTP 200** from the Singapore `GET /v1/models` endpoint. The response contained **121 model records**; `hy4-flash` appeared with status `online`. This is a dated observation, not a permanent model catalog or a guarantee that generation is enabled for every model or account.

```text
Model records: 121
hy4-flash    online
```

The [official API instructions](https://www.tencentcloud.com/document/product/1300/78941) describe the authenticated model-list endpoint and the meaning of model IDs. Check the [current language-model API documentation](https://www.tencentcloud.com/document/product/1300/80632) and your console before attempting inference. Model activation, trial quota, billing, and supported protocols are separate checks.

## How to interpret the result

| Result | Next check |
| --- | --- |
| `hy4-flash\tonline` | The platform listed this model as online. Check activation, quota, billing, and the intended inference protocol before sending a prompt. |
| Model absent or not `online` | Verify the region and current model ID in the console and official model list. |
| HTTP 401 | Check that the Bearer key is a valid regular API key for this endpoint. Do not paste it into an issue. |
| TLS certificate error | Restore your system or Python CA certificates. Do not disable certificate verification. |

For a different region, use the domain documented for that region. Do not mix a key, region, and endpoint from different configurations.

## Next step

If you need application API access, review [TokenHub's product page](https://www.tencentcloud.com/act/pro/tokenhub?fromSource=intl.25923849.25923849.25923849&utm_medium=cpc&utm_id=intl.25923849.25923849.25923849) and the official [API usage instructions](https://www.tencentcloud.com/document/product/1300/78941). The product link contains GitHub-channel campaign attribution; it is not an API endpoint. Confirm your account's activation, free resources, and billing settings before making generation calls.

## Maintainer and test status

This repository is maintained on a personal GitHub account for Tencent Cloud developer education and promotion. It is not an official support channel. The model-list request above was tested on November 26, 2026; a live inference request and third-party tool integration were **not** tested for this guide. Please report documentation issues without sharing keys, account IDs, or unredacted responses.

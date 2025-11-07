# Project Overview & Suggested Implementation Plan (Draft)

> **This is a living document** that evolves as we learn, experiment, and make decisions based on new information. Expect frequent updates as the project progresses.

> **Note:** This plan now focuses on a single path: stand up one open-weight model on Modal, wire a simple test interface, and learn from the results.

## Plain-English Game Plan
1. **Get the GLM‑4‑9B chat model onto Modal.**
2. **Deploy it with vLLM on an A10G GPU.**
3. **Smoke-test the Modal endpoint with curl/Postman.**
4. **Compare responses against Claude/GPT inside a sandbox toggle.**
5. **Publish a simple web UI (HTML → Next.js) and keep Claude/GPT as fallback.**

## Step-by-Step Checklist
1. **Get the GLM‑4‑9B chat model onto Modal.**  
   - Log into Hugging Face, accept the GLM‑4 license, create a **Read** token.  
   - `pip install modal` → `modal token new`.  
   - `modal volume create glm-weights`.  
   - Download: `export HF_TOKEN="paste"` then  
     `wget --header "Authorization: Bearer $HF_TOKEN" https://huggingface.co/THUDM/GLM-4-9B-Chat-1M-GGUF/resolve/main/glm-4-9b-chat-1m-q4_k_m.gguf`.  
   - Upload: `modal volume put glm-weights glm-4-9b-chat-1m-q4_k_m.gguf glm-4.gguf`.
2. **Deploy it with vLLM on an A10G GPU.**  
   - Save `app.py` from the snippet below (loads `/model/glm-4.gguf`, serves `/v1/chat/completions`).  
   - `modal deploy app.py` (use A10G, `scaledown_window` defaults keep costs down).  
   - Confirm Modal shows the app running with a public URL.
3. **Smoke-test the Modal endpoint with curl/Postman.**  
   - `curl https://.../v1/chat/completions -H "Content-Type: application/json" -d '{"model":"glm-4-9b-chat","messages":[...]}'`.  
   - Check latency, response format, and cost in the Modal dashboard.
4. **Compare responses against Claude/GPT inside a sandbox toggle.**  
   - Update your local sandbox to route prompts through either Modal or Claude/GPT (simple dropdown).  
   - Run SQLite edits, research summaries, long-context prompts; note quality gaps.
5. **Publish a simple web UI and keep Claude/GPT fallback.**  
   - Start with a static HTML page that calls the Modal REST endpoint.  
   - Promote the fetch logic into a lightweight Next.js page when ready.  
   - Gate the Modal path behind a feature flag in production, keeping Claude/GPT as instant fallback.

```python
import modal
from modal import App, Image, Volume

app = App("glm")
volume = Volume.from_name("glm-weights")
image = (
    Image.from_registry("nvidia/cuda:12.8.0-devel-ubuntu22.04", add_python="3.12")
    .entrypoint([])
    .pip_install(
        "vllm==0.10.2",
        "huggingface_hub[hf_transfer]==0.25.2",
        "flashinfer-python==0.3.1",
        "torch==2.8.0"
    )
)


@app.function(gpu="A10G", image=image, volumes={"/model": volume}, timeout=60 * 15)
@modal.web_server(port=8000)
def serve():
    import subprocess

    cmd = [
        "vllm",
        "serve",
        "/model/glm-4.gguf",
        "--tokenizer",
        "THUDM/glm-4-9b-chat-1m",
        "--served-model-name",
        "glm-4-9b-chat",
        "--tensor-parallel-size",
        "1",
        "--host",
        "0.0.0.0",
        "--port",
        "8000",
    ]

    process = subprocess.Popen(cmd)
    try:
        process.wait()
    finally:
        if process.poll() is None:
            process.terminate()
```

## Current vs Target Architecture

**Current:** `User → Next.js → Claude/GPT APIs → Response`
**Target:** `User → Next.js → [Route Choice] → Claude/GPT APIs OR Modal + Open-Weight Model → Response`

## Build-in-Public Strategy
Document everything - successes, failures, debugging sessions. Share cost transparency, performance metrics, and lessons learned. Engage Modal team and course community for feedback and validation.

---

*Note: This plan will change frequently as we gather real-world data and make informed decisions. The focus is learning and experimentation, not production optimization.*
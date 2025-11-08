import modal

# Create the Modal app
app = modal.App("qwen-vllm-service")

# Reference the volume we created
volume = modal.Volume.from_name("qwen-model-vol")

# Create the container image with vLLM and CUDA support
image = (
    modal.Image.from_registry("nvidia/cuda:12.8.0-devel-ubuntu22.04", add_python="3.11")
    .pip_install(
        "torch==2.4.0", 
        extra_index_url="https://download.pytorch.org/whl/cu121"  # CUDA PyTorch build
    )
    .pip_install(
        "vllm==0.10.1.1",  # Ben's version that works
        "transformers",
        "fastapi",
        "uvicorn[standard]",
        "httpx",
    )
)

@app.function(
    gpu="A10G",  # A10G GPU with 24GB VRAM
    image=image,
    volumes={"/models": volume},  # Mount our model volume at /models
    timeout=60 * 20,  # 20 minute timeout
)
@modal.web_server(port=8000, startup_timeout=300)
def serve():
    """
    Start vLLM server pointing at our uploaded model in /models/model
    Serves OpenAI-compatible API at /v1/chat/completions
    """
    import subprocess

    # vLLM command - serve directly on port 8000
    cmd = [
        "vllm", "serve", "/models/model",
        "--served-model-name", "qwen3-4b",
        "--host", "0.0.0.0",
        "--port", "8000",
        "--tensor-parallel-size", "1",
        "--max-model-len", "32768",
        "--gpu-memory-utilization", "0.9",
        "--enable-chunked-prefill",
        "--enforce-eager",
    ]

    print(f"Starting vLLM with command: {' '.join(cmd)}")
    # Start vLLM in background and return immediately (Modal's expected pattern)
    subprocess.Popen(cmd)

if __name__ == "__main__":
    # For local testing
    print("Use 'modal serve src/vllm_service.py' to start the service")


## Step 1: Modal Setup - What We Did

### Basic Concept
• Downloaded an AI model (Qwen3-4B) from the internet to our computer
• Uploaded it to Modal's cloud storage so a GPU can access it
• Deployed it on a rented GPU that answers questions

**Model weights?**
• The "brain" of the AI - numbers that define how it thinks
• Stored in .safetensors files (8GB total, split into 3 files)
• Once trained, these numbers are frozen - they don't change

**What is a Modal volume?**
• Cloud storage that stays there between runs
• Like a hard drive attached to any GPU we rent
• Saves us from re-uploading 8GB every time

**What is vLLM?**
• Python library that makes the model run fast on GPUs
• Handles the heavy lifting: tokenizing questions, running inference
• Alternative would be writing all that GPU code ourselves

**What is VRAM?**
• The GPU's super-fast memory (24GB on our A10G)
• Model weights get loaded here once, then everything is lightning fast
• If this fills up, the model crashes

**What happens when I ask a question?**
1. My text gets turned into numbers (tokens)
2. vLLM feeds these through the loaded model weights
3. GPU calculates the most likely next words
4. Answer comes back as text

**Cold vs Warm starts**
• First request: 84 seconds (loading model into VRAM)
• Follow-up requests: 1-2 seconds (model already loaded)
• If idle too long, container shuts down and we're back to cold start

### Current Status
• Model deployed at: https://bradwmorris--qwen-vllm-service-serve.modal.run
• Costs ~$1/hour when running
• Ready for RAG integration with ChromaDB

### Quick Deploy & Test Commands
```bash
# Navigate to project and activate environment
cd qwen_bot
source venv/bin/activate

# Deploy the service
modal deploy src/vllm_service.py

# Test with a fun question
curl -X POST "https://bradwmorris--qwen-vllm-service-serve.modal.run/v1/chat/completions" \
  -H "Content-Type: application/json" \
  -d '{"model": "qwen3-4b", "messages": [{"role": "user", "content": "What is the capital of France? - Silly, incorrect answers only"}], "max_tokens": 100}'
``` 

---

## Key Technical Learnings (From Deep-Dive Session)

### Understanding the AI Stack
After working through this step, I had a detailed conversation with Grok to really understand what's happening under the hood. Here are the core insights:

**Model Components:**
• `.safetensors` files = the AI's learned knowledge (4B numerical parameters)
• `tokenizer.json` = translator between text and numbers the model understands
• `config.json` = blueprint telling the system how the model is structured

**Hardware Reality:**
• **VRAM** = GPU's physical memory chips where model weights load once
• **CUDA kernels** = Nvidia's optimized C++ code that tells GPU how to do math
• **Cold start** = loading 8GB from volume into VRAM (84 seconds)
• **Warm inference** = weights already loaded, just pure computation (1-2 seconds)

### The Five Ways to Run Open Source Models

Through our discussion, I learned there are really five main approaches:

1. **Raw Local** - Own an H100, download weights to local SSD, run vLLM directly
   - Pros: Complete control, fastest inference, no cloud costs
   - Cons: $30k+ upfront, power/cooling, managing drivers

2. **Easy Wrappers** - Tools like Ollama for local use
   - Pros: One-click setup, no code needed
   - Cons: Limited scaling, can't handle production load

3. **Docker + Rented GPU** - Build container, deploy to AWS/cloud
   - Pros: Portable, you control everything
   - Cons: Managing infrastructure, kernel mismatches, manual scaling

4. **Managed Platforms** - Modal, Replicate (our choice)
   - Pros: Serverless, auto-scaling, no sysadmin
   - Cons: Less control, vendor lock-in

5. **Cloud Notebooks** - Colab, Codespaces
   - Pros: Free tier available, good for experimentation
   - Cons: Sessions expire, not production-ready

### Why Modal Made Sense

**What Modal Abstracts Away:**
• Driver installation and CUDA kernel matching
• Container orchestration and image building  
• Volume mounting and persistence
• GPU rental and auto-shutdown
• Load balancing and scaling

**The Alternative Reality:**
Without Modal, I'd be SSH-ing into EC2, installing nvidia-drivers, debugging CUDA mismatches, and manually uploading 8GB every time I redeployed. Modal turns that into: `modal deploy` → get URL.

**Cost Reality Check:**
• Modal GPU: ~$1/hour, auto-shuts when idle
• Raw H100 purchase: $30k+ upfront + power + cooling
• AWS EC2 with GPU: Similar hourly cost but way more setup

### The Inference Flow (Simplified)

1. **Input:** "The cat sat on the"
2. **Tokenizer:** Converts to number tokens [101, 345, 678, 90, 5]
3. **GPU Math:** Multiplies tokens against 4B weight parameters in VRAM
4. **CUDA Kernels:** Nvidia's optimized code does thousands of calculations in parallel
5. **Output:** Highest probability token (say "mat" = token 23)
6. **Tokenizer:** Converts back to text: "mat"
7. **Result:** "The cat sat on the mat"

All of this happens in ~1 second once the model is warm in VRAM.

### Biggest Surprise

The biggest learning was understanding that the "AI" isn't magic - it's just frozen math (weights) + fast hardware (GPU) + optimized instructions (kernels). Modal's value isn't providing better AI - it's eliminating all the infrastructure headaches so you can focus on the actual application logic.
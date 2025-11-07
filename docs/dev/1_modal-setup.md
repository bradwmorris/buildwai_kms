# Step 1: Get GLM-4-9B Model onto Modal

## What and Why
We need to download a smart AI model (GLM-4-9B) and upload it to Modal's cloud service. This is like downloading a large file and putting it in cloud storage so our app can use it later. This is the foundation for our course bot.

## Steps Overview
1. Set up accounts and permissions
2. Download the model file 
3. Upload to Modal cloud storage

## Steps
1. **Set up Hugging Face account**
   - Go to huggingface.co and create account
   - Accept GLM-4 license at: https://huggingface.co/THUDM/GLM-4-9B-Chat-1M-GGUF
   - Create Read token: Settings → Access Tokens → New Token (Read role)

2. **Set up Modal account**
   - Install Modal: `pip install modal`
   - Create account: `modal token new`
   - Create storage space: `modal volume create glm-weights`

3. **Download and upload model**
   - Save your Hugging Face token: `export HF_TOKEN="your_token_here"`
   - Download model (6GB file): `wget --header "Authorization: Bearer $HF_TOKEN" https://huggingface.co/THUDM/GLM-4-9B-Chat-1M-GGUF/resolve/main/glm-4-9b-chat-1m-q4_k_m.gguf`
   - Upload to Modal: `modal volume put glm-weights glm-4-9b-chat-1m-q4_k_m.gguf glm-4.gguf`
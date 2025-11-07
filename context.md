# Project Context

## What I'm Doing
I have Modal credits and want to experiment with self-hosting AI models. I'm curious if this could work as an alternative to paying for Claude/GPT APIs in my knowledge management app.

## Why I'm Doing This
- **Learning**: Want to understand how model hosting works
- **Independence**: Less reliance on external API providers  
- **Cost exploration**: See if self-hosting could be cheaper
- **Build-in-public**: Document the process for educational content

## What I'm Building Right Now
- **Core target:** Build a course bot that ingests workshop transcripts into ChromaDB and lets students interact with them via an open-weight model (GLM‑4‑9B Q4) on Modal.
- **Course context:** "Building AI Apps: DS and SWE from First Principles" (https://maven.com/hugo-stefan/building-ai-apps-ds-and-swe-from-first-principles)
- **Why Modal:** I already have $2,500 in credits and support from their team.
- **Outcome:** Students can query workshop wikis through a chat interface powered by the self-hosted model.

## Plan in Plain English
1. **Grab the GGUF weights from Hugging Face** (sign in, accept the license, make a read token, and use `wget` with that token to pull the ~6 GB file).
2. **Upload that file into a Modal volume** so the GPU can load it quickly.
3. **Deploy the provided `app.py` script** on an A10G GPU with vLLM.
4. **Build ChromaDB ingestion** for workshop transcripts/wikis.
5. **Create chat interface** that queries ChromaDB + open-weight model for student interactions.
6. **Later:** Integrate learnings back into main knowledge management app.

## Key Constraints  
- **User is technical beginner** - keep ALL explanations extremely simple and concise
- **Communication style** - Short responses (1-3 sentences), no jargon, step-by-step approach
- $2,500 Modal credits available for experimentation
- This is primarily for learning and testing, not immediate production use
- Focus on getting something working rather than perfect optimization

---

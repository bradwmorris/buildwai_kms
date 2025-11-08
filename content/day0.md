# Day 0: Project Setup & Planning

## Context: What I'm doing
/Users/bradleymorris/Desktop/dev/BUILDWAI_KMS/context.md

Day0 is project setup. Note - I do not have a background in software engineering, I'm relying heavily on coding agents to help me battle through a lot of the work - so if you're anti-agent or comfortable/ahppy with your current workflow, feel free to skip ahead to day1.  

## Day0 - Timeline

### 1. Project Setup & Documentation
• Opened Cursor with Claude Code, Codex, and separate Droid agent
• Set up simple project folder structure and Git repository
**I'm doing 80%+ communication with SuperWhisper** 

**File Structure Created:**
```
BUILDWAI_KMS/
├── content/           # Daily progress logs (day0.md, day1.md)
├── docs/             # Project documentation
│   ├── agent_kickstart.md    # Simple agent instructions
│   ├── project-overview.md   # Living implementation plan
│   └── dev/                  # Step-by-step guides
└── context.md        # High-level project goals
```

**Documentation Process Established:**
• Created rules to force simple explanations (agents always overcomplicate)
• Required agents to read context documents before starting work
• Established git branch-first workflow
• Set communication rules: 1-3 sentences max, no jargon, step-by-step

### 2. Project Planning & Research (lots of Back-and-Forth)
• Spent hours across multiple agents refining the project approach
• Researched Modal + vLLM + ChromaDB architecture
• Found Ben's proven RAG architecture to copy
• Decided on model selection through extensive discussion
• I really like Grok voice - so I'll often get Codex to create me a debrief, then go for a walk or do something else with Grok (unhinged mode), to ensure i understand what I'm doing.

**Model Selection Journey:**
**Original idea:** GLM 9 billion parameter model  
**Final decision:** Qwen3-4B-Instruct-2507

**Why we switched:**
• Fits comfortably on A10G GPU (24GB VRAM)  
• Better starting point - lots of Modal documentation exists
• Ben's prototype used the same model (proven approach)
• Easier to download locally (4GB vs 9GB - wanted to see weight files)

**Architecture Decision:**
• Manual route chosen over easy route
• Download model to local computer first, then upload to Modal
• Educational value over convenience (wanted hands-on understanding)

## 5-Step Implementation Plan Development

### Step 1: Learn Modal Fundamentals
**What:** Manually download/upload Qwen3-4B model to understand volumes
**Why:** Need to understand how Modal volumes work before building RAG system
**Key learning:** Modal volumes, large file handling, vLLM deployment

### Step 2: Deploy vLLM Service  
**What:** Deploy vLLM on A10G GPU using uploaded model from volume
**Why:** Get basic inference working before adding RAG complexity
**Key learning:** GPU deployment, vLLM configuration, API endpoints

### Step 3: Copy Ben's RAG Setup
**What:** ChromaDB + embeddings for workshop transcripts
**Why:** Proven architecture reduces risk, focus on learning not inventing
**Key learning:** Document embedding, vector search, ChromaDB

### Step 4: Build Simple Text Chat Interface
**What:** Remove voice components from Ben's frontend, keep chat logic
**Why:** Text-only is simpler, focus on RAG functionality not UI complexity
**Key learning:** Frontend integration, API routing

### Step 5: Test RAG System
**What:** Compare RAG responses vs Claude/GPT responses
**Why:** Validate the experiment - is self-hosted worth the complexity?
**Key learning:** Performance metrics, cost analysis, quality comparison

## Technical Architecture Decided

**Reference:** Ben's Modal voice bot (https://github.com/modal-projects/open-source-av-ragbot)
**Current:** User → Next.js → Claude/GPT APIs → Response  
**Target:** User → Next.js → [Route Choice] → Modal RAG System OR Claude/GPT APIs → Response

**Modal Services:**
• vLLM inference server (Qwen3-4B on A10G GPU)
• ChromaDB embedding service (all-minilm-l6-v2)
• Simple web interface (text-only chat)

## Ready for Step 1
• Project structure established
• Process documentation complete  
• 5-step plan finalized
• Model selection confirmed: Qwen3-4B-Instruct-2507
• Ready to learn Modal fundamentals

## Beginner Questions & Answers

### 1. What is Hugging Face? Can I download model weights directly?
**Simple answer:** Hugging Face is like GitHub but for AI models. It's a free website where people share trained AI models. Yes, you can download model weights directly to your computer using their CLI tool or web interface.

### 2. What is Modal? How does it work? Do they own the GPUs?
**Simple answer:** Modal rents GPUs from cloud providers (like AWS) and makes them super easy to use. You write Python code, they handle the complicated GPU stuff. They don't own GPUs - they're the middleman that makes GPU rental simple.

### 3. What is Qwen3-4B-Instruct? Is it free? Who made it?
**Simple answer:** Qwen3-4B is an open-source AI model made by Alibaba Cloud. The "4B" means 4 billion parameters (brain connections). "Instruct" means it's trained to follow instructions. It's completely free to use and modify.

### 4. What is ChromaDB? Is it good for my knowledge system?
**Simple answer:** ChromaDB is a database that stores documents and finds similar ones quickly. Perfect for knowledge systems - you feed it course content, it helps the AI find relevant information when answering questions.

### 5. What is an A10G GPU? How's it different from H100? Will it run Qwen3-4B?
**Simple answer:** A10G is a mid-range GPU with 24GB memory, costs ~$1/hour. H100 is high-end with 80GB, costs ~$3/hour. A10G is perfect for Qwen3-4B (only needs ~8GB) - no point paying for overkill.
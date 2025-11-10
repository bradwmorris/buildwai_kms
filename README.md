# Building an AI Knowledge Management System

Open-source RAG system for [Hugo & Stefan's LLM course](https://maven.com/hugo-stefan/building-llm-apps-ds-and-swe-from-first-principles) students. Building in public, documenting everything.

## What We're Building

**Goal:** Replace Claude/GPT APIs with self-hosted Qwen3-4B + ChromaDB for course Q&A

**For:** Course students asking questions about workshop transcripts, Discord discussions, and course materials

**Why:** Learn open-source models, use Modal credits, build something useful for the community

## 7-Step Plan

1. **Modal fundamentals** - Download/upload Qwen3-4B model weights
2. **vLLM deployment** - Get inference running on A10G GPU  
3. **ChromaDB setup** - Backend database for course content
4. **Text chat interface** - Next.js frontend with hybrid routing
5. **Evaluation system** - Pydantic Logfire for performance tracking
6. **Voice capabilities** - Pipecat integration for voice chat
7. **Content scaling** - Discord Q&A, notebooks, automated refresh

## Tech Stack

- **Model:** [Qwen3-4B-Instruct-2507](https://huggingface.co/Qwen/Qwen3-4B-Instruct-2507) (4B parameters)
- **Infrastructure:** [Modal](https://modal.com) + vLLM + A10G GPU
- **RAG:** ChromaDB + all-minilm-l6-v2 embeddings
- **Frontend:** Next.js (planned)
- **Observability:** Pydantic Logfire (planned)
- **Voice:** Pipecat framework (planned)

## Quick Start

1. **Understand the plan:** Read [docs/project-overview.md](docs/project-overview.md)
2. **Follow along:** Daily progress in [content/](content/) folder
3. **Watch videos:** Links in each day's blog post
4. **Course context:** [Maven course link](https://maven.com/hugo-stefan/building-llm-apps-ds-and-swe-from-first-principles)

## Project Structure

```
├── content/          # Daily build-in-public blog posts
├── docs/            # Technical documentation & plans
├── qwen_bot/        # Modal deployment code
└── README.md        # This overview
```

---

*Educational project documenting the journey from API dependency to self-hosted AI.*
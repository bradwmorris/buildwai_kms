# Open Weight Model Prototype

Migrating from Claude/GPT APIs to self-hosted open-weight model on Modal.

## Goal
Replace API dependencies with GLM-4-9B hosted on Modal while documenting the journey publicly.

## Quick Start
1. Read [project-overview.md](./project-overview.md) for full context
2. Check [content/build-in-public.md](./content/build-in-public.md) for updates
3. Follow progress on Twitter #BuildInPublic

## Status
🚧 **Planning Phase**

## Structure
- `docs/` - Technical documentation  
- `src/` - Modal app and integration code
- `content/` - Build-in-public content

## Tech Stack
- **Model**: GLM-4-9B GGUF (~6GB)
- **Platform**: Modal + vLLM + A10G GPU
- **Target**: <$10/month vs $25-50 API costs

*Educational project - APIs likely better for small production use.*
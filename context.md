# Project Context

## What I'm Doing
Building a knowledge management system and chat interface for a course I'm assisting - 'Building with AI applications'. It will ingest Course Workshops and supplementary material; students can then interact with the knowledge management system as a learning companion. Open Source Model + Modal hosting + Next.js frontend.

I'm also building local, knowledge management software - ra-h.app - so this is an opportunity to prototype integrating my own local models into the application to increase security and soverignty for users (rather than relying on vendor api's).

I'm a beginner - no background in software engineering. Learning for me = get something live first then work backwards to understand how it actually works, kinda gnarly, but works for me.

By building in public and documenting everything, I'm forcing myself to ask dumb questions, actually understand what i'm doing - hopefully can help others.

## Why I'm Doing This
- **Learning**: Want to understand how model hosting works
- **Modal credits**: I have a shit tonne of modal credits that I want to use
- **Independence**: Less reliance on external API providers  
- **Cost exploration**: See if self-hosting could be cheaper
- **Build-in-public**: Document the process for educational content
- **Interest in Open Source model** Open source models getting very good: https://www.interconnects.ai/p/kimi-k2-thinking-what-it-means

## What I'm Building Right Now
- **Core target:** Build a course bot using Ben's proven RAG architecture - Qwen3-4B-Instruct-2507 + vLLM + ChromaDB for workshop transcripts.
- **Architecture reference:** https://github.com/modal-projects/open-source-av-ragbot (removing voice components)
- **Course context:** "Building AI Apps: DS and SWE from First Principles" (https://maven.com/hugo-stefan/building-ai-apps-ds-and-swe-from-first-principles)
- **Why Modal:** I already have $2,500 in credits and support from their team.
- **Outcome:** Students can query workshop wikis through a chat interface powered by the self-hosted model.

## Plan in Plain English
1. **Clone Ben's vLLM setup** from his open-source RAG bot repo.
2. **Deploy Qwen3-4B model** with vLLM on A10G GPU (no manual downloads needed).
3. **Build ChromaDB ingestion** for workshop transcripts/wikis.
4. **Create simple text chat interface** (skip voice components from Ben's original).
5. **Test the RAG system** with course content queries.
6. **Later:** Integrate learnings back into main knowledge management app.

## Key Constraints  
- **User is technical beginner** - keep ALL explanations extremely simple and concise
- **Communication style** - Short responses (1-3 sentences), no jargon, step-by-step approach
- $2,500 Modal credits available for experimentation
- This is primarily for learning and testing, not immediate production use
- Focus on getting something working rather than perfect optimization

---
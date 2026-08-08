# Design Rules

This repository contains evidence-based skills and principles for product design, synthesizing over 200+ rules from a vast corpus of behavioral psychology theories, books, and digital concepts. 

## Quick Start
1. Open [`DESIGN_RULES.md`](DESIGN_RULES.md) to explore the principles.
2. Use the **Quick Reference Card** at the top of the file for a summary of the most critical rules.
3. Review the AI prompt templates in the `prompts/` directory to seamlessly integrate these rules into your workflow.

## Usage with AI
You can pass the `DESIGN_RULES.md` directly as context to AI coding assistants or LLMs. 

Use this snippet in your prompt:
```
CONTEXT: I'm designing [feature/flow] for [product type]. Target user: [persona]. Goal: [business + user goal].

APPLY THESE RULES:
- [Relevant rule numbers, e.g., 1.1, 2.1, 3.1, 7.1]

GIVE ME:
1. Specific implementation for [component]
2. Evidence-backed rationale
3. Ethical gate check
4. Metrics to track
5. AI prompt snippet for handoff to dev
```

## Regeneration Instructions
The `DESIGN_RULES.md` is generated automatically from a private research corpus using a Python script. If you have access to the raw corpus:

1. Ensure your raw JSON and Markdown files are in the expected directory structure.
2. Run `python extract_rules.py`.
3. The script will parse the corpus and regenerate the `DESIGN_RULES.md` file with the latest counts and categorized principles.

## Evidence Grading Standard
All principles extracted are tagged with grades:
- **Grade A**: Meta-analysis, robust replication.
- **Grade B**: Multi-study support or strong industry consensus.
- **Grade C**: Single study or niche application.

Read more in [`sources.md`](sources.md).

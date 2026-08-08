# design-rules

**Evidence-based design rules for product design — usable by humans and AI.**

One file for humans. One file for AI. 50+ curated skills with GitHub links.

---

## 📁 Files in This Repo

| File | Audience | Description |
|------|----------|-------------|
| [`DESIGN_RULES.md`](DESIGN_RULES.md) | AI, Researchers | 14 curated rules + 200+ raw appendix. Structured fields (Trigger, Action, Evidence, Pattern, Boundary, AI Prompt). |
| [`DESIGN_RULES_HUMAN.md`](DESIGN_RULES_HUMAN.md) | **Designers, PMs, Engineers** | **28 rules in plain English.** Cheat codes, checklists, memorizable. No jargon. |
| [`DESIGN_SKILLS_LINKS.md`](DESIGN_SKILLS_LINKS.md) | **Claude/AI Users** | **50+ curated skills** with GitHub links + ready-to-paste prompts. |
| [`extract_rules.py`](extract_rules.py) | Developers | Regenerates `DESIGN_RULES.md` from raw research corpus. |
| [`sources.md`](sources.md) | Researchers | Documents all 12 theories, 14 concepts, 11 books, 14 behavior maps, 25 B2B rules. |
| `prompts/` | AI Users | `design_review.md`, `feature_spec.md`, `weekly_review.md` — ready-to-paste AI prompts. |

---

## 🚀 Quick Start

### For Humans (Start Here)
```bash
cat DESIGN_RULES_HUMAN.md
```
**Memorize the 7 Cheat Codes** → Use checklists before shipping → Paste AI prompt when stuck.

### For AI (Claude, Cursor, Copilot)
```bash
cat DESIGN_RULES.md
```
Paste full file into AI context → Ask for implementation with evidence.

### For Skills (Claude Projects)
```bash
cat DESIGN_SKILLS_LINKS.md
```
Copy the "Quick Load" block → Paste into Claude Project instructions → Every chat auto-loads 50+ skills.

---

## 🎯 Usage with AI

### Option 1: Design Rules Context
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

### Option 2: Load Skills + Rules Together
```
Load these skills:
- design-rules: https://github.com/yourusername/design-rules
- shadcn/ui: https://github.com/shadcn-ui/ui
- Radix UI: https://github.com/radix-ui/primitives
- WCAG 2.2: https://github.com/w3c/wcag
- NN/g: https://www.nngroup.com/articles/

Context: I'm designing [feature] for [product].
Output: Implementation + Evidence + Accessibility + Dev Handoff
```

---

## 🔬 Evidence Grading Standard

| Grade | Standard | Examples |
|-------|----------|----------|
| **A** | Meta-analysis + replication | 3-tap value, streak+repair, recognition>recall, nudges, trust layers |
| **B** | Multiple solid studies | Peak-end delight, ethical scarcity, 3 trust layers, scan-friendly writing |
| **C** | Single study / theory | Specific button labels, exact color ratios, micro-delight timing |

All rules tagged with grade in `DESIGN_RULES.md`.

---

## 🔄 Regeneration

The `DESIGN_RULES.md` is generated from a private research corpus:

```bash
# 1. Place raw corpus in expected structure (see sources.md)
# 2. Run extraction
python extract_rules.py

# Output: DESIGN_RULES.md (updated counts, categorized principles)
```

---

## 📚 Sources

See [`sources.md`](sources.md) for full documentation:
- **12 Theories:** SDT, Dual Process, Prospect Theory, Habit Loop, Hook Model, etc.
- **14 Digital Concepts:** Online Trust, Digital Motivation, Digital Attention, etc.
- **11 Books:** Thinking Fast & Slow, Atomic Habits, Hooked, Nudge, Influence, Drive, etc.
- **14 Behavior Maps:** Trigger taxonomies, outcome matrices, pattern libraries
- **25 B2B UX Rules:** NN/g, Baymard, CXL best practices

---

## 🛠️ Skills Included (via DESIGN_SKILLS_LINKS.md)

| Category | Count | Examples |
|----------|-------|----------|
| Component Libraries | 9 | shadcn/ui, Radix UI, Headless UI, Ark UI, Base UI |
| Design Tokens | 6 | Style Dictionary, Tokens Studio, Specify, Theme UI |
| Accessibility | 6 | axe-core, WCAG 2.2, APG, Inclusive Components, Stark |
| Platform Guidelines | 6 | iOS HIG, Material 3, Fluent 2, Carbon, Polaris |
| UX Psychology | 8 | NN/g, Baymard, Growth.Design, Laws of UX, GoodUI |
| Performance | 5 | Core Web Vitals, Lighthouse CI, WebPageTest |
| Motion | 5 | Framer Motion, Motion One, Lottie, Rive |
| Handoff | 4 | Storybook, Chromatic, Figma DevMode, Specify |
| User Research | 5 | Maze, Optimal Workshop, Hotjar, Clarity, PostHog |

**Total: 50+ skills** with GitHub links + ready-to-paste Claude prompts.

---

## 📄 License

MIT License — see [`LICENSE`](LICENSE).

---

## 🤝 Contributing

1. Fork the repo
2. Add rules to the research corpus (not directly to DESIGN_RULES.md)
3. Run `python extract_rules.py`
4. Submit PR with regenerated `DESIGN_RULES.md`

See `CONTRIBUTING.md` for details (coming soon).

---

*Built from 12 theories × 14 digital concepts × 11 books × 14 behavior maps × 25 B2B rules = 200+ principles distilled to actionable rules.*

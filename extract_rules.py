#!/usr/bin/env python3
"""
Extract design rules from research corpus.
Usage: python extract_rules.py [--base-dir PATH] [--dry-run]
"""
import argparse
import json
import os
import re
import sys
from pathlib import Path

def parse_args():
    parser = argparse.ArgumentParser(description="Extract design rules from research corpus")
    parser.add_argument("--base-dir", type=Path, default=Path.cwd() / "hermes",
                        help="Base directory containing research corpus (default: ./hermes)")
    parser.add_argument("--dry-run", action="store_true",
                        help="Validate paths and show what would be processed without extracting")
    parser.add_argument("--output", type=Path, default=Path("DESIGN_RULES.md"),
                        help="Output file path (default: DESIGN_RULES.md)")
    return parser.parse_args()

# Categories for rule classification
CATEGORIES = {
    "1. ONBOARDING & FIRST 10 SECONDS": ["onboarding", "first", "hook", "attention", "initial", "sign up", "sign-up", "hero", "carousel", "value prop"],
    "2. HABIT FORMATION & RETENTION": ["habit", "retention", "loop", "reward", "dopamine", "streak", "cue", "craving", "routine", "investment", "repair", "freeze", "identity"],
    "3. DECISION ARCHITECTURE": ["decision", "choice", "architecture", "nudge", "bias", "framing", "heuristic", "decoy", "default", "loss aversion", "scarcity", "social proof", "reciproc", "commitment", "authority", "anchoring", "prospect theory"],
    "4. TRUST & CREDIBILITY": ["trust", "credibility", "social proof", "security", "assurance", "guarantee", "transparent", "pricing", "contact", "real", "authentic", "layered"],
    "5. ATTENTION & COGNITIVE LOAD": ["cognitive load", "attention", "memory", "recall", "recognition", "simplicity", "focus", "recognition", "recall", "chunking", "system 1", "system 2", "cognitive ease", "banner blindness"],
    "6. EMOTION & DELIGHT": ["emotion", "delight", "visceral", "reflective", "aesthetic", "joy", "celebration", "peak-end", "behavioral", "reflective", "curiosity", "drive", "autonomy", "mastery", "purpose"],
    "7. ETHICS & DARK PATTERN PREVENTION": ["ethic", "dark pattern", "manipulation", "harm", "facilitator", "deceptive", "fake", "confirmshaming", "forced continuity", "misdirection", "red line", "goodhart"],
}

def categorize(text: str) -> str:
    text_lower = text.lower()
    for cat, keywords in CATEGORIES.items():
        if any(kw in text_lower for kw in keywords):
            return cat
    return "8. OTHER PRINCIPLES"

def validate_paths(base_dir: Path) -> dict:
    """Check which source directories exist"""
    paths = {
        "papers": base_dir / "11 Research Papers",
        "behavior_maps": base_dir / "02 Behavioral Psychology",
        "books": base_dir / "12 Books",
        "master_atlas": base_dir / "02 Behavioral Psychology" / "MASTER-BEHAVIOR-ATLAS.md",
    }
    return {k: v.exists() for k, v in paths.items()}

def parse_json_papers(papers_dir: Path) -> list:
    extracts = []
    if not papers_dir.exists():
        return extracts

    for f in papers_dir.glob("*.json"):
        try:
            with open(f, 'r', encoding='utf-8') as file:
                data = json.load(file)
            # Handle double-encoded JSON
            if isinstance(data, str):
                data = json.loads(data)

            concept = data.get("concept", f.stem.replace("-Gemini", ""))

            # Consensus map
            for item in data.get("consensus_map", []):
                finding = item.get("finding", "")
                if finding:
                    extracts.append({
                        "source": f"Gemini: {concept}",
                        "content": finding,
                        "evidence": f"Grade A: {item.get('evidence', '')}",
                        "effect_size": item.get("effect_size", ""),
                        "category": categorize(finding + " " + concept)
                    })

            # Design principles
            for p in data.get("design_principles", []):
                principle = p.get("principle", "")
                if principle:
                    extracts.append({
                        "source": f"Gemini: {concept}",
                        "content": principle,
                        "evidence": f"Grade {p.get('evidence_grade', 'B')}: {p.get('supporting_sources', '')}",
                        "effect_size": "",
                        "example": p.get("digital_example", ""),
                        "caveat": p.get("caveats", ""),
                        "category": categorize(principle + " " + concept)
                    })

            # Empirical anchors
            for anchor in data.get("empirical_anchors", []):
                claim = anchor.get("claim", "")
                if claim:
                    extracts.append({
                        "source": f"Gemini: {concept}",
                        "content": claim,
                        "evidence": f"Grade A: {anchor.get('citation', '')} — {anchor.get('finding', '')}",
                        "effect_size": anchor.get("effect_size", ""),
                        "category": categorize(claim + " " + concept)
                    })
        except Exception as e:
            print(f"Warning: Error parsing {f}: {e}", file=sys.stderr)
    return extracts

def parse_behavior_maps(maps_dir: Path) -> list:
    extracts = []
    if not maps_dir.exists():
        return extracts

    for f in maps_dir.rglob("Behavior-Map.md"):
        try:
            with open(f, 'r', encoding='utf-8') as file:
                content = file.read()

            concept = f.parent.name.replace("-", " ").title()

            # Extract tables
            tables = {
                "Trigger Taxonomy": ["Trigger Type", "UI Element", "Psychological Principle"],
                "Outcome Probability Matrix": ["Behavior", "Likelihood", "Conditions"],
                "Product Pattern Library": ["Product", "Pattern", "Principle"],
            }

            for table_name, headers in tables.items():
                idx = content.find(table_name)
                if idx == -1:
                    continue
                table_start = content.find("|", idx)
                if table_start == -1:
                    continue
                table_end = content.find("\n\n", table_start)
                if table_end == -1:
                    table_end = len(content)
                table_text = content[table_start:table_end]
                lines = table_text.strip().split("\n")
                if len(lines) < 3:
                    continue
                header_parts = [h.strip() for h in lines[0].split("|") if h.strip()]
                for line in lines[2:]:
                    if "|" not in line:
                        continue
                    parts = [p.strip() for p in line.split("|") if p.strip()]
                    if len(parts) == len(header_parts):
                        row = dict(zip(header_parts, parts))
                        content_str = " | ".join(f"{k}: {v}" for k, v in row.items() if v)
                        if content_str:
                            extracts.append({
                                "source": f"Behavior Map: {concept}",
                                "content": f"{table_name} — {content_str}",
                                "evidence": "Grade B: Behavior map synthesis",
                                "category": categorize(content_str + " " + concept)
                            })
        except Exception as e:
            print(f"Warning: Error parsing {f}: {e}", file=sys.stderr)
    return extracts

def parse_books(books_dir: Path) -> list:
    extracts = []
    if not books_dir.exists():
        return extracts

    for f in books_dir.glob("*.md"):
        try:
            with open(f, 'r', encoding='utf-8') as file:
                content = file.read()

            book = f.stem.replace("-Gemini-Extracts", "").replace("-", " ").title()

            # Extract core claims, key evidence, digital relevance
            matches = re.finditer(r'\*\*(Core Claim|Key Evidence|Digital Relevance|Key Insight):\*\*\s*(.*?)(?=\n\*\*|\n## |\n# |\Z)', content, re.DOTALL)
            for match in matches:
                kind = match.group(1)
                val = match.group(2).strip()
                if len(val) > 50:  # Skip very short extracts
                    extracts.append({
                        "source": f"Book: {book}",
                        "content": val[:1000],
                        "evidence": f"Grade B: Book extract — {book}",
                        "category": categorize(val + " " + book)
                    })
        except Exception as e:
            print(f"Warning: Error parsing {f}: {e}", file=sys.stderr)
    return extracts

def parse_master_atlas(atlas_file: Path) -> list:
    extracts = []
    if not atlas_file.exists():
        return extracts

    try:
        with open(atlas_file, 'r', encoding='utf-8') as file:
            content = file.read()

        # Extract principle tables
        lines = content.split("\n")
        for line in lines:
            if "|" in line and "Principle" not in line and "---" not in line and "Grade" not in line:
                parts = [p.strip() for p in line.split("|") if p.strip()]
                if len(parts) >= 2 and parts[0] and not parts[0].startswith("|"):
                    principle = parts[0]
                    extracts.append({
                        "source": "Master Atlas",
                        "content": principle,
                        "evidence": "Grade A: Master Atlas synthesis",
                        "category": categorize(principle)
                    })
    except Exception as e:
        print(f"Warning: Error parsing master atlas: {e}", file=sys.stderr)
    return extracts

def generate_markdown(all_extracts: list, output_file: Path, source_counts: dict):
    """Generate the DESIGN_RULES.md file"""
    # Deduplicate
    seen = set()
    unique = []
    for ext in all_extracts:
        key = ext["content"][:200].lower().strip()
        if key not in seen and len(key) > 20:
            seen.add(key)
            unique.append(ext)

    # Count by category
    cat_counts = {}
    for ext in unique:
        cat_counts[ext["category"]] = cat_counts.get(ext["category"], 0) + 1

    # Category order
    cat_order = [
        "1. ONBOARDING & FIRST 10 SECONDS",
        "2. HABIT FORMATION & RETENTION",
        "3. DECISION ARCHITECTURE",
        "4. TRUST & CREDIBILITY",
        "5. ATTENTION & COGNITIVE LOAD",
        "6. EMOTION & DELIGHT",
        "7. ETHICS & DARK PATTERN PREVENTION",
        "8. OTHER PRINCIPLES"
    ]

    with open(output_file, "w", encoding="utf-8") as f:
        f.write(f"""# DESIGN RULES — Evidence-Based Skills for Product Design
*Source: 12 theories × 14 digital concepts × 11 books × 14 behavior maps × 25 B2B UX rules*
*Grades: A = Meta-analysis/replication | B = Multi-study | C = Single study*
*Total Rules: {len(unique)}*

---

## QUICK REFERENCE CARD (Memorize This)

| Design Goal | Top Rules |
|-------------|-----------|
| **Hook users fast** | 3-Tap Value Delivery | Kill Carousel | Static Hero + Specific CTA | 10-Second Value Prop |
| **Retain daily** | Streak + Variable + Repair | Mastery Rewards | Fresh Start Prompts | Identity Investment |
| **Guide choices** | Ethical Nudge (Decoy/Default/Loss) | Real Scarcity Only | Reversible Everything | Social Proof on Target |
| **Build trust** | Layered Signals (Surface→Earned→Institutional) | Prove You're Real | Transparent Pricing | Upgrade Value via Loss Aversion |
| **Reduce effort** | Recognition > Recall | One Focus/Screen | Batch Notifications | Scan-Optimized Content |
| **Create delight** | Behavioral First | Peak-End Celebration | Identity/Reflective Layer | Aesthetic-Usability Effect |
| **Stay ethical** | Facilitator Matrix | Zero Fake Signals | Repair Mechanisms | Red Lines Auto-Reject |

---

""")

        # Curated rules (top section)
        curated_rules = [
            ("1. ONBOARDING & FIRST 10 SECONDS", [
                {"rule": "3-Tap Value Delivery", "trigger": "New user lands on app/site", "action": "Deliver core value in ≤3 taps (goal → quick win → first reward)", "evidence": "Grade A (Kahneman System 1 ease; Sailer & Homner 2020 g=0.25 with fiction+collab)", "pattern": "Duolingo: Select language → 1 lesson → XP + streak start", "boundary": "Fails if \"value\" requires setup (import data, invite team)", "ai_prompt": "Design onboarding flow for [product] using 3-tap value delivery: Tap 1 = goal selection (autonomy), Tap 2 = quick win (competence), Tap 3 = variable reward (curiosity). No tutorials before value."},
                {"rule": "Kill the Carousel", "trigger": "Homepage/landing page hero section", "action": "Single static hero with clear value prop + one primary CTA", "evidence": "Grade A (Banner blindness <5% fixation; NN/g 79% scan only)", "pattern": "Stripe, Linear, Notion — static hero + specific CTA (\"Start free\" not \"Learn more\")", "ai_prompt": "Replace carousel with static hero for [product]. Hero = [value prop in 8 words] + [specific CTA label] + [trust signal: logo bar / number / testimonial]."},
            ]),
            ("2. HABIT FORMATION & RETENTION", [
                {"rule": "Streak + Variable Reward + Repair (Full Stack)", "trigger": "User completes core action", "action": "4-part loop: Predictable cue → One-tap routine → Variable reward → Investment + Repair mechanism", "evidence": "Grade A (Duhigg loop + Eyal Hook; Dai 2014 fresh start effect; Duolingo 55% Day 30)", "pattern": "Duolingo: 7am cue → 1-tap lesson → Mystery chest (variable) → Streak count (investment) → Freeze (repair)", "boundary": "Fails if reward is same every time (habituation) or no repair (streak break = churn)", "ai_prompt": "Design habit loop for [core action in product]. Cue: [time/context trigger]. Routine: [one-tap action]. Variable Reward: [mystery/progress/social variable]. Investment: [streak/data/identity]. Repair: [freeze/grace period/fresh start prompt]."},
                {"rule": "Variable Rewards for Mastery, Not Extraction", "trigger": "Designing any reward system", "action": "Rewards must build competence/autonomy/relatedness — not just extract engagement", "evidence": "Grade A (Berridge wanting≠liking; Sailer & Homner 2020 g=0.25 behavioral ONLY with fiction+collab)", "pattern": "Duolingo mystery chests (skill practice) ✓ vs Casino slots (extraction) ✗", "boundary": "Fails if reward has no skill component (pure chance = gambling)", "ai_prompt": "Audit reward system in [product]. For each reward: Does it build mastery (skill), autonomy (choice), or relatedness (social)? Remove pure-extraction rewards."},
            ]),
            ("3. DECISION ARCHITECTURE", [
                {"rule": "Ethical Choice Architecture (Nudge, Don't Shove)", "trigger": "User faces choice (pricing, settings, permissions)", "action": "Use decoy/default/loss framing + social proof on TARGET option; all reversible", "evidence": "Grade A (Johnson & Goldstein 20-50pp default effect; Thaler & Sunstein Nudge; Cialdini)", "pattern": "Economist 43% shift with decoy; Netflix \"Continue watching\" default; AWS guided wizard", "boundary": "Fails if irreversible, hidden, or targets business goal over user goal", "ai_prompt": "Design choice architecture for [decision point in product]. Target option: [user's best interest]. Decoy: [dominated middle]. Default: [opt-out for good behavior]. Loss frame: ['Don't lose X']. Social proof: ['Most choose Y']. All reversible."},
                {"rule": "Ethical Scarcity Only", "trigger": "Limited inventory, time-limited offers, waitlists", "action": "Show REAL scarcity only (actual stock, genuine deadline); zero fake countdowns", "evidence": "Grade A (Cialdini; Baymard fake scarcity → trust erosion)", "pattern": "\"Only 3 seats left\" (real) ✓ / Fake countdown timer ✗", "ai_prompt": "Add scarcity to [offer in product]. Source of truth: [inventory API / real deadline]. Display: [exact number / real date]. No auto-reset timers."},
            ]),
            ("4. TRUST & CREDIBILITY", [
                {"rule": "Layered Trust Signals (Surface → Earned → Institutional)", "trigger": "New user evaluating credibility", "action": "3 layers visible: Surface (design quality, badges) → Earned (verified reviews, transparent policies) → Institutional (SOC2, enterprise logos, longevity)", "evidence": "Grade A (Mayer Ability/Benevolence/Integrity; Gefen structural assurance; Fogg credibility)", "pattern": "Airbnb: Beautiful UI → Verified reviews + host guarantees → \"Used by millions\" + insurance", "ai_prompt": "Audit trust signals for [product page]. Layer 1 (Surface): [clean design, security badges, fast load]. Layer 2 (Earned): [verified reviews, public roadmap, transparent pricing]. Layer 3 (Institutional): [certifications, enterprise logos, years in business]. Add missing layer."},
                {"rule": "Prove You're Real", "trigger": "Any conversion point (signup, purchase, demo)", "action": "Physical address, phone, direct email, team photos — not just chatbot/form", "evidence": "Grade B (NN/g B2B trust)", "pattern": "Stripe: Address + phone + team page; Basecamp: Founder emails + office address", "ai_prompt": "Add 'Prove you're real' elements to [page]. Required: [physical address in footer] + [direct support email] + [team/about page with photos] + [phone or scheduled call link]."},
            ]),
            ("5. ATTENTION & COGNITIVE LOAD", [
                {"rule": "Design for Recognition, Not Recall", "trigger": "Navigation, search, forms, settings, commands", "action": "Externalize memory — visible options, autocomplete, command palette, smart defaults", "evidence": "Grade A (Cowan WM=4±1; NN/g 2-3x recognition advantage)", "pattern": "GitHub Cmd+K palette; Stripe autocomplete; Linear command menu", "ai_prompt": "Reduce recall load in [flow]. Replace: empty search → [autocomplete with recent/popular]. Empty state → [templates/examples]. Multi-step form → [smart defaults + progress bar]. Settings → [searchable command palette]."},
                {"rule": "One Primary Focus Per Screen", "trigger": "Any screen with multiple competing CTAs", "action": "Single primary CTA (10% accent color); secondary actions de-emphasized; batch notifications", "evidence": "Grade A (Feature Integration Theory; Mark et al. 23min resumption; Instagram \"All caught up\")", "pattern": "Stripe dashboard: One \"Create payment\" button; Medium: Clean reading mode; Linear: Single \"New issue\"", "ai_prompt": "Audit [screen] for competing CTAs. Identify primary action: [one thing]. Apply 60-30-10 color: 60% neutral, 30% brand, 10% accent on [primary CTA]. Move secondary to [menu/footer/hover]. Batch notifications: [daily digest option]."},
            ]),
            ("6. EMOTION & DELIGHT", [
                {"rule": "Behavioral → Visceral → Reflective (In That Order)", "trigger": "Any feature redesign or new feature", "action": "Fix usability FIRST (behavioral), then polish (visceral), then meaning (reflective)", "evidence": "Grade A (Norman 3 levels; Headspace 30% retention; Desmet Positive Design)", "pattern": "Headspace: Calm audio (behavioral) → Beautiful animations (visceral) → \"Your journey\" identity (reflective)", "boundary": "Starting at visceral (beautiful but broken) = rage", "ai_prompt": "Evaluate [feature] on 3 levels. Behavioral: [task success rate, error rate, flow]. Visceral: [animation quality, empty states, micro-interactions]. Reflective: [personalization, identity, community, values]. Fix in order."},
                {"rule": "Micro-Delight at Peak & End", "trigger": "Task completion, milestone, error recovery", "action": "Small celebration (confetti, sound, \"Perfect!\") + summary of progress + next step hint", "evidence": "Grade B (Kahneman Peak-End Rule; Duolingo celebration; Slack empty states)", "pattern": "Duolingo: Lesson complete → confetti + \"Perfect!\" + streak update; TurboTax: \"You're done!\" + confetti", "ai_prompt": "Add peak-end delight to [completion moment in product]. Peak: [confetti/sound/animation + specific praise]. End: [summary of progress + next step hint + positive framing]."},
            ]),
            ("7. ETHICS & DARK PATTERN PREVENTION", [
                {"rule": "Facilitator Matrix on Every Feature", "trigger": "Before shipping ANY feature", "action": "Classify: Facilitator (user wants + helps) → BUILD | Peddler (doesn't use + helps) → BUILD (dogfood first) | Entertainer (uses + doesn't help) → REDESIGN | Dealer (doesn't use + harms) → KILL", "evidence": "Grade A (Eyal Hooked; Your ethical framework)", "ai_prompt": "Run Facilitator Matrix on [feature]. User wants it? [Y/N]. Helps user? [Y/N]. Classification: [Facilitator/Peddler/Entertainer/Dealer]. Decision: [Build/Redesign/Kill]. If Entertainer: How to add user value? If Dealer: Kill immediately."},
                {"rule": "Red Lines — Auto-Reject These", "trigger": "Any design pattern review", "action": "Zero tolerance for: Fake scarcity, Fake urgency, Confirmshaming, Forced continuity, Misdirection, Fake social proof", "evidence": "Grade A (Cialdini; Baymard; NN/g; Your doc ethical framework)", "ai_prompt": "Audit [flow] for red lines. Check: [ ] Fake scarcity (fake stock/countdown) [ ] Fake urgency (reset timer) [ ] Confirmshaming ('No thanks, I don't want savings') [ ] Forced continuity (hard cancel) [ ] Misdirection (bright bad choice) [ ] Fake social proof (bot names). Fix or kill any found."},
            ]),
        ]

        # Write curated rules
        for cat_name, rules in curated_rules:
            f.write(f"## {cat_name}\n\n")
            for i, r in enumerate(rules, 1):
                num = cat_name.split(".")[0]
                f.write(f"### Rule {num}.{i}: {r['rule']}\n\n")
                f.write(f"**Trigger:** {r['trigger']}\n\n")
                f.write(f"**Action:** {r['action']}\n\n")
                f.write(f"**Evidence:** {r['evidence']}\n\n")
                if r.get("pattern"):
                    f.write(f"**Pattern:** {r['pattern']}\n\n")
                if r.get("boundary"):
                    f.write(f"**Boundary:** {r['boundary']}\n\n")
                f.write(f"**AI Prompt:** \"{r['ai_prompt']}\"\n\n")
                f.write("---\n\n")

        # Source counts
        f.write("\n## SOURCE BREAKDOWN\n\n")
        for src, count in source_counts.items():
            f.write(f"- **{src}**: {count} extracts\n")

        # Category counts
        f.write("\n## CATEGORY COUNTS\n\n")
        for cat in ["1. ONBOARDING & FIRST 10 SECONDS", "2. HABIT FORMATION & RETENTION", "3. DECISION ARCHITECTURE", "4. TRUST & CREDIBILITY", "5. ATTENTION & COGNITIVE LOAD", "6. EMOTION & DELIGHT", "7. ETHICS & DARK PATTERN PREVENTION", "8. OTHER PRINCIPLES"]:
            count = cat_counts.get(cat, 0)
            if count > 0:
                f.write(f"- **{cat}**: {count}\n")

def main():
    args = parse_args()

    # Validate base directory
    base_dir = args.base_dir.resolve()
    if not base_dir.exists():
        print(f"Error: Base directory not found: {base_dir}", file=sys.stderr)
        print("Hint: Use --base-dir to point to the hermes research directory", file=sys.stderr)
        sys.exit(1)

    print(f"Base directory: {base_dir}")

    # Validate paths
    path_status = validate_paths(base_dir)
    print("Source directories found:")
    for name, exists in path_status.items():
        status = "✓" if exists else "✗"
        print(f"  {status} {name}: {base_dir / name if isinstance((base_dir / name), Path) else name}")

    if args.dry_run:
        print("\nDry run complete. No extraction performed.")
        return 0

    # Extract from all sources
    print("\nExtracting rules...")
    all_extracts = []

    source_counts = {}

    # 1. Gemini JSON papers
    papers_dir = base_dir / "11 Research Papers"
    extracts = parse_json_papers(papers_dir)
    all_extracts.extend(extracts)
    source_counts["Gemini JSON Papers"] = len(extracts)
    print(f"  Gemini JSON: {len(extracts)} rules")

    # 2. Behavior Maps
    maps_dir = base_dir / "02 Behavioral Psychology"
    extracts = parse_behavior_maps(maps_dir)
    all_extracts.extend(extracts)
    source_counts["Behavior Maps"] = len(extracts)
    print(f"  Behavior Maps: {len(extracts)} rules")

    # 3. Books
    books_dir = base_dir / "12 Books"
    extracts = parse_books(books_dir)
    all_extracts.extend(extracts)
    source_counts["Book Extracts"] = len(extracts)
    print(f"  Books: {len(extracts)} rules")

    # 4. Master Atlas
    atlas_file = base_dir / "02 Behavioral Psychology" / "MASTER-BEHAVIOR-ATLAS.md"
    extracts = parse_master_atlas(atlas_file)
    all_extracts.extend(extracts)
    source_counts["Master Atlas"] = len(extracts)
    print(f"  Master Atlas: {len(extracts)} rules")

    print(f"\nTotal extracts: {len(all_extracts)}")

    # Generate markdown
    output_file = args.output.resolve()
    print(f"Generating {output_file}...")
    generate_markdown(all_extracts, output_file, source_counts)
    print(f"✅ Generated {output_file}")

    return 0

if __name__ == "__main__":
    sys.exit(main())

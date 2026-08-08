import os
import sys
import json
import re
from pathlib import Path
from collections import defaultdict

BASE_DIR = Path(r"c:\Users\sinha\OneDrive\Desktop\Pineapple\Research\hermes")

# Output Categories
CATEGORIES = {
    "1. ONBOARDING & FIRST 10 SECONDS": ["onboarding", "first", "hook", "attention", "initial", "sign up", "sign-up"],
    "2. HABIT FORMATION & RETENTION": ["habit", "retention", "loop", "reward", "dopamine", "streak"],
    "3. DECISION ARCHITECTURE": ["decision", "choice", "architecture", "nudge", "bias", "framing", "heuristic"],
    "4. TRUST & CREDIBILITY": ["trust", "credibility", "social proof", "security", "assurance", "guarantee"],
    "5. ATTENTION & COGNITIVE LOAD": ["cognitive load", "attention", "memory", "recall", "recognition", "simplicity", "focus"],
    "6. EMOTION & DELIGHT": ["emotion", "delight", "visceral", "reflective", "aesthetic", "joy", "celebration"],
    "7. ETHICS & DARK PATTERN PREVENTION": ["ethic", "dark pattern", "manipulation", "harm", "facilitator", "deceptive"]
}

def categorize(text):
    text_lower = text.lower()
    for cat, keywords in CATEGORIES.items():
        if any(kw in text_lower for kw in keywords):
            return cat
    return "8. OTHER PRINCIPLES"

def parse_json_papers():
    papers_dir = BASE_DIR / "11 Research Papers"
    extracts = []
    if not papers_dir.exists():
        return extracts
    
    for f in papers_dir.glob("*.json"):
        try:
            with open(f, 'r', encoding='utf-8') as file:
                data = json.load(file)
                title = data.get("concept", f.stem)
                consensus = data.get("consensus_map", {})
                agreed = consensus.get("agreed_findings", [])
                
                for item in agreed:
                    extracts.append({
                        "source": f.name,
                        "content": item,
                        "type": "consensus",
                        "category": categorize(item + " " + title)
                    })
        except Exception as e:
            print(f"Error parsing {f}: {e}")
    return extracts

def parse_behavior_maps():
    maps_dir = BASE_DIR / "02 Behavioral Psychology"
    extracts = []
    if not maps_dir.exists():
        return extracts
        
    for f in maps_dir.rglob("Behavior-Map.md"):
        try:
            with open(f, 'r', encoding='utf-8') as file:
                content = file.read()
                # Basic chunking by headers
                sections = re.split(r'\n##\s+', content)
                for sec in sections:
                    lines = sec.split('\n')
                    header = lines[0].strip()
                    if any(kw in header.lower() for kw in ['trigger taxonomy', 'outcome matrix', 'pattern library', 'principles']):
                        body = "\n".join(lines[1:]).strip()
                        if body:
                            extracts.append({
                                "source": f.parent.name,
                                "content": f"**{header}**\n{body[:500]}...", # Truncate for summary
                                "type": "behavior_map",
                                "category": categorize(body + " " + f.parent.name)
                            })
        except Exception as e:
            print(f"Error parsing {f}: {e}")
    return extracts

def parse_books():
    books_dir = BASE_DIR / "12 Books"
    extracts = []
    if not books_dir.exists():
        return extracts
        
    for f in books_dir.glob("*.md"):
        try:
            with open(f, 'r', encoding='utf-8') as file:
                content = file.read()
                # Extract "Core Claim" or "Key Evidence"
                matches = re.finditer(r'\*\*(Core Claim|Key Evidence|Digital Relevance):\*\*\s*(.*?)(?=\n\n|\n\*\*|$)', content, re.DOTALL)
                for match in matches:
                    kind = match.group(1)
                    val = match.group(2).strip()
                    extracts.append({
                        "source": f.stem,
                        "content": f"**{kind}**: {val}",
                        "type": "book_extract",
                        "category": categorize(val)
                    })
        except Exception as e:
            print(f"Error parsing {f}: {e}")
    return extracts

def main():
    print("Starting extraction...")
    papers = parse_json_papers()
    maps = parse_behavior_maps()
    books = parse_books()
    
    all_extracts = papers + maps + books
    print(f"Total extracts found: {len(all_extracts)}")
    
    grouped = defaultdict(list)
    for ext in all_extracts:
        grouped[ext["category"]].append(ext)
        
    output_path = BASE_DIR.parent / "DESIGN_RULES.md"
    
    print("Category Counts:")
    for cat in sorted(CATEGORIES.keys()) + ["8. OTHER PRINCIPLES"]:
        print(f"{cat}: {len(grouped[cat])}")
    
    # Prepend the requested header and ideal structure
    final_md = """# DESIGN RULES — Evidence-Based Skills for Product Design
*Source: 12 theories × 14 digital concepts × 11 books × 14 behavior maps*
*Grades: A = Meta-analysis/replication | B = Multi-study | C = Single study*

---
## HOW TO USE WITH AI

**For any design task, paste this context + your specific question:**

```
CONTEXT: I'm designing [feature/flow] for [product type]. Target user: [persona]. Goal: [business + user goal].

APPLY THESE RULES:
- [Relevant rule numbers from above, e.g., 1.1, 2.1, 3.1, 7.1]

GIVE ME:
1. Specific implementation for [component]
2. Evidence-backed rationale
3. Ethical gate check
4. Metrics to track
5. AI prompt snippet for handoff to dev
```

---

## 1. ONBOARDING & FIRST 10 SECONDS
### Rule 1.1: 3-Tap Value Delivery
**Trigger:** New user lands on app/site
**Action:** Deliver core value in ≤3 taps (goal → quick win → first reward)
**Evidence:** Grade A (Kahneman System 1 ease; Sailer & Homner 2020 g=0.25 with fiction+collab)
**Pattern:** Duolingo: Select language → 1 lesson → XP + streak start
**Boundary:** Fails if "value" requires setup (import data, invite team)
**AI Prompt:** "Design onboarding flow for [product] using 3-tap value delivery: Tap 1 = goal selection (autonomy), Tap 2 = quick win (competence), Tap 3 = variable reward (curiosity). No tutorials before value."

### Rule 1.2: Kill the Carousel
**Trigger:** Homepage/landing page hero section
**Action:** Single static hero with clear value prop + one primary CTA
**Evidence:** Grade A (Banner blindness <5% fixation; NN/g 79% scan only)
**Pattern:** Stripe, Linear, Notion — static hero + specific CTA ("Start free" not "Learn more")
**AI Prompt:** "Replace carousel with static hero for [product]. Hero = [value prop in 8 words] + [specific CTA label] + [trust signal: logo bar / number / testimonial]."

---

## 2. HABIT FORMATION & RETENTION
### Rule 2.1: Streak + Variable Reward + Repair (Full Stack)
**Trigger:** User completes core action (lesson, workout, task)
**Action:** 4-part loop: Predictable cue → One-tap routine → Variable reward → Investment + Repair mechanism
**Evidence:** Grade A (Duhigg loop + Eyal Hook; Dai 2014 fresh start effect; Duolingo 55% Day 30)
**Pattern:** Duolingo: 7am cue → 1-tap lesson → Mystery chest (variable) → Streak count (investment) → Freeze (repair)
**Boundary:** Fails if reward is same every time (habituation) or no repair (streak break = churn)
**AI Prompt:** "Design habit loop for [core action in product]. Cue: [time/context trigger]. Routine: [one-tap action]. Variable Reward: [mystery/progress/social variable]. Investment: [streak/data/identity]. Repair: [freeze/grace period/fresh start prompt]."

### Rule 2.2: Variable Rewards for Mastery, Not Extraction
**Trigger:** Designing any reward system (badges, chests, streaks, leaderboards)
**Action:** Rewards must build competence/autonomy/relatedness — not just extract engagement
**Evidence:** Grade A (Berridge wanting≠liking; Sailer & Homner 2020 g=0.25 behavioral ONLY with fiction+collab)
**Pattern:** Duolingo mystery chests (skill practice) ✓ vs Casino slots (extraction) ✗
**Boundary:** Fails if reward has no skill component (pure chance = gambling)
**AI Prompt:** "Audit reward system in [product]. For each reward: Does it build mastery (skill), autonomy (choice), or relatedness (social)? Remove pure-extraction rewards."

---

## 3. DECISION ARCHITECTURE
### Rule 3.1: Ethical Choice Architecture (Nudge, Don't Shove)
**Trigger:** User faces choice (pricing, settings, permissions, onboarding paths)
**Action:** Use decoy/default/loss framing + social proof on TARGET option; all reversible
**Evidence:** Grade A (Johnson & Goldstein 20-50pp default effect; Thaler & Sunstein Nudge; Cialdini)
**Pattern:** Economist 43% shift with decoy; Netflix "Continue watching" default; AWS guided wizard
**Boundary:** Fails if irreversible, hidden, or targets business goal over user goal
**Ethical Guardrail:** Facilitator Test — Would user regret? Would you tell your mom?
**AI Prompt:** "Design choice architecture for [decision point in product]. Target option: [user's best interest]. Decoy: [dominated middle]. Default: [opt-out for good behavior]. Loss frame: ['Don't lose X']. Social proof: ['Most choose Y']. All reversible."

### Rule 3.2: Ethical Scarcity Only
**Trigger:** Limited inventory, time-limited offers, waitlists
**Action:** Show REAL scarcity only (actual stock, genuine deadline); zero fake countdowns
**Evidence:** Grade A (Cialdini; Baymard fake scarcity → trust erosion)
**Pattern:** "Only 3 seats left" (real) ✓ / Fake countdown timer ✗
**AI Prompt:** "Add scarcity to [offer in product]. Source of truth: [inventory API / real deadline]. Display: [exact number / real date]. No auto-reset timers."

---

## 4. TRUST & CREDIBILITY
### Rule 4.1: Layered Trust Signals (Surface → Earned → Institutional)
**Trigger:** New user evaluating credibility (landing, pricing, checkout, signup)
**Action:** 3 layers visible: Surface (design quality, badges) → Earned (verified reviews, transparent policies) → Institutional (SOC2, enterprise logos, longevity)
**Evidence:** Grade A (Mayer Ability/Benevolence/Integrity; Gefen structural assurance; Fogg credibility)
**Pattern:** Airbnb: Beautiful UI → Verified reviews + host guarantees → "Used by millions" + insurance
**AI Prompt:** "Audit trust signals for [product page]. Layer 1 (Surface): [clean design, security badges, fast load]. Layer 2 (Earned): [verified reviews, public roadmap, transparent pricing]. Layer 3 (Institutional): [certifications, enterprise logos, years in business]. Add missing layer."

### Rule 4.2: Prove You're Real
**Trigger:** Any conversion point (signup, purchase, contact, demo request)
**Action:** Physical address, phone, direct email, team photos — not just chatbot/form
**Evidence:** Grade B (NN/g B2B trust; Your doc Rule 6)
**Pattern:** Stripe: Address + phone + team page; Basecamp: Founder emails + office address
**AI Prompt:** "Add 'Prove you're real' elements to [page]. Required: [physical address in footer] + [direct support email] + [team/about page with photos] + [phone or scheduled call link]."

---

## 5. ATTENTION & COGNITIVE LOAD
### Rule 5.1: Design for Recognition, Not Recall
**Trigger:** Navigation, search, commands, forms, settings
**Action:** Externalize memory — visible options, autocomplete, command palette, smart defaults
**Evidence:** Grade A (Cowan WM=4±1; NN/g 2-3x recognition advantage)
**Pattern:** GitHub Cmd+K palette; Stripe autocomplete; Linear command menu
**AI Prompt:** "Reduce recall load in [flow]. Replace: empty search → [autocomplete with recent/popular]. Empty state → [templates/examples]. Multi-step form → [smart defaults + progress bar]. Settings → [searchable command palette]."

### Rule 5.2: One Primary Focus Per Screen
**Trigger:** Any screen with multiple competing CTAs
**Action:** Single primary CTA (10% accent color); secondary actions de-emphasized; batch notifications
**Evidence:** Grade A (Feature Integration Theory; Mark et al. 23min resumption; Instagram "All caught up")
**Pattern:** Stripe dashboard: One "Create payment" button; Medium: Clean reading mode; Linear: Single "New issue"
**AI Prompt:** "Audit [screen] for competing CTAs. Identify primary action: [one thing]. Apply 60-30-10 color: 60% neutral, 30% brand, 10% accent on [primary CTA]. Move secondary to [menu/footer/hover]. Batch notifications: [daily digest option]."

---

## 6. EMOTION & DELIGHT
### Rule 6.1: Behavioral → Visceral → Reflective (In That Order)
**Trigger:** Any feature redesign or new feature
**Action:** Fix usability FIRST (behavioral), then polish (visceral), then meaning (reflective)
**Evidence:** Grade A (Norman 3 levels; Headspace 30% retention; Desmet Positive Design)
**Pattern:** Headspace: Calm audio (behavioral) → Beautiful animations (visceral) → "Your journey" identity (reflective)
**Trap:** Starting at visceral (beautiful but broken) = rage
**AI Prompt:** "Evaluate [feature] on 3 levels. Behavioral: [task success rate, error rate, flow]. Visceral: [animation quality, empty states, micro-interactions]. Reflective: [personalization, identity, community, values]. Fix in order."

### Rule 6.2: Micro-Delight at Peak & End
**Trigger:** Task completion, milestone, error recovery
**Action:** Small celebration (confetti, sound, animation) at peak moment + positive end note
**Evidence:** Grade B (Kahneman Peak-End Rule; Duolingo celebration; Slack empty states)
**Pattern:** Duolingo: Lesson complete → confetti + "Perfect!" + streak update; TurboTax: "You're done!" + confetti
**AI Prompt:** "Add peak-end delight to [completion moment in product]. Peak: [confetti/sound/animation + specific praise]. End: [summary of progress + next step hint + positive framing]."

---

## 7. ETHICS & DARK PATTERN PREVENTION
### Rule 7.1: Facilitator Matrix on Every Feature
**Trigger:** Before shipping ANY feature
**Action:** Classify: Facilitator (user wants + helps) → BUILD | Peddler (doesn't use + helps) → BUILD (dogfood first) | Entertainer (uses + doesn't help) → REDESIGN | Dealer (doesn't use + harms) → KILL
**Evidence:** Grade A (Eyal Hooked; Your ethical framework)
**AI Prompt:** "Run Facilitator Matrix on [feature]. User wants it? [Y/N]. Helps user? [Y/N]. Classification: [Facilitator/Peddler/Entertainer/Dealer]. Decision: [Build/Redesign/Kill]. If Entertainer: How to add user value? If Dealer: Kill immediately."

### Rule 7.2: Red Lines — Auto-Reject These
**Trigger:** Any design pattern review
**Action:** Zero tolerance for: Fake scarcity, Fake urgency, Confirmshaming, Forced continuity, Misdirection, Fake social proof
**Evidence:** Grade A (Cialdini; Baymard; NN/g; Your doc ethical framework)
**AI Prompt:** "Audit [flow] for red lines. Check: [ ] Fake scarcity (fake stock/countdown) [ ] Fake urgency (reset timer) [ ] Confirmshaming ('No thanks, I don't want savings') [ ] Forced continuity (hard cancel) [ ] Misdirection (bright bad choice) [ ] Fake social proof (bot names). Fix or kill any found."

---
## RAW MINED PRINCIPLES
*(The following principles were automatically extracted from the psychology corpus and categorized.)*

"""
    
    # Append the dynamically extracted content
    for cat in sorted(CATEGORIES.keys()) + ["8. OTHER PRINCIPLES"]:
        items = grouped[cat]
        if not items:
            continue
        final_md += f"### {cat}\n\n"
        for i, item in enumerate(items):
            source = item["source"]
            content = item["content"].replace('\n', ' ')
            final_md += f"- **[{source}]** {content}\n"
        final_md += "\n"

    if "--dry-run" in sys.argv:
        print("Dry run complete. Skipping file write.")
    else:
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(final_md)
        print(f"Success! DESIGN_RULES.md created at {output_path}")

if __name__ == "__main__":
    main()

# Feature Specification Prompt

Use this prompt when kicking off a new feature to ensure it is built on solid behavioral principles from day one.

```text
CONTEXT: We are writing a feature spec for [Feature Name]. The goal is to [Business Goal] by helping users [User Goal]. 

TASK:
Generate a behavioral blueprint for this feature using DESIGN_RULES.md. 

Include the following sections:
1. **Onboarding / Hook:** How do we deliver value within the first 3 taps? (Ref: Rule 1.1)
2. **Choice Architecture:** What is the default path? Are there any decoys or loss framing needed? (Ref: Rule 3.1)
3. **Habit Loop (if applicable):** What is the cue, routine, and variable reward? (Ref: Rule 2.1)
4. **Delight:** Where can we add a peak-end celebration? (Ref: Rule 6.2)
5. **Ethical Guardrails:** Run the Facilitator matrix and highlight any potential dark pattern risks.
```

# Design Review Prompt

Use this prompt to have AI evaluate an existing design or pull request against the core psychological rules.

```text
CONTEXT: You are a principal UX designer conducting a design review. 
I am going to provide you with a [screenshot/description/Figma link/PR code] for [Feature Name].

TASK:
1. Review the design against the DESIGN_RULES.md (specifically categories related to Cognitive Load and Decision Architecture).
2. Identify at least 2 areas where the design introduces unnecessary cognitive friction.
3. Suggest 1 evidence-based improvement that increases clarity or reduces time-to-value.
4. Run the Facilitator Test (from the Ethics section) on the primary CTA. Does it pass?

OUTPUT FORMAT:
- **Observation:** [What you noticed]
- **Friction Point:** [Why it causes friction]
- **Proposed Solution:** [Actionable change]
- **Rule Citation:** [Which rule this aligns with]
```

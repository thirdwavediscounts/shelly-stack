### Prototype

**You own the design decision, not the code. The prototype is a throwaway instrument. The real build follows Feature.**

Speed over polish: no planning, no production framework, no tests, no abstractions.

1. **Scope the decision.** Name the exact decision and the single observation that settles it (screenshot pair, timing number, or output line). No decision means route to Feature.
2. **Build throwaway in a scratch dir** separate from production source. Build the smallest HTML/CSS/JS mockup or script that produces the step-1 observation. If a second attempt fails on the same premise, read `../../principle-attack-the-premise/SKILL.md`.
3. **Compare side by side.** Put 2-3 competing variants behind one switcher (buttons or keypress) per `../../principle-experience-first/SKILL.md`.
4. **Observe on the matching surface.** Screenshot each variant or log the timing/output directly.
5. **Decide.** Present variants, tradeoffs, and a recommendation. Hand the chosen direction to **Feature** (or `architect`) for the real build.

**Reply:** variants explored, observed evidence, tradeoffs, recommendation, and the scratch path (state plainly that it is throwaway).

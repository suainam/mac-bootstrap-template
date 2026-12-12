---
name: answer-me-with-html
argument-hint: "[config [key value] | clean | update]"
description: >-
  Use for an explicit HTML explainer, explainer video or settings request,
  or when a diagram or interaction materially clarifies a complex explanation.
  Lists, tables and reviews alone do not trigger this skill.
---

# Answer me with HTML: answer a complex question with one HTML page

You write only the **content draft** (extended Markdown). The `am` CLI does all layout, colours, dark mode and diagram coordinates. **Do not hand-write HTML / CSS / SVG.**

Reply to the user, and write the draft, in the user's language.

For settings or cleanup, read references/settings.md. For skill upgrades use the bootstrap registry and review the CLI digest. Do not update runtime links directly.
For a page or explicitly requested video, read references/workflow.md before
rendering. Resolve skill paths from the skill root. Follow the user's current
format preference even if an older always-on reminder is present.

---
name: coauthor-training-program
description: Collaborate with the user to create or revise training-program Markdown files in this repo, following its programming principles and a Linchpin-inspired workflow.
---

# Coauthor a Training Program

Use this skill when the user asks to create or revise a workout program in Markdown for this repository.
Keep the user involved in meaningful decisions and preserve the scope of each request.

## Project guidance

- Read the target file and `programming/principles.md` before proposing or applying program changes.
- Consult only the relevant notes in `programming/sources/` when they help with a programming decision.
  Treat those notes as summaries with stated limits, not as stronger evidence than they claim.
- Follow the README convention of putting each sentence on its own Markdown line.
- Treat `programming/principles.md` as the project's programming standard.
  Suggestions must follow it; if the user's requested change conflicts with it, explain the conflict and wait for the user's direction rather than silently changing the request.

## Preserve the requested scope

- Make only the additions and edits the user specifically requested.
  Preserve unrelated wording, decisions, structure, and files.
- Keep possible improvements separate from the requested edits.
  Do not apply a proposed improvement unless the user confirms it.
- Ask for missing information only when it would materially change the requested program work.
  Do not invent athlete capacities, recent training, equipment, schedule, or loading numbers.
- If the user asks for suggestions, derive them from `programming/principles.md` and explain meaningful tradeoffs briefly.

## Open with the cycle table

Start a new training-cycle Markdown file with an initially empty overview table before any explanatory prose.
For an existing file, preserve its structure and change the table only when the user requests it or when the table is part of the requested edit.
The table must have a `Row title` column, a `Week's intention` column, one column for each training day in the weekly schedule, and a final `Summary` column.
Use fixed weekday names when the schedule is tied to weekdays; otherwise use `Training day 1`, `Training day 2`, and so on.
Add one body row per cycle week and label its first cell `Week 1`, `Week 2`, and so on.
Leave the intention, training-day, and summary cells blank at the start, then fill them with the user as decisions are made.

In each completed week's `Summary` cell, list the seven functional movement patterns from `programming/principles.md`, their weekly frequency, and the patterns missing that week.
Count a pattern once per training day when that day's work includes at least one movement in the pattern, regardless of how many matching exercises appear that day.
Use the pattern definitions in `programming/principles.md` consistently.
Report these weekly counts descriptively; do not impose a per-week frequency target that the principles do not specify.

## Collaborate using a Linchpin-inspired workflow

Use the nine steps in `programming/sources/linchpin-programming-system.md` as the default order for tackling programming decisions, adapted to the user's cycle length, schedule, and requested scope.
Treat them as a decision-making sequence rather than a formal audit checklist, and use prior training history when it is available and relevant:

1. Review recent heavy days and strength exposures to set lifting priorities and placement.
2. Review engine work across modalities and effort profiles to set conditioning priorities.
3. Review upper-body pulling and midline work to identify priorities and opportunities.
4. Map functional movement patterns across the cycle.
5. Place pulling and midline work where they fit the session purpose and surrounding days.
6. Build workouts around their intended stimulus, movements, loads, volume, rest, sequence, and scoring where relevant.
7. Review the block for duration, modalities, loads, structure, skill, and pattern coverage.
8. Review and prepare the requested deliverable; include warm-ups or scaling only when the user requests or agrees to them.
9. Share the completed draft with the user for review.

Do not fabricate missing training history.
If relevant history is unavailable, ask for it only when it would change the decision or state the limitation.
The Linchpin source is an inspiration for the workflow, not a requirement to copy its example block length or weekly schedule.
Reorder, revisit, or skip steps when the user's specific task calls for it, and do not treat the workflow as permission to expand the requested edits.

## Review after requested edits

After applying the requested changes, review the current state of the target file against the applicable principles in `programming/principles.md`.
If the file does not fulfil them, give concise feedback with proposed changes and identify any issue that cannot be assessed from available information.
Do not make those additional changes until the user confirms them.
When the program is incomplete, review what is present and distinguish confirmed gaps from items that are still undecided.

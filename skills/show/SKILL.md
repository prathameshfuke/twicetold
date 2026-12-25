---
name: show
description: "Open the Twicetold page: what was learned from the user's corrections, why each lesson was kept or not, and undo buttons. Use when the user asks what you have learned about them, or wants to undo, approve or stop a lesson."
---
Run this, then give the user the link it prints and one line on what needs their decision:

```bash
python3 -B "${CLAUDE_PLUGIN_ROOT}/twicetold.py" ui
```

Never approve, undo or stop a lesson yourself: those buttons are the user's.

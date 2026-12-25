---
name: import
description: "Load the user's corrections from their past Claude Code sessions into Twicetold. Use when the user asks Twicetold to learn from old or past sessions."
---
1. Show what would be read. This only lists folders and counts, and stores nothing:

```bash
python3 -B "${CLAUDE_PLUGIN_ROOT}/twicetold.py" import
```

2. Show the user the folders and ask which to leave out, such as work or client projects. Leave each one out by name or by path:

```bash
python3 -B "${CLAUDE_PLUGIN_ROOT}/twicetold.py" exclude NAME
```

3. Only after the user says yes, load the rest:

```bash
python3 -B "${CLAUDE_PLUGIN_ROOT}/twicetold.py" import --go
```

Then tell them: reading takes a few minutes and uses their normal Claude plan, one lesson is tested a day, and `/twicetold:show` shows the results.

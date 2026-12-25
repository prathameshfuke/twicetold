---
name: exclude
description: "Keep a project, client or folder out of Twicetold. Use when the user wants Twicetold to ignore a project, or asks what it leaves out."
---
Run this with the names or folders the user gave. A name matches any folder path or message that contains it. With no name it lists what is left out:

```bash
python3 -B "${CLAUDE_PLUGIN_ROOT}/twicetold.py" exclude NAME
```

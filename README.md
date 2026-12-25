<p align="center"><img src="docs/assets/icon.svg" width="88" alt="Twicetold logo"></p>

# Twicetold

**Say it twice and your agent learns it.** Twicetold is a Claude Code plugin that notices when you repeat a correction, tests the lesson on your own past requests, and only then starts using it.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/page-dark.png">
  <img src="docs/assets/page-light.png" alt="The Twicetold page: how often you repeated yourself each week, one lesson waiting for approval, and two lessons in use">
</picture>

<sub>The page you get from <code>/twicetold:show</code>, with example data.</sub>

## Install

In Claude Code:

```
/plugin marketplace add prathameshfuke/twicetold
/plugin install twicetold@twicetold
```

Needs macOS or Linux and Python 3.9 or newer. There is nothing else to install. It works in new sessions.

## How it works

1. **It listens.** Your messages are checked in the background for corrections and preferences.
2. **You repeat yourself.** Once the same correction comes up in a second session, it becomes a candidate lesson.
3. **It runs a test.** Claude Haiku redoes your earlier requests with and without the lesson, and the results are compared.
4. **It keeps or drops the lesson.** A lesson stays only if it fixes the problem and nothing else gets clearly worse. Kept lessons are added at the start of each new session, and you are told when one goes live.

If you have to repeat something twice more after a lesson is switched on, the lesson is switched off.

## Commands

| Command | What it does |
|---|---|
| `/twicetold:show` | Opens the page with every lesson, why it was kept or not, and buttons to turn it on or off |
| `/twicetold:import` | Learns from your past Claude Code sessions. It lists the folders first and asks before loading |
| `/twicetold:exclude` | Leaves out a project, client or folder |

## You stay in charge

- **Nothing that gives the agent more freedom is meant to go live without you.** Only lessons about how a result looks or reads can switch on by themselves. Anything else, such as "commit after each step", waits for your yes. A model makes part of that call, so check the page now and then.
- **Usage is capped.** At most 60 Haiku calls and one lesson test a day, on your normal Claude plan. It removes Anthropic API keys from its own calls.

## Your data

- Cleaned-up copies of your messages are stored on your computer, in `~/.local/state/twicetold`.
- To find and test lessons, those copies are sent to Claude through your own Claude Code login. They go nowhere else.
- A message that looks like it holds a password or key is dropped whole. Emails, links, file paths and long numbers are blanked out. This works by pattern, so an unusual secret could slip through.
- Exclude private work **before** you import or start: `/twicetold:exclude NAME`.

## When a rules file is better

If you already know the rule, write it in `CLAUDE.md`. It is simpler and takes effect at once. Twicetold is for corrections you keep making without writing them down, and for finding out whether a rule helps or quietly makes the work worse.

In a small trial with one person's corrections and two visual design tasks, pages made with tested lessons were judged more complete than pages made with untested ones in 10 of 12 pairs, with 2 ties. Tested lessons did not clearly reduce corrections any further than untested ones. Only one lesson survived testing, and a first round of comparisons was thrown out and redone because the screenshots were faulty.

## Limits

- Claude Code only.
- It can test lessons about how things look and read. Working habits, such as "finish everything without stopping", cannot be replayed, so those wait for you on the page.

## Remove it

```
/plugin uninstall twicetold@twicetold
```

Then delete `~/.local/state/twicetold` to remove what it stored.

## Development

```
python3 -B twicetold.py --selftest
```

[MIT licence](LICENSE). The bundled Google Sans Flex font has its own [SIL Open Font Licence](docs/assets/OFL.txt).

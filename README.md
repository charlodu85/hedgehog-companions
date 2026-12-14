# Hedgehog Companions

Animated hedgehogs for ChatGPT Pets, with a topic-switching prompt for a personal ChatGPT dot. One character takes on different jobs: a welder wears round goggles pushed up, a city builder adjusts a tree on a miniature roundabout, and a gardener tends a seedling. The idea is to reflect what you're working on without making you remember a command for every companion.

## Download from GitHub

In this repository, open **Releases** and download the companion ZIP attached to the latest tagged release. If no release has been added yet, choose **Code → Download ZIP** from the repository's main page. The sprite sheets are in [companions/](companions/); you can also download them individually from their file pages.

## Start here

1. Extract the GitHub ZIP. Open [the catalog](catalog.json) to pick an available companion. Its entry points to a transparent sprite sheet.
2. Open **Settings → Pets** in the ChatGPT desktop app. Use **Create pet** if you need to import a sheet; you can give ChatGPT the chosen sheet and ask it to import the artwork as provided. For a pet already in the list, select it. Use **Show pet** (or the `/pet` command where available) to show the floating companion. See [the official Pets guide](https://learn.chatgpt.com/docs/pets).
3. For topic-based selection, attach the catalog and any chosen sprite sheets (or the ZIP if your chat can read it), then paste [PROMPT.txt](PROMPT.txt) into that chat. The prompt tells ChatGPT when to switch, when to leave the current pet alone, and how to check what it can actually change. No special words are required to change topics.

## Use it with a personal ChatGPT dot

Open **your own dot’s conversation** in ChatGPT, not a regular chat. Attach
`catalog.json` and the sprite sheets you want from the GitHub download, then
paste [PROMPT.txt](PROMPT.txt). If you are setting up an uninstalled
companion, ask the dot to import the attached sheet under its English
catalog name, using the controls actually available in that chat.

Then talk normally. A request to repot rosemary can switch to **Nature
Hedgehog**; an engine repair can switch to **Mechanic Hedgehog**. A follow-up
about the same job, or a request that does not clearly change topics, leaves
the current hedgehog in place. No “mode” command is needed.

**Dot profile and desktop pet are separate.** A dot can keep them on the
same hedgehog only if that session exposes both selection controls. If only
one is accessible, set the other manually. In the desktop app, you can
move the floating pet by dragging it and adjust its size in **Settings →
Pets → Customize → Pet size** when available. See the [dot setup guide](https://help.openai.com/en/articles/20001530-getting-started-with-your-dot)
and the [Pets guide](https://learn.chatgpt.com/docs/pets).

**What “automatic” means:** the dot chooses the next companion while
answering a message in that conversation. A visual change requires supported
pet controls. This repository does not create a dot, link accounts, or run a
background service across chats.

## Optional offline selector

The Python tool offers a quick, deterministic second option for English and French input. It proposes a catalog slug and does not change any ChatGPT settings. It doesn't send text or use the network.

```sh
python3 scripts/select_pet.py --current weekend "How do I repot my rosemary?"
python3 scripts/select_pet.py --current city-builder "I need to bake textures for a Cities: Skylines model in Blender."
python3 -m unittest discover -s tests -v
python3 scripts/check_catalog.py
```

On Windows, use `py -3` in place of `python3` if that's how Python is installed. Python 3.9 or later. No third-party packages are needed.

## Project files

- [Gallery](docs/GALLERY.md): see the 24 companions.
- [Catalog](catalog.json): companion names, descriptions, and sprite-sheet paths.
- [ChatGPT prompt](PROMPT.txt): copy-and-paste setup and switching rules.
- [Formats and catalog maintenance](docs/FORMATS.md): sprite-sheet versions, validation, and adding a companion.
- [Release checklist](docs/RELEASE.md): checks to run before sharing the project publicly.

This is an independent fan project, not an official OpenAI product. Third-party titles and marks are used as references and do not imply affiliation or endorsement. The Firebird reference in the Auto Body Hedgehog artwork does not grant rights to the underlying mark. See [the release checklist](docs/RELEASE.md) for redistribution and licensing status.

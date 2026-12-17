# The onboarding kit

The kit sets up a computer in three sittings. The guide for the person, `Onboarding kit - Windows.md` or `Onboarding kit - Mac.md`, explains each one.

| File | When it runs |
|-|-|
| `windows/admin-setup.ps1`, `mac/admin-setup.sh` | First sitting, in the person's everyday account, as administrator. Makes (Windows) or checks (Mac) the AI-land account, installs Git and Python for every account, closes the home folder to other accounts, and copies the kit into the shared Handoff folder. |
| `windows/Start here.cmd`, `mac/Start here.command` | Second sitting, in AI-land. Makes the AI-base folder, moves the kit into it and the guide onto the Desktop, and gets the Claude app. |
| `workspace-setup.md` | Second sitting, in AI-land. Instructions Claude follows to set up the workspace, install the redaction tool and download a local model (Gemma 4, in Unsloth Desktop). |

## Packaging the kit

The scripts expect to find, beside them, two inner zips (`starter.zip`, with the skills `repurpose`, `audience` and `map-workspace`, and `redaction-tool.zip`), `workspace-setup.md`, the Start here file, and the guide as a PDF. `build_kit.py` puts these together:

```
python build_kit.py
```

It writes `dist/onboarding-kit-windows.zip` and `dist/onboarding-kit-mac.zip`. Make a PDF of each guide first and put it beside the guide, under the same name (`Onboarding kit - Windows.pdf`); the Start here files move the PDF onto the Desktop. Without a PDF the script packs the Markdown guide instead and says so.

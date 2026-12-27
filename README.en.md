# Gemini Draw

[简体中文](README.md) · **English**

Use the [Gemini web app](https://gemini.google.com/app) from Codex to create images, edit an existing image, or download a result from an earlier chat. For scientific figures, you can ask Codex to check labels, leader lines, and pixel dimensions.

**Before you start**, make sure Codex can control a browser. Sign in to an account with Gemini image generation enabled in that browser. You don't need a Gemini API key. Google receives your prompts and any files you ask Codex to upload. Generating or editing images may count against your account quota.

## Installation

Choose one method. If you already have the skill, update the existing copy to avoid duplicate entries.

### Option 1 · Ask Codex to install it

Paste this into a Codex chat. The skill lives at the root of the repository.

```text
$skill-installer Install https://github.com/YYYOVO1/gemini-draw from the repository root (--path .) under the name gemini-draw (--name gemini-draw).
```

### Option 2 · Install with Git

Run this in Windows PowerShell or a macOS or Linux terminal to install in your [personal skills directory](https://developers.openai.com/codex/skills/).

```sh
git clone https://github.com/YYYOVO1/gemini-draw.git "$HOME/.agents/skills/gemini-draw"
```

To update, run `git -C "$HOME/.agents/skills/gemini-draw" pull --ff-only`.

### Option 3 · Install from a ZIP file

1. [Download the ZIP](https://github.com/YYYOVO1/gemini-draw/archive/refs/heads/main.zip) and extract it. Rename the folder containing `SKILL.md` from `gemini-draw-main` to `gemini-draw`.
2. Move the entire folder into `%USERPROFILE%\.agents\skills\` on Windows or `~/.agents/skills/` on macOS or Linux. Create the parent directories if needed.
3. Check that the path ends in `gemini-draw/SKILL.md` without an extra folder in between. To update, back up any local changes and replace the old folder with the new one.

## Create your first image

In a new Codex chat, type `$` and select `gemini-draw` or paste the prompt below. If the skill doesn't appear, restart Codex. Some installers use `$CODEX_HOME/skills` (usually `~/.codex/skills`). Check the path reported by your installer.

```text
$gemini-draw Use Gemini to draw a 16:9 diagram of wire arc additive manufacturing (WAAM)
on a white background. Use English labels. Show the torch moving right, with the solidified
bead on the left. Point the wire label to the exposed wire below the contact tip.
Download the full-size image into the project's outputs folder. Report its format, dimensions, and path.
```

Open the saved file and check the labels, arrows, and leader lines. Pixel comparisons cannot establish scientific accuracy.

### Edit an existing image

```text
$gemini-draw Upload the image attached to this message to Gemini and change the background
to pure white. Keep the labels and layout. Save a new copy in outputs and leave the original intact.
```

### Download an existing image without regenerating it

Replace the placeholder with a Gemini chat link you can access. When several images look alike, identify the one you want by position and a distinctive detail.

```text
$gemini-draw Open <Gemini chat URL> and download only the second image with a blue arrow.
Keep the original file and compare its dimensions with the preview. If you can't retrieve
the original, explain why and don't generate a replacement.
```

## How full-size downloads work

The skill opens the image in **Library → Media**, checks the response via **Go to chat**, then selects **Download full size**. If the image hasn't synced to the library, it tries the original chat.

| What you see | What to do |
| --- | --- |
| A download notification but no file | Check the browser's download list and wait for the file to finish saving. The notification alone doesn't confirm success. |
| A 1344 × 756 file after requesting 2K | Full size refers to the export Gemini offers. In one test, a request for 2560 × 1440 produced a 1344 × 756 JPEG and a WebP preview of the same size. Check the file's actual dimensions. |
| Only the Copy action works | Copy the image in Gemini, open the installed [scripts/save.html](scripts/save.html) in a browser, and press Ctrl+V or Command+V to save. The page processes the image locally. Label the file as a clipboard copy. |
| Gemini is unavailable, requests sign-in, or shows error 1060 | Open Gemini in the browser Codex controls. Complete sign-in or verification and check account access and any on-screen messages. Never send passwords, cookies, or verification codes to the skill. |

See the [browser instructions](scripts/browser.md) for a download example. The instructions and local save page are in Chinese.

## Optional local verification

You can generate and download images through the browser without Python. The [verification script](scripts/verify.py) requires Python 3.10+ and Pillow. Open a terminal in the directory containing `SKILL.md`. Replace the sample filenames with your own paths.

A virtual environment is recommended. To create one in Windows PowerShell, run `py -m venv .venv` followed by `.\.venv\Scripts\Activate.ps1`. On macOS or Linux, run `python3 -m venv .venv` followed by `source .venv/bin/activate`.

```sh
python -m pip install -r requirements.txt
python scripts/verify.py "preview.webp" --source preview
```

Use `--confirmed-export` only after you or your browser tool have matched **the intended response, the full-size download action, and the saved file**. Save the preview and export separately.

```sh
python scripts/verify.py "original.jpeg" --preview "preview.webp" --source library --confirmed-export --require-original
```

- Set `--source` to `library`, `download` (from the chat), `copy`, or `preview`. Copies and previews cannot pass as original exports.
- The JSON report includes the format, dimensions, SHA-256, and image differences when a preview is supplied. `export_attested` records the caller's confirmation. The script cannot authenticate the source independently.
- For `original_verified` to be true, both files must also be distinct and decodable. The export must match the preview visually and be at least as wide and tall. With `--require-original`, exit code `0` means success, `1` means insufficient evidence or a mismatch, and `2` indicates an argument or file error.

<details>
<summary>Image comparison thresholds and test command</summary>

The aspect ratios must agree within 1%. After resizing both images to 128 × 128, the mean absolute RGB difference must be at most 8 on a 0–255 scale. Across an 8 × 8 grid, the mean difference in each color channel of every tile must be at most 32. These checks help catch wrong images. Inspect fine details by eye.

```sh
python -m unittest discover -s tests -v
```

</details>

This project is independent of Google. Keep private chat links, login details, and unpublished research out of public issues.

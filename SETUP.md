# Setup Guide (Windows + OpenCode App)

This guide is for a nontechnical Windows user. Open the folder you cloned or
unzipped, then open **PowerShell in that folder** (Shift + right-click the folder
→ "Open PowerShell window here"). Every command below is run from the project
folder unless it says otherwise.

## PASTE THIS TO YOUR AGENT

```text
Read SETUP.md in this folder and follow it in order on this Windows machine.
First inspect what is already installed (Python, Node, uv/uvx, git/gh, OpenCode
provider connection, windows-mcp) and report what you find. Install ONLY the
missing pieces; never reinstall or overwrite working tools. Ask me for permission
before installing the optional GPU PyTorch/spandrel stack and before creating any
GitHub account, repository, or remote. Verify every step with the command in the
guide and show the real output; do not claim a check passed if it did not run.
Never put API keys, cookies, or tokens in the repository, in chat, or in logs.
Stop and ask me if a step needs my sign-in, my API key, or a choice I have not
made.
```

## 1. Check prerequisites

Run these one at a time. A version number means "already installed"; "not
recognized" means "missing" and should be installed only if missing.

```powershell
python --version
node --version
uv --version
uvx --version
git --version
gh --version
```

- **Python** 3.10+ runs the scripts.
- **Node** is needed by yt-dlp's YouTube challenge solver.
- **uv / uvx** runs the windows-mcp server.
- **git / gh** are optional unless you need to clone or push the project.

If Node is missing, install Node LTS from <https://nodejs.org/>. If uv/uvx is
missing:

```powershell
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

Close and reopen PowerShell afterwards so PATH updates.

## 2. Install the project tools

From the project folder:

```powershell
powershell -ExecutionPolicy Bypass -File .\agent-setup\install.ps1
```

The installer installs the Python packages into your **user site-packages**
(`python -m pip install --user`), creates the required folders, and copies the
agent setup. It does not create a virtualenv and does not need administrator
rights.

It handles the GPU stack separately. **Rendering requires an NVIDIA GPU**
(CUDA + NVENC). Downloading and splitting work without one. The installer asks
before installing PyTorch/spandrel and before downloading the Real-ESRGAN model.

Verify the core dependencies:

```powershell
python -c "import yt_dlp, cv2, numpy, PIL, scenedetect; print('deps ok')"
```

## 3. Connect OpenCode App

1. Open the OpenCode App and run `/connect`.
2. Choose your model provider and paste the API key when the app prompts for it.
   The key belongs in the app's secure connection store — **never** in a project
   file, chat, or screenshot.
3. Run `/mcps` and confirm `windows-mcp` is listed and connected. If it is
   missing, merge the `windows-mcp` server entry from
   `agent-setup\opencode.template.jsonc` into your OpenCode config. Do not
   overwrite existing settings.

If OpenCode cannot find `uvx`, get its absolute path:

```powershell
Get-Command uvx | Select-Object -ExpandProperty Source
```

Put that full path in the MCP server's `command` array instead of plain `uvx`,
then reconnect the MCP server and run `/mcps` again.

## 4. GitHub (optional — only if needed)

You only need this if you do not already have the project folder or want to push
changes.

1. Create a free GitHub account at <https://github.com/signup> if you do not have
   one. Do this yourself in the browser; do not let the agent create accounts or
   repositories without asking.
2. Authenticate the CLI:

   ```powershell
   gh auth login
   ```

   Choose GitHub.com → HTTPS → paste the one-time code shown in the browser.
   Never paste your password or token into chat.
3. Clone only if needed (replace the destination with your project folder):

   ```powershell
   gh repo clone FlyingGrasss/youtube-agent-setup "<project folder>"
   ```

## 5. Everyday use

Run these from the `elraenn\` folder. Quote paths that contain spaces.

- **`DOWNLOAD.bat`** — double-click it to download every URL in
  `.harness\urls.txt`. You can also drag a `.txt` or `.docx` link list onto it.
  `/shorts/` links go to `original clips\Elraenn\`, other links go to
  `original clips\RRaenee\`, and already-downloaded IDs are skipped.
- **`SPLIT.bat`** — drag a long compilation MP4 onto it to detect scene cuts and
  create short clips. Copy mode is fast but cuts on keyframes; use precise mode
  for frame-accurate final footage.
- **`RENDER NEW.bat`** — drag a source MP4 onto it. It removes the old watermark,
  renders 1080x1920, and writes to `results after editing\final versions\`.
  Upload only from that folder.
- **`UPLOAD.bat`** — optional YouTube Data API uploader. It uploads from
  `final versions\` as private by default. See `UPLOAD_SETUP.md` for the one-time
  Google Cloud OAuth setup.

## 6. Verification (before a big batch)

**Dry-run split** — prints the plan and writes no clips. `SPLIT.bat` only takes an
input path, so call the Python script directly when using flags:

```powershell
Set-Location .\elraenn
python ".harness\split_scenes.py" "original clips\RRaenee\<your long video>.mp4" --dry-run --stats
```

**30-frame render test** — only after the NVIDIA/CUDA stack is installed:

```powershell
Set-Location ..
python "elraenn\.harness\one_click.py" "elraenn\original clips\Elraenn\3.mp4" --name test30 --limit 30
```

Confirm it produces a short MP4 in
`elraenn\results after editing\final versions\`. Delete the test file afterwards;
it is ignored by Git anyway.

**Splitter test** — copy mode is default; use `--mode precise` if the first and
last frames of a clip matter.

```powershell
python ".harness\split_scenes.py" "original clips\RRaenee\<video>.mp4" --mode precise
```

## 7. Troubleshooting

- **No NVIDIA GPU** — `DOWNLOAD.bat` and `SPLIT.bat` still work;
  `RENDER NEW.bat` requires CUDA + NVENC and will fail without an NVIDIA GPU.
  Do not install CUDA packages unless you explicitly agree and your driver is
  current.
- **`uvx` not on PATH** — use its absolute path in the MCP config as shown in
  step 3, then reconnect.
- **OpenCode config merge** — if `/mcps` shows an error after adding the server,
  the JSON was probably replaced instead of merged. Restore your previous config
  and add only the `windows-mcp` entry.
- **YouTube bot check / sign-in gate / age or region block** — the downloader does
  not use cookies. Try another URL, wait, or download manually in your browser
  and place the MP4 in the correct `original clips\` folder. The downloader
  continues with the remaining links.
- **API key problem** — reconnect with `/connect`; never store the key in this
  repository or paste it into the agent chat.

## Legal / TOS note

Downloading from YouTube may violate YouTube's Terms of Service and applicable
copyright law. Only download content you own or have explicit permission to use,
respect creators' rights and local law, and use these tools at your own risk.

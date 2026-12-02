# Installing and Updating Kawsar-Stack

Kawsar-Stack works on Windows, macOS, and Linux. You need Node.js 18+ for the installer CLI and Python 3.9+ for the verification scripts. Neither requires external packages.

## Quick install

Install globally from GitHub and run the setup wizard:

```bash
# npm 12+ (npm 12 disables git fetches by default via allow-git=none)
npm install -g --allow-git=all github:Dihaz-Kawsar/kawsar-stack && kawsar-stack

# npm 11 and earlier
npm install -g github:Dihaz-Kawsar/kawsar-stack && kawsar-stack
```

Once published to npm, you can also install with:

```bash
npm install -g kawsar-stack && kawsar-stack
```

Or clone the repo and install locally:

```bash
git clone https://github.com/Dihaz-Kawsar/kawsar-stack.git
cd kawsar-stack
npm install -g . && kawsar-stack
```

## How the installer works

When you run `kawsar-stack`:

1. It checks `~/.kawsar-stack/.ks-install-state.json` to see if Kawsar-Stack is already installed. If it is, you get an option to update in place, reconfigure harnesses, or uninstall.
2. It scans your machine for 24 AI coding harnesses and opens a picker with detected harnesses marked `[detected]`. Use arrow keys and Space to toggle selections, then press Enter (or enter numbers in non-interactive terminals).
3. It asks you to choose an install mode:
   - Option 1, SymLink (recommended): Copies the stack once to `~/.kawsar-stack` and points each selected harness there. On Windows it uses directory junctions so admin privileges are not required. Updating `~/.kawsar-stack` updates every linked harness at once.
   - Option 2, Harness-Specific (Copy): Copies files directly into each selected harness's config folders. Each harness keeps its own copy and is updated separately.

## CLI flags

You can skip the interactive prompts with flags:

```bash
kawsar-stack --yes                                          # Install to detected harnesses using SymLink
kawsar-stack --harnesses claude-code,cursor,codex --mode symlink
kawsar-stack --harnesses claude-code --mode copy --no-packs # Core skills only, copied directly
kawsar-stack --all --mode symlink                           # Install to all 24 harnesses
kawsar-stack --update                                       # Refresh global store and all installed harnesses
kawsar-stack --status                                       # Show current install state and detected harnesses
kawsar-stack --uninstall                                    # Remove links, copied files, and ~/.kawsar-stack
kawsar-stack --version                                      # Print installed version
```

## Zero-config tool runner (`ks-run`)

Installing `kawsar-stack` globally also installs `ks-run` on your `PATH` (or call `kawsar-stack run <tool>`). `ks-run` automatically locates `~/.kawsar-stack`, selects Python 3.9+ safely on Windows/macOS/Linux, and falls back to Node.js for `lookup`, `dispatch`, and basic `gate` when Python is not installed:

```bash
ks-run lookup --detect-stack .
ks-run dispatch --list
ks-run dispatch ks-mode --repo . --tokens
ks-run gate --double-confirm
```

Setting `KAWSAR_STACK_DIR` is optional unless you invoke scripts directly without `ks-run`.

macOS / Linux (`~/.bashrc` or `~/.zshrc`):

```bash
export KAWSAR_STACK_DIR="$HOME/.kawsar-stack"
```

Windows (PowerShell profile):

```powershell
$env:KAWSAR_STACK_DIR = "$HOME\.kawsar-stack"
```

## Custom harnesses and API loops

If your tool is not in the 24-harness list, use the Python helpers directly:

```bash
# Print a system prompt with absolute paths
python3 "$KAWSAR_STACK_DIR/SCRIPTS/ks_install.py" --print-system-prompt

# Build the prompt bundle or JSON manifest for any /ks-* command
python3 "$KAWSAR_STACK_DIR/SCRIPTS/ks_dispatch.py" ks-mode --repo . --bundle
python3 "$KAWSAR_STACK_DIR/SCRIPTS/ks_dispatch.py" ks-review --repo . --json

# Add the git pre-commit hook to a repository
python3 "$KAWSAR_STACK_DIR/SCRIPTS/ks_install.py" --hook-repo /path/to/repo
```

## Checking your installation

```bash
python3 -B "$KAWSAR_STACK_DIR/SCRIPTS/build_registry.py" --check
python3 -B "$KAWSAR_STACK_DIR/SCRIPTS/validate_stack.py"
```

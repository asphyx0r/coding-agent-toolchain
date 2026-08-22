# Coding Agent Toolchain

Coding Agent Toolchain installs user-scoped validation tools for agent-assisted
software development on Windows and Linux. It reads a declarative YAML manifest,
checks whether each target program or Python module is available, installs
missing tools with approved installer types, and reports the exact versions
found after execution.

## Prerequisites

- Windows: Windows PowerShell or PowerShell, with permission to write under the
  current user's profile.
- Linux: Bash, with permission to write under the current user's home directory.
- Missing tools require network access to the installer sources declared in
  `config/tools.yaml`.
- Installer kinds may require their matching platform commands when selected,
  such as `winget`, `choco`, `brew`, `pwsh`, `python`, `npm`, or a C compiler
  for Linux source builds.

## Installation

Clone this repository and run the platform script from the repository root.
Installations are scoped to the current user and must not require system-wide
changes.

## Usage

On Windows:

```powershell
.\scripts\install-tools.ps1 -c .\config\tools.yaml
```

On Linux:

```bash
./scripts/install-tools.sh -c ./config/tools.yaml
```

Both scripts use `config/tools.yaml` by default.

Supported arguments:

- `-v`, `--verbose`: prints detailed execution traces. The PowerShell script
  also honors PowerShell's native `-Verbose` common parameter.
- `-d`, `--dry-run`: simulates a successful run without modifying files,
  profiles, `PATH`, or installed packages.
- `-c <path>`, `--config <path>`: reads a custom YAML manifest.
- `-p <directory>`, `--prefix <directory>`: installs missing tools under
  `<directory>/coding-agent-toolchain/<tool>/`. The prefix directory must
  already exist, stay inside the current user's profile or home directory, and
  overrides all default installation directories used by the selected platform
  script.
- `--check-path`: verifies and prints whether resolved tool directories are
  available in the current user's `PATH`.
- `-r`, `--remove`: removes tools that were installed by Coding Agent Toolchain.
- `-h`, `--help`: prints the script version and help.

## Agent Rule Synchronization

This repository is a consumer of the canonical rules in
`agent-coding-rules`. Its repository-owned `Agent rules update` workflow
resolves the latest stable source release, uses the synchronization engine from
that same release, and opens or updates the
`automation/agent-rules-update` pull request.

Configure `AGENT_RULES_APP_CLIENT_ID` as a repository variable and
`AGENT_RULES_APP_PRIVATE_KEY` as a repository secret. The GitHub App needs
**Contents** and **Pull requests** write access only to this target repository.
Set `AGENT_RULES_SYNC_ENABLED=false` as a repository Actions variable to
suspend synchronization intentionally.

`coding-agent-toolchain` no longer owns or distributes the synchronization
engine and has no registry of consumer repositories. Its tool-installation role
is independent from rule distribution.

## Default Directories

### Windows

When `scripts/install-tools.ps1` runs without `--prefix`, it uses the current
user's local application data directory for managed payloads and exposes only
command shims through a stable command directory.

The default managed payload root is:

```text
%LOCALAPPDATA%\CodingAgentToolchain\
```

| Purpose | Default Windows location |
| --- | --- |
| Tool payloads | `%LOCALAPPDATA%\CodingAgentToolchain\<tool>\` |
| Tool commands inside payloads | `<tool>\bin\<command>` or `<tool>\Scripts\<command>` |
| Commands on `PATH` | `%LOCALAPPDATA%\CodingAgentToolchain\bin\<command>.cmd` shims |
| Python library payload | `<tool>\site-packages\` |
| Python library exposure | Selected Python user site `\coding-agent-toolchain-<tool>.pth` |
| Installation marker | `<tool>\.coding-agent-toolchain` |
| Managed npm prefix | `%LOCALAPPDATA%\CodingAgentToolchain\<tool>\` |
| Managed Chocolatey root | `%LOCALAPPDATA%\CodingAgentToolchain\chocolatey\` |

This keeps downloaded binaries, npm packages, Python virtual environments,
Python library targets, and other tool payloads isolated by tool name. Python
libraries use a managed `.pth` file in the selected Python user site and do not
publish a command shim. The shared `bin` directory contains only command shims
created by Coding Agent Toolchain, so removal mode can delete marked per-tool
payload directories and their matching command shims without emptying or
removing the shared command directory.

Passing `--prefix <directory>` changes the root used for these defaults to
`<directory>\coding-agent-toolchain\`. For example, tool payloads then use
`<directory>\coding-agent-toolchain\<tool>\`, and command discovery uses
prefix-scoped command locations under each tool payload instead of the shared
shim directory.

### Linux

When `scripts/install-tools.sh` runs without `--prefix`, it uses an
XDG-compatible user data root for managed payloads and exposes only command
links through the user command directory.

The default managed payload root is:

```text
${XDG_DATA_HOME:-$HOME/.local/share}/coding-agent-toolchain/tools/linux-<machine>/
```

`<machine>` is the value reported by `uname -m`, such as `x86_64`. If
`XDG_DATA_HOME` is unset, empty, or relative, the script uses
`$HOME/.local/share`. If `XDG_DATA_HOME` is absolute, it must resolve inside
the current user's `$HOME`; absolute paths outside `$HOME` are rejected to
preserve the user-scoped installation boundary.

| Purpose | Default Linux location |
| --- | --- |
| Tool payloads | `${XDG_DATA_HOME:-$HOME/.local/share}/coding-agent-toolchain/tools/linux-<machine>/<tool>/` |
| Tool commands inside payloads | `<tool>/bin/<command>` |
| Commands on `PATH` | `$HOME/.local/bin/<command>` symlinks |
| Python library payload | `<tool>/site-packages/` |
| Python library exposure | Selected Python user site `/coding-agent-toolchain-<tool>.pth` |
| Installation marker | `<tool>/.coding-agent-toolchain` |
| Managed Node.js runtime | `coding-agent-toolchain/tools/linux-<machine>/node/` |
| Managed micromamba runtime | `coding-agent-toolchain/tools/linux-<machine>/micromamba/` |
| Managed micromamba root | `coding-agent-toolchain/tools/linux-<machine>/micromamba-root/` |

This keeps architecture-specific binaries under the toolchain-managed data
tree, while `~/.local/bin` contains only stable entry points. Removal mode can
therefore delete marked per-tool payload directories and their matching command
links without emptying or removing the shared `~/.local/bin` directory.

This default layout is compatible with the
[XDG Base Directory Specification](https://specifications.freedesktop.org/basedir-spec/latest/)
and the
[Filesystem Hierarchy Standard 3.0](https://refspecs.linuxfoundation.org/FHS_3.0/fhs/index.html).
The XDG specification defines `$XDG_DATA_HOME` for user-specific data files,
defaults it to `$HOME/.local/share`, requires XDG environment paths to be
absolute, and allows user-specific executables in `$HOME/.local/bin`. The FHS
treats `/home` as site-specific, recognizes XDG-style home-directory layouts,
and reserves `/usr/local` for software installed locally by the system
administrator, so the Linux script avoids system-wide default locations.

Passing `--prefix <directory>` changes the root used for these defaults to
`<directory>/coding-agent-toolchain/`. For example, tool payloads then use
`<directory>/coding-agent-toolchain/<tool>/`, and command links use the matching
`bin/` directory under that prefix.

## Features

- Checks and installs these validation tools where supported on the target
  platform: `yamllint`, `shfmt`, `yq`, `jq`, `markdownlint-cli2`, `commitlint`,
  ImageMagick, Ghostscript, `shellcheck`, `sqlfluff`, `pre-commit`, Gitleaks,
  `betterleaks`, GitHub CLI, `tsx`, `local-action`, GitHub Actions Runner,
  `actionlint`, `ruff`, `editorconfig-checker`, PSScriptAnalyzer, `bats-core`,
  Pester, `codespell`, and PyYAML (`import yaml`).
- Supports declarative installer kinds for `winget`, `npm`, Chocolatey,
  `brew`, `pip`, isolated Python user libraries, PowerShell Gallery modules,
  conda-forge packages through user-scoped micromamba, direct binaries,
  portable archives, extracted AppImages, GitHub release assets, and
  user-prefix source builds.
- Supports a custom user-scoped installation prefix for missing tools.
- Keeps installation state under the current user profile, or the Linux XDG
  data root when configured, and updates only the current user's `PATH`.
- Builds Ghostscript from source when a C compiler is available on Linux, then
  falls back to conda-forge through user-scoped micromamba when it is not.
- Supports dry runs that simulate successful execution without making changes.
- Validates archive entries before extraction and stages Windows direct binary
  downloads before publishing final command targets.
- Prints visible progress for each major action, with detailed traces when
  verbose output is enabled. Log prefixes use padded log4j-style levels such
  as `[INFO ]`, `[WARN ]`, `[ERROR]`, and `[DEBUG]`.
- Runs each configured version command, an availability check for tools without
  a safe version command, or a Python import and distribution-version check for
  `version_check: python_module`, then prints the detected value in the final
  summary.
- Optionally verifies resolved tool directories in the current user's `PATH`.
- Reports missing tools, failed installations, and failed verification checks.
- Removes only tool directories that contain the `.coding-agent-toolchain`
  marker created during installation.

Chocolatey support is available for manifests that need it, but package
behavior depends on each Chocolatey package. Packages that cannot honor a
user-scoped installation are reported as installation failures.

Installing PowerShell Gallery modules on Linux, such as PSScriptAnalyzer and
Pester, requires a usable `pwsh` command because PowerShell Gallery modules are
installed through PowerShell. When `pwsh` is not available or not usable, the
Linux script reports those tools as skipped instead of failing the full run.

`bats-core` is configured only for Linux. On Windows, the manifest omits the
`bats-core` Windows installer so the Windows script reports it as skipped.

## Removal Safety

Removal mode is intentionally conservative. Coding Agent Toolchain writes a
`.coding-agent-toolchain` marker in each tool directory it creates. The marker
contains the installation timestamp and user name.

When `-r` or `--remove` is used, a tool directory is removed only when all of
these conditions are true:

- the directory is inside the current user's profile, home directory, or Linux
  XDG data root;
- the directory contains the `.coding-agent-toolchain` marker;
- the directory can be identified as a Coding Agent Toolchain installation.

For a managed Python library, removal additionally validates the marker format,
the recorded `.pth` path, its exact managed file name, its location inside the
user profile, and its exact payload content. The `.pth` file is removed before
the payload. Coding Agent Toolchain never calls `pip uninstall`, never removes a
preexisting PyYAML installation, and refuses removal when ownership metadata or
`.pth` content is inconsistent.

Directories without this marker are never emptied or removed. When a directory
is skipped, the removal summary reports the reason in the `Version` column.

## Installed Tools

The list below points to each upstream project. Installation sources are defined
in `config/tools.yaml` and can use a separate release repository or direct
download URL.

- `yamllint`: [yamllint project](https://github.com/adrienverge/yamllint)
- `yq`: [yq project](https://github.com/mikefarah/yq)
- `jq`: [jq project](https://github.com/jqlang/jq)
- `shfmt`: [shfmt project](https://github.com/patrickvane/shfmt)
- `markdownlint-cli2`: [markdownlint-cli2 project](https://github.com/DavidAnson/markdownlint-cli2)
- `commitlint`: [commitlint project](https://github.com/conventional-changelog/commitlint)
- ImageMagick: [ImageMagick project](https://github.com/ImageMagick/ImageMagick)
- Ghostscript: [Ghostscript project](https://github.com/ArtifexSoftware/ghostpdl)
- `shellcheck`: [ShellCheck project](https://github.com/koalaman/shellcheck)
- `sqlfluff`: [SQLFluff project](https://github.com/sqlfluff/sqlfluff)
- `pre-commit`: [pre-commit project](https://github.com/pre-commit/pre-commit)
- Gitleaks: [Gitleaks project](https://github.com/gitleaks/gitleaks)
- `betterleaks`: [betterleaks project](https://github.com/betterleaks/betterleaks)
- GitHub CLI: [GitHub CLI project](https://github.com/cli/cli)
- `tsx`: [tsx project](https://github.com/privatenumber/tsx)
- `local-action`: [GitHub local-action project](https://github.com/github/local-action)
- GitHub Actions Runner: [actions/runner project](https://github.com/actions/runner)
- `actionlint`: [actionlint project](https://github.com/rhysd/actionlint)
- `ruff`: [Ruff project](https://github.com/astral-sh/ruff)
- `editorconfig-checker`: [editorconfig-checker project](https://github.com/editorconfig-checker/editorconfig-checker)
- PSScriptAnalyzer: [PSScriptAnalyzer project](https://github.com/PowerShell/PSScriptAnalyzer)
- `bats-core`: [bats-core project](https://github.com/bats-core/bats-core)
- Pester: [Pester project](https://github.com/pester/Pester)
- `codespell`: [codespell project](https://github.com/codespell-project/codespell)
- PyYAML: [PyYAML project](https://github.com/yaml/pyyaml)

## Configuration

The tool list is stored in `config/tools.yaml`, which is the canonical source
for installed tools. The manifest is declarative: entries select supported
installer kinds instead of embedding arbitrary shell commands.

The manifest schema is intentionally small:

- `schema_version` must be `1` or `2`. The canonical manifest uses
  schema `2` for artifact checksum enforcement while schema `1` remains
  accepted for compatible custom manifests.
- `tools` is an ordered list of tool definitions.
- each command-line tool defines `id`, `executable`, and `installers`. A tool
  with `version_check: python_module` defines `module` instead of `executable`.
- `version_check` defaults to `command`. Set it to `command_available` for
  tools that should be verified by executable availability only, or to
  `python_module` for an import plus distribution-version check.
- `version_args` defines the executable arguments used for version checks when
  the installer does not have a dedicated version lookup.
- `installers` can define `windows` and `linux` blocks. Each platform block
  uses a `kind` plus the fields required by that installer kind. A missing
  platform block is treated as unavailable and reported as skipped by that
  platform script.

Supported installer kinds are `winget`, `npm_global`, `chocolatey`, `brew`,
`pip`, `python_user`, `python_user_library`, `uv_tool`,
`powershell_gallery`, `conda_forge`,
`direct_binary`, `portable_archive`, `appimage_extract`,
`github_release_asset`, `direct_installer`, and `source_make`.

Common installer fields include `package`, `url`, `release_tag`, `sha256`,
`owner`, `repo`, `asset_pattern`, `file_name`, `archive_kind`,
`archive_path`, `executable`, `install_dir_name`, `bin_path`,
`source_dir`, `install_args`, and `target_arg_prefix`. Unsupported
installer keys are rejected by the scripts.

For schema `2`, installer kinds that download direct artifacts must pin fixed
release URLs or `release_tag` values and declare a SHA256 checksum. The
Windows and Linux installers verify that checksum immediately after download
and before extraction, execution, or publication.

Package-manager installers and Linux bootstrap runtimes still resolve upstream
package channels. Treat those package managers and runtimes as trusted inputs
when running the installers; the direct artifact downloads controlled by the
canonical manifest are checksum verified. For `pip`, `python_user_library`,
`npm_global`, `powershell_gallery`, `conda_forge`, `linux_node_runtime`, and
`linux_micromamba_runtime`, that `trusted_upstream` boundary is deliberately
floating: future installs can resolve newer package-manager or bootstrap
runtime content without a repository change. Review those package names,
upstream channels, and runtime sources periodically when maintaining the
manifest.

## Verification

Each installed program is checked with its configured version command, or by
executable availability when `version_check: command_available` is set. The
PyYAML library is checked by importing `yaml` and resolving the `PyYAML`
distribution version with the selected Python. `--check-path` reports
`NotApplicable` and `Python module` for this entry because no command is placed
on `PATH`. The final output includes a summary of all tools and the detected
version or availability value for each item.

For repository changes, run the documentation and manifest checks before
committing:

```powershell
markdownlint-cli2 "**/*.md"
yamllint .yamllint .markdownlint-cli2.yaml config/tools.yaml .github/workflows/validation.yml .github/dependabot.yml
yamllint .github/workflows/agent-rules-update.yml
actionlint .github/workflows/agent-rules-update.yml
actionlint .github/workflows/validation.yml
editorconfig-checker .
node --check commitlint.config.cjs
codespell .
.\tests\test-plan.ps1
```

The GitHub Actions validation workflow pins action references to full commit
SHAs with reviewed version comments and installs explicit validation tool
versions from npm, pip, Go, GitHub releases, and PowerShell
Gallery. Treat that workflow as a pinned repository validation gate, while
the installer manifest remains a separate bootstrapping trust boundary.
Dependabot monitors the GitHub Actions ecosystem entries in
`.github/dependabot.yml`; it does not review the validation tool versions or
SHA256 values pinned in the workflow environment. Review those workflow pins
and hashes manually during CI maintenance or release-readiness work.

The complete repository test plan is documented in
[`TEST_PLAN.md`](TEST_PLAN.md). It defines the required CLI, manifest, installer,
path, removal, safety-boundary, and release-readiness coverage.

When scripts change, also run the script checks:

```powershell
bash -n scripts/install-tools.sh
shfmt -d -i 2 scripts/install-tools.sh
shellcheck scripts/install-tools.sh

$scriptPaths = @(
    ".\scripts\install-tools.ps1",
    ".\tests\test-plan.ps1",
    ".\tests\generate-combination-inventory.ps1"
)

foreach ($scriptPath in $scriptPaths) {
    $tokens = $null
    $errors = $null
    [System.Management.Automation.Language.Parser]::ParseFile(
        (Resolve-Path $scriptPath),
        [ref] $tokens,
        [ref] $errors
    ) > $null
    if ($errors) {
        $errors
        exit 1
    }
}

foreach ($scriptPath in $scriptPaths) {
    Invoke-ScriptAnalyzer -Path $scriptPath
}
```

## Security

See [SECURITY.md](SECURITY.md) for supported versions and vulnerability
reporting.

## Versioning

Scripts report `git describe --tags --long --always --dirty` when they run
from a Git checkout. If Git or `.git` metadata is unavailable, they fall back
to `v1.5.4`. `CHANGELOG.md` uses tag sections for release entries.

## Repository Migration

The validated 2026-07-18 move from Google Drive to the local Codex workspace
is recorded in [`MIGRATION.md`](MIGRATION.md).

## Contributing

Use Conventional Commit headers for repository commits. Repository-level commit
message validation is defined in
[`commitlint.config.cjs`](commitlint.config.cjs). Check a candidate message with:

```powershell
"docs: align commit rules" | commitlint --config commitlint.config.cjs
```

Before committing, configure the repository commit template if you want Git to
load it automatically:

```powershell
git config commit.template .gitmessage
```

Example header:

```text
docs: align commit rules
```

## License

[MIT](LICENSE.txt)

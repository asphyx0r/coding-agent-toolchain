# Actionlint PR651 distribution

This distribution snapshot carries the locally qualified Actionlint binaries
identified as `1.7.12+gsk.pr651.1`, with provenance line
`git-starter-kit-local-pr651-r1`.

## Distribution contract

The dedicated prerelease is `v2.2.1-actionlint-pr651.1` in
`asphyx0r/coding-agent-toolchain`. Its branch remains separate from `master`,
and the existing `v2.2.0` release retains Latest. Installer code and tool
configuration are unchanged. The Linux validation job is pinned to
`ubuntu-24.04` to retain the locked Python 3.13.1 distribution. Other CI
versions, steps, permissions and 30-minute job limits are unchanged.

The [distribution manifest](../../distributions/actionlint-pr651.json) records
the four exact asset names, sizes, SHA-256 sums and planned download base URL.
Append each asset name to that base URL to obtain its planned public URL.
It is the frozen local publication contract. Anonymous public downloads must
be verified after publication before any consumer registry is activated.

## Assets and verification

The Linux amd64 and Windows amd64 assets are raw executables. They retain the
qualified bytes and have not been rebuilt or wrapped in executable archives.
Use `SHA256SUMS` to check both executables and the provenance ZIP before use.
The checksum file covers the other three assets and does not hash itself.

Run the selected executable with `-version`. Its identity must include both
`1.7.12+gsk.pr651.1` and `git-starter-kit-local-pr651-r1` exactly.
Native regression probes require ShellCheck 0.11.0 and retain their
30-second deadlines. Consumer activation is a separate qualified change.

## Source and qualification provenance

The provenance ZIP contains the upstream MIT license, frozen build recipe,
Go dependency inputs, source inventory, PR651 patch, HTTP test-only overlay,
public qualification report and public provenance manifest.

Actionlint source provenance is upstream commit
`914e7df21a07ef503a81201c76d2b11c789d3fca`, with patch commit
`fd33e9f582a01a02885c93ae3775e1190cf63653`. GitHub-generated source archives
describe this Coding Agent Toolchain distribution snapshot.

The public qualification report preserves the original upstream failures,
the later protocol V2 qualification and the local Linux/Windows repository
qualification. The HTTP overlay was used only for tests. The complete
Windows upstream Go suite was not run. The report also retains the temporary
Ruff cache write exception and the resolved Windows cleanup failure.

Local raw logs and private manifests remain outside the public assets.
Their hashes are linked through the public provenance without publishing
machine-specific paths. This local evidence does not claim hosted CI
qualification for a future consumer integration or application validation.

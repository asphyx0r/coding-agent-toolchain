# Repository Migration

This document records the validated migration of the Coding Agent Toolchain
repository from Google Drive to the local Codex workspace.

## Migration Record

- Date: 2026-07-18
- Original location:
  `G:\Mon Drive\Code\PowerShell\coding-agent-toolchain`
- Archived source:
  `G:\Mon Drive\Code\PowerShell\DEPRECATED-coding-agent-toolchain`
- Canonical local location: `C:\codex\coding-agent-toolchain`
- Migration tool: `Move-GitRepositoryToCodex.ps1`
- Result: validated

## Reason

The repository was moved away from the Google Drive virtual filesystem to
avoid ACL failures, synchronization interference, and Git launcher failures
such as `helper_unknown_error`. The local NTFS workspace under `C:\codex`
provides a stable location for Codex, Git operations, implementations, and
commits.

## Actions Performed

1. Made the complete Google Drive repository available offline, stopped
   concurrent repository use, and paused synchronization.
2. Verified that the source was a self-contained, non-bare Git repository with
   one worktree, no relocated Git storage, no unsupported links, and no lock
   files.
3. Generated a complete source manifest containing directory entries, file
   sizes, attributes, timestamps, and SHA-256 hashes.
4. Copied the repository to a staging directory under `C:\codex` with
   Robocopy, without copying the Google Drive ACLs.
5. Compared the source and staging manifests and ran a read-only Robocopy
   mirror comparison.
6. Ran `git fsck --full --strict` against the source, staging repository, and
   final destination.
7. Checked the staging repository for Git LFS objects and pointers. No Git LFS
   repository data was detected.
8. Published the staging directory as `C:\codex\coding-agent-toolchain`.
9. Repeated the source-to-destination manifest and Robocopy comparisons.
10. Renamed the validated source directory to
    `DEPRECATED-coding-agent-toolchain`.
11. Independently rechecked the working tree, index, refs, remote
    synchronization, repository topology, ACLs, and object integrity from the
    new location.

## Validation Evidence

The eight manifests captured before, during, and after the migration contain
the same 551 directories, 248 files, and 2,278,246 bytes. Their common SHA-256
digest is:

```text
F873A6F24A7D76F666F294B6AD910E3175D452A6C733D7D47E38E83E5DE5FFF4
```

All recorded and independent Git integrity checks returned success. At the
migration baseline, `HEAD`, `master`, `origin/master`, and tag `v1.5.3`
resolved to:

```text
a2f7d51a795d443c0f85635cd17ad6f864a51d01
```

The migration logs are retained under:

```text
C:\codex\_migration-logs\
coding-agent-toolchain-20260718-180503-753-4a1bb13f
```

## Scope

File content, the complete Git object database, refs, tracked and untracked
working-tree data, empty directories, attributes, and timestamps were
validated. NTFS ACLs, owners, audit metadata, and alternate data streams were
intentionally not copied or compared. The destination inherits the local
`C:\codex` permissions required for normal Git and Codex operations.

## Outcome

`C:\codex\coding-agent-toolchain` is the canonical working repository for
future development, commits, tags, and pushes. The deprecated Google Drive
copy and the migration logs remain rollback evidence until they are removed
under a separate retention decision.

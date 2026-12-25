# Back up this repository

Use both options if you want a convenient file copy and a separate copy of
the Git history. Store backups in a location you control, preferably on a
second device or secure storage. Check that you can open a backup before
relying on it.

## Download files on a phone

1. Open [the repository on GitHub](https://github.com/briand79/Brian-Durgin)
   in your browser and select the `main` branch.
2. Select **Code**, then **Download ZIP**. If the mobile view hides this
   option, use your browser's desktop-site view.
3. Save the ZIP to your device or a secure location. Open it and check that
   the files you need are present.

The ZIP is a snapshot of one branch, not its Git history. Archive settings,
submodules, and Git LFS can affect which file contents are included.

## Back up Git history on a computer

Install Git and open PowerShell in a **new, empty backup folder outside the
repository**. These commands create two new backup items; use different names
if either already exists. The clone may require GitHub sign-in and enough disk
space. Never put passwords, tokens, or other credentials into the URL.

```powershell
git clone --mirror https://github.com/briand79/Brian-Durgin.git .\Brian-Durgin-backup.git
git --git-dir=.\Brian-Durgin-backup.git bundle create .\Brian-Durgin.bundle --all
git --git-dir=.\Brian-Durgin-backup.git bundle verify .\Brian-Durgin.bundle
```

Run each command only if the previous one succeeds. The mirror contains the
Git history and refs the server made available when it was cloned; the bundle
is a portable copy of that Git data. Keep them outside the repository. Both
are snapshots, so repeat the process with new names to capture later changes.
Do not overwrite an existing backup.

To check a restore, still from the backup folder, clone into a **new** folder:

```powershell
git clone .\Brian-Durgin.bundle .\Brian-Durgin-restored
```

Inspect the restored files and history. Verification and a successful clone
do not guarantee that data outside Git was backed up.

## What these backups do not cover

They do not include uncommitted or untracked local files, files on your phone
that were never added to GitHub, GitHub issues, pull request discussions,
actions settings, or other account data. A mirror or bundle does not include
Git LFS objects or submodule repositories themselves; back those up separately
if used. A ZIP may also omit files marked for exclusion from Git archives.

Wallets, private keys, credentials, and other sensitive local files require
their own appropriate secure backup. Never commit or share them as part of a
repository backup.

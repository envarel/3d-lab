# Security policy

Report security problems privately. Use GitHub’s **Report a vulnerability** option under Security when available. If it is unavailable, contact the organization owner through an established private channel. If needed, open an issue requesting a private contact method without disclosing the problem. Never attach credentials, private project files or exploit details to an issue.

Include the commit, kit name, affected platform, expected behavior and a minimal description of the impact. Remove secrets and personal paths from logs. For an exposed credential, revoke it at the provider immediately. Removing a commit cannot invalidate a credential or erase copies.

## Scope

The current main branch is the maintenance target. There is no supported public release yet. Reports may concern the downloads, Blender scripts, local catalog or build tools. Check the [changelog](CHANGELOG.md) for revisions.

## Opening a kit

- Verify the ZIP against assets.sha256 from a trusted revision. A matching hash detects changes relative to that revision. It does not authenticate its publisher.
- Leave Blender auto-execution off. Inspect Python before running it. Generators replace scene data and belong in disposable working directories.
- Keep the catalog on loopback. Only use trusted local projects. Do not publish the server or its build registry.
- Keep secrets and private references out of files, commits, issue reports and embedded scene text. Use a GitHub no-reply address for both author and committer.

Maintainers should review the [release checklist](docs/RELEASE.md) after permission, dependency or provenance changes.

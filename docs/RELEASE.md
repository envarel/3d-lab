# Release checklist · v1.0.0

See [Phase 7](PHASE-7.md) for the current eleven-kit private candidate and outstanding GitHub controls.

**Private review in progress.** No tag, public release or change of visibility is authorized by this checklist. Technical verification and distribution rights are separate decisions. Publication would expose every reachable revision, including older kits and files outside the downloads.

## Asset review

| Kit | Intended use and limitations | Review |
| --- | --- | --- |
| [Kestrel](../experiments/robots/kestrel/) | Animated hover robot, four GLBs. Check the selected mesh budget on your device. | Owner generated four concepts with ChatGPT. Preserve AI credit and third-party exclusions. |
| [Strider 06](../experiments/robots/strider-06/) | Inspection model, 446,910 triangles, one level. Baked motion, simplified GLB shading. | Owner confirmed three ChatGPT concepts. No claim of exclusivity over unprotected output. |
| [Nova](../experiments/characters/nova/) | Flight crew, two levels and three manual facial controls. | ChatGPT concept views. Prior animation removed and replaced with original cycles. Review the shared uniform and portrait provenance. |
| [Orbit](../experiments/characters/orbit/) | Flight crew, two levels and three manual facial controls. | Same motion replacement and provenance review as Nova. |
| [Vesper](../experiments/robots/vesper/) | Four-arm automaton with two detail levels. | Owner confirms ChatGPT concept views. Review procedural build and visual rights. |
| [Iris](../experiments/robots/iris/) | Hover animation, hand gestures and a 47-bone Blender rig. | Owner confirmed the model. Keep the silent films and the attribution. |
| [Cobra Alpine](../experiments/aircraft/cobra-alpine/) | Dense Blender scene with a 24-second flight. | **Design notice** for third-party design and mark review. Keep Poly Haven CC0 credits. Audio excluded. |
| [Bay Horse](../experiments/animals/bay-horse/) | Seven clips, four levels. Measure performance on target hardware. | Preserve the CC0 source notices. Reference photographs excluded. |
| [Ford Bronco DR](../experiments/cars/ford-bronco-dr/) | Simulated study including Ridge. Unsuitable for engineering decisions. | **Design notice** pending review of design, badges, sponsor graphics and livery. |
| [Red Canyon](../experiments/environments/red-canyon/) | Scene with baked vehicle motion. | **Design notice** with Bronco. Check vehicle content in every preview, scene and export. |
| [M4 Studio](../experiments/props/m4-studio/) | Blender exterior prop and stills. | **Design notice** pending review of third-party designs and marks. |

All eleven private source manifests retain pending review. Candidate selection lives in the [release plan](../release-plan.json). The [license](../ASSET-LICENSE.md) covers original material to the extent of rights held. It cannot grant third-party permissions. Record clearance evidence or prepare a separate clean distribution containing only approved material. Removing a model from the gallery alone leaves its history accessible.

## GitHub controls

With an authorized administrator's GitHub CLI, review tools/github_security.py and run the commands below. The first reads settings. The second applies available protections to this private repository only. Each line reports its own result. If a request fails, earlier changes can still have succeeded.

```sh
python3 tools/github_security.py
python3 tools/github_security.py --apply
python3 tools/github_security.py
```

The script never changes visibility, buys a plan, revokes access or overwrites an existing ruleset. Some features depend on plan, repository visibility or organization settings. Review any unavailable controls before release.

- [ ] Restrict PR creation to collaborators and keep Issues on. Verify the owner is the only writer and restrict agents to identities the owner authorizes. Review organization base permissions, teams, GitHub Apps and deploy keys independently. Public forks are expected.
- [ ] Enforce the main ruleset against deletion and non-fast-forward updates. Limit changes to branches, tags and releases to approved writers. Confirm effective access from a separate read-only account.
- [ ] Enable Dependabot alerts, secret scanning, push protection and private vulnerability reporting where available. Verify a private reporting channel. Check Actions defaults, workflow permissions, secrets and recent run logs. No dependency update PRs are scheduled.
- [ ] Verify organization billing, LFS bandwidth and budget alerts. Measure the hydrated archives with `du -ch packages/*.zip` and account for historical LFS versions.
- [ ] Review reachable commits and references for personal information. Old clones, retained objects, logs and local backups may preserve prior metadata. Never upload the backup. Re-clone after the history change or replay unpublished work onto current main.

## Candidate verification

Use Blender 4.3.2, Python 3.12, NumPy, Git LFS, Node.js, npm and FFmpeg as described in [development](DEVELOPMENT.md). Start with a clean checkout.

```sh
git lfs pull
git lfs fsck
python3 tools/preflight.py
python3 -m unittest discover -s tests
python3 tools/validate.py --full
npm audit --prefix catalog --ignore-scripts --audit-level=moderate
npm audit --prefix tools/library --ignore-scripts --audit-level=moderate
```

The Library integrity workflow runs on main with a read-only token and a pointer-only checkout. It scans reachable Git text for selected secret patterns and no-reply addresses, compares file hashes and LFS pointers with assets.sha256, validates catalog metadata and audits both npm lockfiles. Full asset verification still requires downloaded objects. The pattern scan cannot clear binary content, private references, third-party rights or every possible secret.

- [ ] Compare both Kestrel resolutions, inspect each ZIP and its notices, review all Blender scenes with auto-execution disabled and run the [viewer smoke test](PHASE-4.md).
- [x] Check all eleven ZIPs against [assets.sha256](../assets.sha256). Update [release notes](../CHANGELOG.md) with the exact revision, known limitations and reviewed assets.
- [x] Record the eleven-kit private candidate scope and validate separate distribution manifests.
- [ ] Complete outstanding GitHub and billing checks, review the destination and obtain explicit publication approval before any public release. Keep the mixed source history private.

# Phase 7 · Private v1.0.0-rc.1

The owner directed inclusion of all eleven kits with the existing disclaimers. [Release decisions](../release-plan.json) bind this selection to the package hashes at source commit `c030514cdcd0fc3c43c0c64bb06ec2158c6b2c20`. Approval in this plan means inclusion in the private candidate. It grants no authority to publish, tag, or change repository visibility.

## Scope

- Kestrel, Strider 06, Nova, Orbit, Vesper, Iris and Bay Horse retain the supplied concept, motion, font and source credits. Preserve the CC0 notices. Iris remains silent.
- Cobra Alpine, Ford Bronco DR including Ridge, Red Canyon and M4 Studio are included as independent studies. Red Canyon contains the Bronco. The aircraft soundtrack is omitted. Preserve the [trademark notice](../TRADEMARKS.md) and each kit's third-party notices. These four kits have specific design or mark considerations. No independent legal clearance is claimed.
- [CC BY 4.0](../ASSET-LICENSE.md) applies to original asset content to the extent of rights held. Third-party rights stay with their holders. The software and developer documentation retain [MIT](../LICENSE).

## Rebuild and inspect

The eleven staged archives total 1,002,052,463 bytes. The [candidate checksums](v1.0.0-rc.1.sha256) record the private build. ZIP compression can vary between toolchains. Use Python 3.12.14 and zlib 1.3.2 for byte comparison.

Use a clean, hydrated checkout. Run the [full validation sequence](RELEASE.md) first.

```sh
python3 tools/release.py
python3 tools/release.py --verify
cd build/phase7/v1.0.0-rc.1
sha256sum -c SHA256SUMS
sha256sum -c ../../../docs/v1.0.0-rc.1.sha256
```

The builder refuses to overwrite an existing candidate. Move it aside before a rebuild. The output contains only the selected ZIPs, README, index and checksums. It contains no Git history. The builder compares the input ZIPs against the pinned plan, copies original payloads, updates distribution manifests, removes obsolete private wording in two readmes and regenerates checksums. It reopens every archive and checks member names and bytes. The source manifests stay private and pending. Only the distribution copies use `review=approved` and `release=true` to indicate selection. Neither flag means the kit was uploaded.

For future revisions, mark changed packages pending and update their pins after inspection. Review pending kits separately with `--review`. Unknown kits must start on hold. Review the allowlist and record owner direction before adding new approvals. A held or pending kit cannot enter the approved output. The catalog validator checks the plan on every main build.

## GitHub review

The private repository had only main and no tags at the source revision. Issues were enabled with collaborator-only PRs. The collaborator inventory showed the expected owner as the only writer. The workflow uses read-only contents, a pinned checkout, no persisted credentials and no pull request trigger.

GitHub reported main unprotected and denied ruleset creation on the current private plan. The integration could not verify teams, write deploy keys, default Actions permissions, Dependabot alerts, secret scanning or push protection. Private reporting returned 404. Review organization access and installed apps with an administrator. Run `python3 tools/github_security.py` again after settings changes. Treat every CHECK as unresolved. Keep the source private. Review the standalone output and destination controls before authorizing any publication.

## Git LFS estimate

The eleven source ZIPs total 1,010,102,270 bytes (0.941 GiB). A hydrated current checkout uses 2.113 GiB of LFS content. Distinct objects in locally reachable history total 5.326 GiB. Retained remote objects and other organization repositories can increase billed usage.

[GitHub allowances](https://docs.github.com/en/billing/concepts/product-billing/git-lfs) include 10 GiB each for storage and monthly bandwidth on Free for organizations or 250 GiB each on Team. The [calculator](https://github.com/pricing/calculator?feature=lfs) lists extra storage at USD 0.07 per GiB-month and transfer at USD 0.0875 per GiB. A hundred complete source ZIP downloads via LFS would use about 94.1 GiB. With the full Free allowance remaining and paid overages enabled, that would be about USD 7.36 in transfer. With the full Team allowance it would be zero. Storage is prorated. Organization usage and budget endpoints returned 403, so the actual bill and limits remain unverified. No plan or spending changes were made.

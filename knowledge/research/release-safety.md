# Release safety: what leaks, what auto-publishes and what can be undone

Fetched 2027-01-01 from the official pages listed below (latest versions then: gh 2.108.0, npm 12.2.3, Rust 1.101.0). npm facts are from the v11 docs. How the publish commands read their options comes from their own main-branch source of that day (twine 7.0.0, wrangler 4.177.0, netlify-cli 27.33.0, vercel 69.12.0, pnpm 12.31.0), which can be ahead of an installed version. TTL 30 days.

"Technique" marks a practical method that no official page prescribes. No command here was run, except for the npm path facts: they come from public registry records and from a pretend registry on one computer, 2027-01-02.

## Rules for every type
- List the exact built artifact, then publish that same file without rebuilding.
- Use the staging step where there is one: a draft release, `npm stage publish`, `vercel deploy --dry`.
- A tag or branch push counts as a publish until the workflows and the host's Git integration have been read.
- Rotate a leaked secret first. Takedowns rarely remove every copy.
- Provenance shows where a build came from, not that it is clean. [GH-ATT] [NPM-PROV]

## 1. App builds on GitHub Releases
- Draft first: `gh release create TAG FILES --draft --verify-tag`. Without `--verify-tag` a missing tag is created from the default branch. Only users with push access see draft listings. [GH-CLI-REL] [GH-REST-REL]
- Check `gh release view TAG --json isDraft,isImmutable,assets`; REST assets carry `digest`. Source archives of the whole tag ship too. [GH-CLI-VIEW] [GH-REST-ASSET] [GH-REL]
- Immutable releases lock assets and tag at publish, for future releases only. A deleted one's tag name can't be reused. Title and notes stay editable. [GH-IMM] [GH-IMM-SET]
- Build paths: .NET `PathMap` or `ContinuousIntegrationBuild=true`, PDBs are on by default (`DebugType=none` stops them); Go `-trimpath`, `-buildvcs=false`; Rust `trim-paths = "object"` (1.101+, default none) or `--remap-path-prefix`, which misses linker paths; C/C++ `-ffile-prefix-map`. [CS-ADV] [CS-GEN] [NET-PROPS] [GO-CMD] [CARGO-PROF] [RUSTC-REMAP] [REPRO]
- Technique: search the final files for the home folder and user name, UTF-16 included. Packed binaries can hide a match.
- Attestations from a public repository go to a permanent public log. [GH-ATT]
- Automatic: `push: tags` and `on: release` workflows; draft created, edited and deleted don't trigger. [GH-EVENTS]

## 2. Packages
- npm: `npm pack --dry-run`; prefer `files`; an `.npmignore` switches `.gitignore` off; `prepublishOnly` runs only on publish, so publish the inspected tarball. New packages are public by default, with a scope too (`--access=restricted` changes that). `"private": true` blocks publishing. [NPM-PUB] [NPM-SCRIPTS] [NPM-PKG]
- npm staging (11.15.0+): approval needs 2FA; a new name gets a public `0.0.0-stage` placeholder at once. [NPM-STAGE]
- PyPI: list the sdist and the wheel (technique); author email is metadata. [SETUPTOOLS] [PY-META]
- NuGet: list the nupkg (technique); `Content` items are packed by default; `IncludeSource` adds source and PDBs. [NUGET-MSB]
- crates.io: `cargo package --list`, `cargo publish --dry-run`; `include` turns gitignore off; `.cargo_vcs_info.json` ships; `publish = false` blocks. [CARGO-PUB] [CARGO-MAN] [CARGO-PKG]
- Trusted publishing: npm 11.5.1+ (no self-hosted runners), PyPI (15-minute tokens), NuGet (1-hour keys). [NPM-TP] [PYPI-TP] [NUGET-TP]
- Undo:
  - npm: 72 hours if nothing depends on it; later only with no dependents, under 300 downloads in the last week and one owner. Versions are never reusable; 24-hour wait after removing all versions. [NPM-UNPUB]
  - PyPI: deletion is permanent, filenames never reusable; yank is non-destructive, whole releases only. [PYPI-DEL] [PYPI-TROUBLE] [PYPI-YANK]
  - NuGet: unlist only; exact-version installs still work. [NUGET-DEL]
  - crates.io: yank deletes nothing. A crate can be deleted under 72 hours old, or later with one owner, under 1,000 downloads a month; never with dependents. [CARGO-PUB] [CRATES-POL]
  - Go: the public mirror doesn't take removal requests; `retract` only warns. [GO-PROXY] [GO-MOD]

## 3. Container images
- `docker history --no-trunc`; build args and ENV persist, so use `RUN --mount=type=secret`. [DK-HIST] [DK-SEC] [DK-CHECK]
- A file deleted in a later layer is still in the earlier one. Check `.dockerignore`, including Dockerfile-specific ones. [DK-LAYER] [DK-CTX]
- `mode=max` provenance exposes build args, and build-push-action uses it for public repositories. [DK-PROV] [DK-GHA]
- GHCR starts private; once public, it can't go private again. A workflow's package inherits the repository's visibility. [GHCR-VIS] [GHCR-ACT]
- Undo: Docker Hub immutable tags can't be deleted and a repository delete is final. GHCR public versions over 5,000 downloads need Support; restore within 30 days. [DH-IMM] [DH-DEL] [GH-PKG-DEL]

## 4. Websites
- `NEXT_PUBLIC_`, `VITE_` and `REACT_APP_` values are in the browser bundle. [NEXT-ENV] [VITE-ENV] [CRA-ENV]
- Production source maps are off by default in Next.js and Vite. [NEXT-MAP] [VITE-BUILD]
- Previews: Cloudflare Pages public by default; Vercel new projects protected except production domains; Netlify private by default only for teams created from 2026-07-28 on credit-based plans. [CF-PREV] [VC-AUTH] [VC-PROT] [NL-VIS]
- `vercel deploy --dry --json` lists the upload. GitHub Pages is public even from a private repository. [VC-CLI] [GH-PAGES]
- Automatic: every push on a connected host. [VC-GIT] [NL-DEPLOY] [CF-GIT] [GH-PAGES-SRC]
- Undo: a rollback leaves the old deployment up, so delete it too. Clean-up: Netlify 30 or 90 days; Cloudflare 30 days except the 100 newest. [VC-ROLL] [NL-MAN] [CF-ROLL]

## 5. A repository going public, or a push to a public one
- Scan all history (`gitleaks git --log-opts="--all" --redact -v .`) and list author and committer emails (technique). The email block checks only the latest commit. [GITLEAKS] [GH-EMAIL-BLOCK]
- Going public exposes Actions history and logs and disables push rulesets. [GH-VIS]
- Push protection is on per account for public repositories and can be bypassed with a reason. [GH-PP]
- After a rewrite and force push, commits stay reachable by SHA, in forks and clones, and through pull requests; `refs/pull/` is read-only. Support removes only data that rotation can't fix. [GH-SENS] [GH-PR-REF]
- Going private again leaves forks public. [GH-VIS]
- Safest: export a clean tree into a new repository with new history.
- A push of more than three tags at once creates no workflow event. [GH-EVENTS]

## 6. Wikis, docs and pictures
- `exiftool -a FILE`, then `-All=` for images. It can't securely clean PDFs. Look at every screenshot by eye. [EXIF]
- A wiki is its own Git repository, live on a push to its default branch. [GH-WIKI-EDIT]
- Attachments upload at once, are public in public repositories, and can outlive the text that linked them. [GH-ATTACH] [GH-ANON]

## 7. Public text
- Anyone with read access sees edit history. Delete the revision as well as editing. [GH-EDIT]
- Secret gists aren't private, and a public gist can't be made secret. [GH-GIST]
- `gh pr create` can push or fork, even with `--dry-run`; `--head` skips it. [GH-CLI-PR]

## Publish commands that are easy to miss
- `npm version` (postversion), `lerna version`, `git push` with `push.followTags`, `gh workflow run`, `gh release edit --draft=false`, `gh repo edit --visibility public`. [NPM-VER] [LERNA] [GIT-PUSH] [GH-CLI-WF]
- `docker buildx build --push`, `bake --push`, `compose build --push`, .NET `ContainerRegistry`, `nuget push` sending the `.snupkg`, bare `vercel`. [DK-BUILDX] [NET-CONT] [NUGET-PUB]
- A command match can't see `gh api` or `curl` writes, MCP or browser tools, or wrapper scripts.

## What each publish command really sends
- `podman push IMAGE [PLACE]`: the first word is the local image. A place such as `dir:` or `oci-archive:` is local. [PODMAN]
- `twine upload`, `uv publish`, `gh release create` and `upload`, and `dotnet nuget push` fill in a quoted pattern themselves; NuGet adds `.nupkg` to it. [TWINE] [UV] [GH-UP] [NUGET-SRC]
- `npm publish FILE.tgz` makes the file's full path on your computer public: the version's record keeps it in `_resolved`, and `_from` holds the path from the command, tidied (`./a/../x.tgz` becomes `file:x.tgz`). Seen on the public registry in records made with npm 11.5.1 and 12.2.3. A relative path doesn't help. [NPM-SRC]
- npm takes shortened words as well: `npm pub` publishes (npm 11, tried 2027-01-01).
- No npm option to leave it out was found, and no npm issue about it. A copy of the checked file, published from a neutral folder, shows only that folder (npm 11, tried 2027-01-01). Publishing the folder itself avoids the field but packs again.
- `pnpm publish FILE.tgz` up to version 10 hands the file to npm, so the same holds (version 9, tried 2027-01-01). pnpm 11 and 12, yarn 1 and bun 1.5.0 don't add the path. (their own code)
- Only the file name goes out with `twine upload`, `uv publish` and `gh release upload`. `dotnet nuget push` sends a fixed name, and `cargo publish` takes no file. [TWINE] [UV] [GH-UP]
- `gem push` with an attestation, which GitHub Actions can add by itself, sends the path as typed; without one it sends no name. Whether rubygems.org shows it is unknown. (rubygems 4.1.4, its own code)
- Twice the same option: the last one counts for twine's `-r` and npm's `--registry`. twine's `--repository-url` beats `-r`, and twine takes shortened options. npm's command line beats `publishConfig`, but a registry for the package's scope (`@scope:registry`) beats both (npm 11, its own code). pnpm also takes `--config.registry=URL`. [TWINE] [NPM-SRC] [PNPM-SRC]
- `npm publish FOLDER/NAME.tgz` with one folder and no `./` in front means the GitHub repository FOLDER/NAME.tgz (npm 11, its own code).
- `new` is another name for `create` in `gh release`, `gh repo`, `gh pr`, `gh issue` and `gh gist`. (`--help`, 2027-01-01)
- `uv publish` sends a `.publish.attestation` that lies beside the package, unless `--no-attestations` is there. (`--help`, 2027-01-01)
- `wrangler pages deploy`: `functions` from the current folder, `_worker.js` from the site folder. It skips `.git`, `node_modules` and `.DS_Store`, but not `.env`. [CF-SRC]
- `netlify deploy --no-build`: also functions, server, edge functions, blobs, deploy-config and database migrations under `.netlify/`, and the settings. [NL-SRC]
- `vercel deploy --prebuilt`: also every file that `filePathMap` in a `.vc-config.json` names, `.env*` included. [VC-SRC]
- `docker save REF` holds the whole index with its attestations when all parts are on this computer; `docker save NAME` without a tag holds every tag. From the source, not tried. [MOBY]
- A repository that becomes public also shows refs outside branches and tags, and its wiki (inferred). [GH-REFS] [GH-WIKI]

## Unknown
Draft asset URLs without push access; release-note edit history; pulling a deleted image by digest; the visibility of a Docker Hub repository made by a first push; crates.io trusted publishing; whether force pushes from a repository's private time show in its public activity list; whether GitHub strips image metadata.

## Primary sources
GitHub Docs, under https://docs.github.com/en/ :
- [GH-REL] repositories/releasing-projects-on-github/about-releases · [GH-REST-REL] rest/releases/releases · [GH-REST-ASSET] rest/releases/assets
- [GH-IMM] code-security/concepts/supply-chain-security/immutable-releases · [GH-IMM-SET] code-security/how-tos/secure-your-supply-chain/establish-provenance-and-integrity/prevent-release-changes · [GH-VERIFY] code-security/how-tos/secure-your-supply-chain/secure-your-dependencies/verify-release-integrity
- [GH-ATT] actions/concepts/security/artifact-attestations · [GH-ATT-HOW] actions/how-tos/secure-your-work/use-artifact-attestations/use-artifact-attestations · [GH-EVENTS] actions/reference/workflows-and-actions/events-that-trigger-workflows · [GH-ART] actions/how-tos/manage-workflow-runs/download-workflow-artifacts
- [GH-SENS] authentication/keeping-your-account-and-data-secure/removing-sensitive-data-from-a-repository · [GH-ANON] authentication/keeping-your-account-and-data-secure/about-anonymized-urls
- [GH-VIS] repositories/managing-your-repositorys-settings-and-features/managing-repository-settings/setting-repository-visibility · [GH-FORKS] pull-requests/reference/forks · [GH-PR-REF] pull-requests/collaborating-with-pull-requests/reviewing-changes-in-pull-requests/checking-out-pull-requests-locally
- [GH-PP] code-security/concepts/secret-security/push-protection · [GH-SS] code-security/concepts/secret-security/secret-scanning
- [GH-EMAIL] account-and-profile/how-tos/email-preferences/setting-your-commit-email-address · [GH-EMAIL-BLOCK] account-and-profile/how-tos/email-preferences/blocking-command-line-pushes-that-expose-your-personal-email-address
- [GH-PAGES] pages/getting-started-with-github-pages/creating-a-github-pages-site · [GH-PAGES-SRC] pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site · [GH-PAGES-UN] pages/getting-started-with-github-pages/unpublishing-a-github-pages-site · [GH-JEKYLL] pages/setting-up-a-github-pages-site-with-jekyll/about-github-pages-and-jekyll
- [GHCR-VIS] packages/learn-github-packages/configuring-a-packages-access-control-and-visibility · [GHCR-ACT] packages/managing-github-packages-using-github-actions-workflows/publishing-and-installing-a-package-with-github-actions · [GH-PKG-DEL] packages/learn-github-packages/deleting-and-restoring-a-package
- [GH-WIKI] communities/documenting-your-project-with-wikis/about-wikis · [GH-WIKI-EDIT] communities/documenting-your-project-with-wikis/adding-or-editing-wiki-pages · [GH-EDIT] communities/moderating-comments-and-conversations/tracking-changes-in-a-comment
- [GH-GIST] get-started/writing-on-github/editing-and-sharing-content-with-gists/creating-gists · [GH-ATTACH] get-started/writing-on-github/working-with-advanced-formatting/attaching-files · [GH-ISSUE-DEL] issues/tracking-your-work-with-issues/administering-issues/deleting-an-issue

GitHub CLI, under https://cli.github.com/manual/ : [GH-CLI-REL] gh_release_create · [GH-CLI-VIEW] gh_release_view · [GH-CLI-ATT] gh_attestation_verify · [GH-CLI-PR] gh_pr_create · [GH-CLI-WF] gh_workflow_run

npm, under https://docs.npmjs.com/ : [NPM-UNPUB] policies/unpublish · [NPM-PUB] cli/v11/commands/npm-publish · [NPM-VER] cli/v11/commands/npm-version · [NPM-SCRIPTS] cli/v11/using-npm/scripts · [NPM-PKG] cli/v11/configuring-npm/package-json · [NPM-STAGE] staged-publishing · [NPM-TP] trusted-publishers · [NPM-PROV] generating-provenance-statements

Python: [PYPI-DEL] https://docs.pypi.org/project-management/storage-limits/ · [PYPI-YANK] https://docs.pypi.org/project-management/yanking/ · [PYPI-TROUBLE] https://docs.pypi.org/publishing/troubleshooting/ · [PYPI-TP] https://docs.pypi.org/trusted-publishers/ · [SETUPTOOLS] https://setuptools.pypa.io/en/latest/userguide/miscellaneous.html · [PY-META] https://packaging.python.org/en/latest/specifications/core-metadata/

Microsoft, under https://learn.microsoft.com/en-us/ : [NUGET-DEL] nuget/nuget-org/policies/deleting-packages · [NUGET-TP] nuget/nuget-org/trusted-publishing · [NUGET-PUB] nuget/nuget-org/publish-a-package · [NUGET-MSB] nuget/reference/msbuild-targets · [NUGET-DELCMD] dotnet/core/tools/dotnet-nuget-delete · [CS-ADV] dotnet/csharp/language-reference/compiler-options/advanced · [CS-GEN] dotnet/csharp/language-reference/compiler-options/code-generation · [NET-PROPS] dotnet/core/project-sdk/msbuild-props · [NET-CONT] dotnet/core/containers/publish-configuration

Rust, Go, C: [CARGO-PUB] https://doc.rust-lang.org/cargo/reference/publishing.html · [CARGO-MAN] https://doc.rust-lang.org/cargo/reference/manifest.html · [CARGO-PKG] https://doc.rust-lang.org/cargo/commands/cargo-package.html · [CARGO-PROF] https://doc.rust-lang.org/cargo/reference/profiles.html · [CARGO-UNST] https://doc.rust-lang.org/cargo/reference/unstable.html · [RUSTC-REMAP] https://doc.rust-lang.org/rustc/remap-source-paths.html · [CRATES-POL] https://crates.io/policies (read from its source in github.com/rust-lang/crates.io) · [GO-CMD] https://pkg.go.dev/cmd/go · [GO-MOD] https://go.dev/ref/mod · [GO-PROXY] https://proxy.golang.org/ · [GCC] https://gcc.gnu.org/onlinedocs/gcc/Overall-Options.html · [REPRO] https://reproducible-builds.org/docs/build-path/

Docker, under https://docs.docker.com/ : [DK-SEC] build/building/secrets · [DK-CHECK] reference/build-checks/secrets-used-in-arg-or-env · [DK-CTX] build/concepts/context · [DK-HIST] reference/cli/docker/image/history · [DK-LAYER] engine/storage/drivers · [DK-PROV] build/metadata/attestations/slsa-provenance · [DK-SBOM] build/metadata/attestations/sbom · [DK-GHA] build/ci/github-actions/attestations · [DK-BUILDX] reference/cli/docker/buildx/build · [DH-CREATE] docker-hub/repos/create · [DH-TAGS] docker-hub/repos/manage/hub-images/manage · [DH-IMM] docker-hub/repos/manage/hub-images/immutable-tags · [DH-DEL] docker-hub/repos/delete · [DH-AUTO] docker-hub/repos/manage/builds/setup

Web: [NEXT-ENV] https://nextjs.org/docs/app/guides/environment-variables · [NEXT-MAP] https://nextjs.org/docs/app/api-reference/config/next-config-js/productionBrowserSourceMaps · [VITE-ENV] https://vite.dev/guide/env-and-mode · [VITE-BUILD] https://vite.dev/config/build-options · [CRA-ENV] https://create-react-app.dev/docs/adding-custom-environment-variables/ · [VC-PROT] https://vercel.com/docs/deployment-protection · [VC-AUTH] https://vercel.com/docs/deployment-protection/methods-to-protect-deployments/vercel-authentication · [VC-GIT] https://vercel.com/docs/git · [VC-CLI] https://vercel.com/docs/cli/deploy · [VC-IGN] https://vercel.com/docs/deployments/vercel-ignore · [VC-BUILD] https://vercel.com/docs/builds/build-features · [VC-ROLL] https://vercel.com/docs/instant-rollback · [VC-RET] https://vercel.com/docs/security/deployment-retention · [NL-VIS] https://docs.netlify.com/manage/security/secure-access-to-sites/project-visibility/ · [NL-SEC] https://docs.netlify.com/build/environment-variables/secrets-controller/ · [NL-DEPLOY] https://docs.netlify.com/deploy/create-deploys/ · [NL-PREV] https://docs.netlify.com/deploy/deploy-types/deploy-previews/ · [NL-MAN] https://docs.netlify.com/deploy/manage-deploys/manage-deploys-overview/ · [CF-PREV] https://developers.cloudflare.com/pages/configuration/preview-deployments/ · [CF-GIT] https://developers.cloudflare.com/pages/configuration/git-integration/ · [CF-ROLL] https://developers.cloudflare.com/pages/configuration/rollbacks/

Tools: [GIT-PUSH] https://git-scm.com/docs/git-push · [GITLEAKS] https://github.com/gitleaks/gitleaks · [EXIF] https://exiftool.org/exiftool_pod.html · [LERNA] https://lerna.js.org/docs/features/version-and-publish · [SEMREL] https://semantic-release.gitbook.io/semantic-release/usage/configuration (says it is discontinued; the official docs moved to semantic-release.org) · [GORELEASER] https://goreleaser.com/customization/publish/scm/

Verification targets: before relying on a check, re-read the registry's unpublish policy, the host's preview default for that team or project, the installed npm, gh and Rust versions against the version gates above, and whether the repository has immutable releases on.

Source files on GitHub, as owner/repository/path:
- [PODMAN] containers/podman/blob/main/cmd/podman/images/push.go · [TWINE] pypa/twine/tree/main/twine · [UV] astral-sh/uv/blob/main/crates/uv-publish/src/lib.rs · [GH-UP] cli/cli/blob/trunk/pkg/cmd/release/shared/upload.go
- [NUGET-SRC] NuGet/NuGet.Client/blob/dev/src/NuGet.Core/NuGet.Protocol/Utility/LocalFolderUtility.cs · [NPM-SRC] npm/cli/blob/latest/lib/commands/publish.js · [PNPM-SRC] pnpm/pnpm/blob/main/pnpm/crates/cli/src/config_overrides.rs
- [CF-SRC] cloudflare/workers-sdk/tree/main/packages/wrangler/src/pages · [NL-SRC] netlify/cli/tree/main/src/utils/deploy · [VC-SRC] vercel/vercel/blob/main/packages/client/src/utils/index.ts · [MOBY] moby/moby/tree/master/daemon/containerd

GitHub Docs: [GH-REFS] https://docs.github.com/en/rest/git/refs · [GH-WIKI] https://docs.github.com/en/communities/documenting-your-project-with-wikis/about-wikis

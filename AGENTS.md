# AGENTS.md

Guide for Immich on Unraid, built with [Zensical](https://zensical.org) and published with GitHub Pages.

## Layout

- `docs/` — the pages. The order is in the `nav` section of `mkdocs.yml`.
- `assets/images/` — screenshots. `docs/assets` is a symbolic link to `assets`.
- `overrides/`, `docs/javascripts/`, `docs/stylesheets/` — zoom and large view for diagrams, and IP replacer
- `docs/fonts/`, `docs/javascripts/vendor/` — fonts and Mermaid from other projects, with their licenses
- `scripts/` — see [scripts/README.md](scripts/README.md) for each script and its purpose
- The container templates are in a second repository: https://github.com/rorar/unraid-templates. A change there can break this guide, for example a renamed container.

## Rules

- `main` is protected. Use a branch and a pull request. A merge publishes the site at once.
- Indent nested lists and code blocks inside lists with 4 spaces.
- Write placeholders such as `<your-unraid-ip>` as inline code. The browser hides them otherwise.
- An install page has two tabs: `Option A: Community Apps` and `Option B: Terminal`. Keep these labels unchanged, because the site links tabs by label. The store shows `<Name>` of a template, and the template list shows its file name.
- Test a store quicklink in Unraid. The search does not always find names with hyphens.
- Download a template with `wget -N -P <folder> <url>`. Without `-N`, `wget` keeps the old file and saves the new one as `.xml.1`.
- Do not write `wget ... | bash`. uBlock Origin blocks the copy button for it. Use `wget -nv -O /tmp/<script> <url> && bash /tmp/<script>`.
- Show a button as an image if `assets/images/` has one. Copy the notation from another page, with `{: .inline-button }`.
- Icons belong into `templates/docker_icons/` of unraid-templates. Do not link to icons in other projects.
- Do not rename or remove a page or a heading without need. Templates, forum posts and issues link to them. `check_guide.py` knows some of these links, see `LINKED_ELSEWHERE`.
- State which versions a page was tested with, and name what was not tested.

## Before a new Immich or PhotoMigrator version goes into the guide

1. Rehearse the upgrade with `scripts/dev/rehearse-upgrade.sh`
2. Compare the default values in Step 10 with the new version
3. Update the template repository first, then this guide
4. Update the tested versions in `README.md` and `docs/index.md`

## Validate

```bash
pip install -r requirements.txt
zensical build --clean --strict
python scripts/check_guide.py --site site
python scripts/dev/test_diagram.py   # after a change of the diagram or its viewer
shellcheck scripts/*.sh scripts/dev/*.sh
```

## Publishing

- A merge into `main` starts `deploy-docs.yml`: build and check, publish, then check the live website. `version.txt` on the website names the published commit.
- To go back to an older version, open its run under Actions and re-run the job `deploy`. This works for 30 days, and only for runs that also have the jobs `build` and `verify`. Then revert the pull request, because the next merge publishes `main` again.
- Older runs only write to the branch `gh-pages`, which is not published any more. To go back to that time, set **Settings > Pages > Source** to this branch and revert the workflow.
- Do not re-run only the job `build`. It adds a second artifact, and `deploy` then stops.

## Versions

- The settings stay in `mkdocs.yml`, which Zensical reads too. Do not add a `zensical.toml`, because Zensical then ignores `mkdocs.yml`.
- Zensical ignores plugins that it does not know, without a message. Look them up in [its list](https://zensical.org/docs/compatibility/mkdocs/plugins/) first.
- Every pull request is compared with its target branch. A lost page or heading stops it. If only the versions change, every other difference stops it too. If a difference is correct, add it to `EXPECTED` in `scripts/dev/compare_site.py`.
- If `main` itself does not build, this comparison fails for the repair too. The maintainer can merge it with the exception for administrators.
- `requirements.txt` holds fixed versions with checksums. Do not edit it. Change `requirements.in`, then run `pip-compile --generate-hashes --strip-extras requirements.in` with Python 3.12. The same applies to `requirements-test.txt`, which is only for the browser test.
- `docs/fonts/` and `docs/javascripts/vendor/` hold copies of fonts and Mermaid, so that readers do not load them from Google or unpkg.com. Dependabot does not update them. `check_guide.py` reports it if the theme needs another major version of Mermaid. Then take `mermaid.tiny.js` from the npm package `@mermaid-js/tiny`.
- GitHub Actions use a commit hash, with the version as a comment
- Dependabot opens pull requests for new versions. Merge them when the check is green.

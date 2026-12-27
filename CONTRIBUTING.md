# Contributing

Thank you for helping to improve this guide. Corrections of a single line are welcome too.

## Report a problem

[Open an issue](https://github.com/rorar/immich-unraid-manual/issues) and include:

- the page and the step
- what you expected, and what happened
- your versions of Unraid and Immich
- the name of the template, and whether it came from Community Apps or the terminal
- the last lines of the log, for example `docker logs --tail 30 immich-server`

**Remove passwords, API keys and public addresses before you post a log or a screenshot.**

Did you find a security problem? Please follow [SECURITY.md](SECURITY.md) and do not open an issue.

Problems with a template belong in [rorar/unraid-templates](https://github.com/rorar/unraid-templates/issues).

## Send a change

Everything reaches `main` through a pull request, including the changes of the maintainer.

1. Fork the repository and create a branch
2. Keep the change small. One topic per pull request is easier to review.
3. Run the checks below
4. Open the pull request. Say what you changed, how you tested it, and what you did not test.

For your first pull request, the automatic checks start after the maintainer allows them.

## Rules

- Follow the rules for pages, commands and images in [AGENTS.md](AGENTS.md). They apply to people too.
- Link to images and icons in this repository or in `rorar/unraid-templates`. Files in other projects can move or change.
- Readers run the scripts as root. A script must say what it changes, and must not load code from other sources without a reason in the pull request.
- Do not add passwords, API keys, private addresses or names of your own server.

## Check your change

```bash
pip install -r requirements.txt
mkdocs build --strict --site-dir site
python scripts/check_guide.py --site site
shellcheck scripts/*.sh scripts/dev/*.sh   # only if you changed a script
mkdocs serve   # shows the guide at http://127.0.0.1:8000
```

## License

Your contribution is published under the license of this repository, [CC BY 4.0](LICENSE).

# Security

## Report a security problem

Please do not open a public issue. [Report it privately](https://github.com/rorar/immich-unraid-manual/security/advisories/new) on GitHub. Only the maintainer and you can see the report.

Please include:

- the file or page, and what is wrong with it
- what an attacker can do with it, and what they need for that
- the steps to reproduce it, if you have them

One person maintains this project, so there is no guaranteed response time.

## What belongs here

- **Scripts:** readers run the files in `scripts/` as root on their server
- **Commands in the guide** that delete data, open a server to others, or weaken its protection
- **The website:** its scripts in `docs/javascripts/`, and links that lead to harmful content
- **GitHub Actions** in `.github/workflows/`, because they publish the website

For problems in the applications themselves, contact their projects, for example [Immich](https://github.com/immich-app/immich/security) or [Unraid](https://unraid.net/security). The container templates have [their own page](https://github.com/rorar/unraid-templates/security).

## Supported version

Only the current version on `main` gets fixes.

## If you published a password by accident

Did you post a password or an API key in an issue? Change it at once. Deleting the text is not enough, because others can have a copy.

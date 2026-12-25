# Contributing

Thanks for your interest in `zcj-dev/control-station`! This is the control-plane architecture repo linking a US West VPS to a local control station, modularizing VPS / PC / DSH / MCP assets for reproducible deployment. Contributions are welcome.

## How to contribute

1. **Fork** this repository to your own GitHub account.
2. Create a new branch from `main`: `git checkout -b your-change`.
3. Make your changes, then commit with a clear message (see [Commit style](#commit-style)).
4. Push the branch and open a Pull Request against `zcj-dev/control-station:main`.
5. Keep the PR focused on one topic; large refactors should be split into smaller PRs.

## What is welcome

- Fixing typos, broken links, or outdated info in `README.md`
- Improving the orchestrator (`orchestrator/server.py`, `worker.py`, `net.py`), bootstrap script, or secret scanner
- Improving `CONTRIBUTING.md`, `CODE_OF_CONDUCT.md`, `SECURITY.md`, or `.github/` templates
- Improving docs (`docs/ARCHITECTURE.md`, `docs/OPERATIONS.md`)

## What to avoid

- Do **not** commit real secrets, tokens, IPs, or credentials. Use `.env.example` placeholders only.
- Do **not** hardcode `<VPS_TAILSCALE_IP>`, `<PC_TAILSCALE_IP>`, or any real address in code.
- Do **not** modify commit history belonging to other contributors without consent.

## Commit style

Use conventional commits where practical:

```
feat: add something new
fix: fix something broken
docs: documentation only changes
style: formatting
refactor: refactoring code
test: adding missing tests
chore: build process, auxiliary tools
```

Example: `feat(cs): add Bearer token auth to /submit`

## Code of conduct

This project follows the [Contributor Covenant Code of Conduct](./CODE_OF_CONDUCT.md). By participating, you agree to uphold it.

## License

By contributing to `zcj-dev/control-station`, you agree that your contributions will be licensed under the [MIT License](./LICENSE).

## Questions?

Open an [issue](https://github.com/zcj-dev/control-station/issues) or email `jzc181068@gmail.com`.

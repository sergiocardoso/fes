# Security Policy

## Supported versions

| Version | Supported |
|---|---|
| 0.1.x (alpha) | yes |

## Reporting a vulnerability

Please report vulnerabilities privately through GitHub's **Report a
vulnerability** (Security Advisories) on this repository. Do not open a
public issue. Include the affected component, steps to reproduce and impact.

## Security model and limits

- The Bootstrap writes only inside the target repository, refuses paths and
  links that resolve outside it, and writes nothing before the plan is
  approved.
- FES Doctor is read-only except **L3**, which executes the `Testes` and
  `Lint` commands declared in the target's `AGENTS.md`. It runs only with an
  authorization fingerprint bound to the target and to the exact command list,
  without a shell, refusing shell operators and `install`, with a timeout and
  discarding output. **This is not a sandbox**: commands run with your
  permissions. Use `--commands` only on repositories you trust.
- Secret detection (FES Return, Bootstrap) is pattern-based and can miss
  secrets in unknown formats.

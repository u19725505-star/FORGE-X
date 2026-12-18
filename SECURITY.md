# Security policy

## Reporting a vulnerability

Please do not publish credentials, private dataset content, exploitable details, or sensitive logs in a public issue.

Use GitHub's private vulnerability reporting feature if it is enabled for this repository. If private reporting is unavailable, contact the repository owner through the private contact method listed on the GitHub profile.

## Secrets and data handling

- Never commit Hugging Face tokens, API keys, passwords, cookies, or private keys.
- Store required credentials only in GitHub Actions secrets or an approved secret manager.
- Do not print secret values in workflow logs.
- Do not upload gated dataset files or task inputs to public artifacts.
- Keep task outputs and logs free of personal or confidential information.

## Scope

This policy covers the FORGE-X repository, its workflows, and project-maintained scripts. It does not replace the security policies of GitHub, Hugging Face, Google, Kaggle, or the PLE benchmark.

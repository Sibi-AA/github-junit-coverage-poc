# GitHub JUnit Coverage POC

Small Java 21 / Maven / JUnit 5 / JaCoCo project for testing PR coverage enforcement.

## Local run

```sh
mvn clean test jacoco:report
```

Open `target/site/jacoco/index.html` locally. Local Maven runs have **no coverage threshold**.

## GitHub setup

1. Create a **public** personal repository named `github-junit-coverage-poc` (do not initialize it with a README).
2. Push these files to its `main` branch.
3. Go to Settings > Secrets and variables > Actions > Variables and create `MIN_JUNIT_COVERAGE` with value `80`.
4. Create a branch and open a PR to `main`. Under Actions, inspect the `core-junit-coverage` job. Download the `jacoco-report` artifact if needed.
5. After the check has appeared at least once, go to Settings > Rules > Rulesets > New branch ruleset. Target **Default branch**, require status checks to pass, and select `core-junit-coverage` (GitHub Actions as source if offered). Activate only after verifying the check works.
6. Test a PR with threshold `100` to demonstrate failure, then restore `80`. If the variable changes, rerun the check to apply the new value.
7. Test bypass using the options your personal account and repository expose. Personal repositories may not support the same team-based bypass controls as organization repositories.

## Changing default branches

The workflow triggers for PRs to **any** branch, while the ruleset targets GitHub's current **default branch**. This avoids hardcoded branch names. Ensure the workflow is present in the new default branch before switching.

## Important POC caveats

- A personal public repository is useful to test Actions and rulesets, but does not prove organization-level bypass permissions. Verify those later in the work organization.
- The workflow and script live in the PR checkout. For production, protect changes to these files with required reviews or move validation to a trusted reusable workflow.
- Avoid adding `paths` filters or a job-level skip condition to the required check.
- Keep ordinary review and security requirements in separate rulesets so a coverage bypass does not waive them.
- The example measures **overall line coverage**, not changed-line coverage.

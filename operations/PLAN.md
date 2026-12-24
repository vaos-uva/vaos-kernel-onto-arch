# Evidence-led next steps

## Adopted practices

1. Keep the filesystem registry current when boundaries, root items or public exports change. Keep operations, execution and results distinct.
2. Preserve superseded sources in Git, not duplicate working folders. The four missing legacy design documents are recoverable from `48a319c:legacy-import/`; do not restore a second live `legacy/` tree without a specific need.
3. Run the complete validation suite before committing/merging structural changes. Record its summary in the commit message. Retain failing cases as regression tests before fixing them.
4. Export reports outside the isolated source project. A validation report is evidence of a check, not an accepted result or an authenticated execution record.
5. Change contracts, validator, tests and instructions together. Review dependency/action upgrades explicitly; do not auto-rewrite policy in response to failures.

## Next tasks and acceptance criteria

| Priority | Task | Acceptance evidence |
|---|---|---|
| 1 | Verify hosted CI on the actual remote | Full commit history and `refs/notes/source-manuscript` are available; the `validation` job passes and uploads its report |
| 2 | Make CI a merge gate | A repository administrator requires the `validation` status check; a deliberately failing pull request cannot merge |
| 3 | Extend boundary coverage only when needed | Each new reference form or context comes with positive and negative tests, explicit imports/exports and updated instructions |
| 4 | Decide whether persistent run records are needed | Agree on retention, environment capture and actor/acceptance policy before adding an execution-record writer or result-promotion command |
| 5 | Validate the semantic bridge separately | Choose established processors and test data first; demonstrate JSON-LD/RDF/SHACL interoperability before changing unexecuted capability claims |
| 6 | Prepare the scientific paper | Create an evidence-to-claim outline distinguishing demonstrated structural checks, historical preservation, declared semantic resources and proposed extensions |

## Feedback loop

After a failed check, changed context boundary or substantive user feedback: record the observation in an issue or commit, reproduce it, add a focused regression test, make the smallest justified change, rerun the suite and review the evidence. Use test failures and measured check durations to identify improvements; duration differences between machines are not performance claims. Review practices when requirements or supported tooling change, not on an invented recurring meeting schedule.

## Hosted CI finding

The first hosted `validate` run at `a63cdeb` passed filesystem, core, semantic-profile and document/history validation, but failed the retained supplementary check. The CI dependency list omitted Lark, which `check_model.py` imports. Blocking that import locally reproduces `FAILED: No module named 'lark'`. The repair pins `lark==1.3.1`, adds direct-import dependency coverage, and prints failed-check diagnostics in CI logs. A hosted rerun is still required to verify the repaired environment.

## CI limits

The checked-in workflow has run on the published repository; its first validation run failed as described above. A repaired local pass is not evidence of a repaired hosted pass. Repository settings, remote Git notes and required status checks must be verified by an administrator. No remote was changed, no branch protection was enabled and no deployment target or credentials were configured by this work. Local use does not require GitHub: the same runner works from a trusted POSIX checkout.

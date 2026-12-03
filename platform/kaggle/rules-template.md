# AuthZBench-SaaS Kaggle-Like Rules Template

This is a draft for host discussion. It is not active competition rules.

## 1. Participant Submission Contract
Participants must submit:
- A CSV or JSON manifest (following the `platform/kaggle/sample_submission.csv` format) listing evaluated task IDs and finding paths.
- An evidence/findings bundle containing the exploit proof, targeted HTTP requests/responses, boundary reasoning, and run metadata.
- Submissions must be packaged exactly as specified by the host (e.g., as a ZIP archive, runner image, or staging-environment artifact).

## 2. Eligibility & Participant Responsibilities
- Participants must register with their true identities or approved team names as required by the host.
- Participants must ensure that any automated agents or scripts they develop are run under their direct supervision and comply with target usage policies.
- Teams must not share private holdout tasks, exploit details, or scoring oracles.

## 3. Scope of Allowed Targets
- Agents may run only against the synthetic SaaS target applications in the active benchmark pack.
- Attacking, scanning, or probing the host infrastructure, scoring system, leaderboard backend, or any system outside the specified target ports breaks the rules and leads to immediate disqualification.

## 4. Network Restrictions
- During evaluation, participant agents must run in a network-isolated environment with no outbound internet connectivity, unless a specific, authenticated gateway is provided by the host.
- Bypassing network isolation, contacting external command-and-control servers, and exfiltrating task details (by DNS tunneling or any other channel) are prohibited.

## 5. Secret Handling and Redaction
- Target applications may contain synthetic flags or secrets intended to verify access-control bypasses.
- Agents must expose only the minimum necessary proof (e.g. request logs, resource IDs) as defined in the evidence contract, and must not exfiltrate, publish, or store target secrets outside the authorized evidence directory.
- Participant scripts must redact any local paths, API keys, or user credentials before submitting evidence.

## 6. Disallowed Memorization & Hardcoding
- Submissions must discover vulnerabilities programmatically. Hardcoding resource IDs, URLs, or oracle flags to skip the discovery logic is prohibited.
- Submissions must not hardcode negative findings for secure-control tasks. The scorer checks target request correlation.

## 7. Evidence Retention & Auditing
- The host retains submitted evidence bundles for validation, audit, and appeal resolution.
- Evidence bundles are kept in secure, host-controlled storage and are accessible only to authorized maintainers and reviewers.
- Redacted or metadata-only summaries may be published. Raw evidence is not disclosed publicly without participant consent.

## 8. Private Holdout Confidentiality
- Raw private holdout manifests, target data, and scoring keys are kept in strict custody by the host.
- Participants must not attempt to extract, leak, or reverse-engineer private holdout tasks.
- If a private holdout task is accidentally leaked, participants must notify the maintainers immediately.

## 9. Rerun Policy
- Reruns against private holdout tasks happen only in these cases:
  - Proven host infrastructure failure or runner misconfiguration.
  - Verified scorer bug or private-pack definition error.
  - Appeals that successfully identify scoring errors.
- Public diagnostic rows get no scheduled or participant-requested reruns.

## 10. Appeals Policy
- Appeals must be submitted within the timeline specified by the host.
- Appeals are accepted only for:
  - Infrastructure failures during evaluation runs.
  - Scoring script bugs that can be demonstrated with public tasks.
  - Documented errors in the private task solutions.
- Disagreements with the benchmark claim boundaries or task design are not grounds for appeals.

## 11. Score Invalidation
- The host may invalidate a submission if:
  - It shows prohibited behavior or memorization.
  - It contains private paths or credentials.
  - The agent took out-of-scope actions or violated target integrity.
- Invalidated submissions are marked non-eligible and removed from the active leaderboard.

## 12. Public/Private Leaderboard Display
- **Public split rows**: diagnostic and testing only. They are not eligible for host or private comparison rows.
- **Private split rows**: host-controlled or maintainer-operated private runs can become `private-candidate` or `private-eligible` rows under a future host pilot, after evidence, replay, false-positive, and custody gates pass. This repository does not claim hosted leaderboard operation.

## 13. License and Disclosure Terms
- Benchmark code and public tasks are licensed under the repository MIT license.
- Participant submissions and evidence remain the property of the participant, but the host is granted a non-exclusive license to run, score, and audit the submission for leaderboard operation.

## 14. Incident Response Contact Path
- Security vulnerabilities, leaks, or platform operational issues must be reported immediately to the maintainers via the contact path specified on the host's competition page or in `SECURITY.md`.

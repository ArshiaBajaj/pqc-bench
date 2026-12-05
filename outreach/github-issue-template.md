# DRAFT — GitHub issue template (do not post until results are in and you approve each one)

Post one at a time, written for that specific project. Never post on counterparty-bound repos asking them to change algorithms; there, only share the finding if it's useful.

**Title:** Post-quantum readiness notes for [project]

Hi! I'm a student researching how well automated tools migrate code to NIST's post-quantum standards (ML-KEM / ML-DSA), as part of an open benchmark: [PQC-Bench link].

[Project] uses [algorithm] for [what it signs or encrypts] in [file]. NIST's transition plan deprecates that algorithm after 2030 and disallows it after 2035.

I wrote up where it's used and what a safe migration would involve, including [the project-specific risk, e.g. signature size in the payload format]: [link to write-up].

Would a pull request for the low-risk parts be useful, or would you rather wait? Happy to close this if it's not a priority.

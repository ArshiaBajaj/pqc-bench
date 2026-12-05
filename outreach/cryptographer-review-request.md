# DRAFT — review and send yourself (not sent)

**To:** a Georgia Tech School of Cybersecurity and Privacy faculty member or PhD student working on applied or post-quantum cryptography (pick from the school's faculty page)

**Subject:** 20-minute review of a post-quantum migration checklist (student research benchmark)

Dear Professor [Last Name],

I'm a senior at South Forsyth High School researching whether AI coding tools can migrate real code to NIST's post-quantum standards safely. I've built a small benchmark, PQC-Bench: 25 open-source Python, Go and TypeScript projects that use RSA, ECDSA or Ed25519, split into three tiers by who controls the format (the project itself, a public standard like JWT, or an outside party like Apple or AWS).

Before I run any AI tools on it, I want an expert to check my definition of a "correct" migration. The checklist is one page: [link]. In particular, I'm unsure about:

1. whether hybrid signatures should be the default for self-controlled apps today, or pure ML-DSA is fine;
2. whether ML-DSA-44 is ever acceptable for bandwidth-limited cases such as LoRa firmware signing;
3. which hybrid KEM combiner to expect in Python code that doesn't go through TLS.

Would you be willing to spend 20 minutes reading it, or point me to a student in your group who might? I'd credit you as a reviewer if you're comfortable with that.

Thank you for your time,
Arshia Bajaj
[email] · [LinkedIn]

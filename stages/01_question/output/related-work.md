# Initial verified prior-work leads (29 December 2026)

- [Huang et al., ICLR 2024, Large Language Models Cannot Self-Correct Reasoning Yet](https://proceedings.iclr.cc/paper_files/paper/2024/hash/8b4add8b0aa8749d80a34ca5d941c355-Abstract-Conference.html): intrinsic self-correction can degrade reasoning. Motivation, not proof that our protocol works.
- [Kamoi et al., TACL 2024, When Can LLMs Actually Correct Their Own Mistakes?](https://aclanthology.org/2024.tacl-1.78/): reliable external feedback is a key condition; warns about unfair evaluation. Baselines and matched evidence need to be rigorous.
- [Gou et al., ICLR 2024, CRITIC](https://arxiv.org/abs/2305.11738): specifically implements tool-interactive verify-then-correct loops, including local/open models. This is a particularly close comparator, so neither tool-based feedback nor iterative critique is new by itself. Inspect the full paper and source before claiming a distinctive evidence-admission/preservation mechanism.
- [LLMs cannot find reasoning errors, but can correct them given the error location (ACL Findings 2024)](https://aclanthology.org/2024.findings-acl.826/): motivates isolating error identification from revision.

The above are verified paper landing pages/abstracts, not yet a systematic literature review. A narrowly specified correction-admission policy plus measured correct-answer preservation may be an interesting contribution; CRITIC and other conservative revision methods must be compared before calling it original. 

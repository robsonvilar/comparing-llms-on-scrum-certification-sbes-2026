---

# Comparing Large Language Models on Scrum Certification-Style Questions

This repository contains the replication package and data associated with our empirical study evaluating contemporary Large Language Models (LLMs) on Scrum certification-style assessments.

The research investigates the capability, stability, and failure modes of state-of-the-art models when subjected to domain-specific, rule-based questions aligned with the Professional Scrum Master I (PSM I) exam format.

### About the Study

Large Language Models are increasingly evaluated in educational and professional exam-solving contexts. However, software engineering frameworks like Scrum introduce strict boundaries, normative constraints, and precise definitions where even minor linguistic variations can alter the correctness of an answer.

To understand how contemporary LLMs navigate these challenges, this study evaluates **GPT-5 mini**, **Gemini 3 Flash**, and **DeepSeek Chat 3.2** across three dimensions:

* **Accuracy & Stability:** Analyzing how effectively the models perform under different prompting strategies (Zero-Shot, Chain-of-Thought, and Source-Grounded) and whether their responses remain consistent across multiple repeated runs.
* **Task Sensitivity:** Assessing performance across 13 core Scrum subject areas (such as Scrum Values, Events, and Self-Managing Teams) and different question formats (True/False, Single-Answer MCQs, and Multi-Select MCQs).
* **Qualitative Error Patterns:** Examining the root causes of systematic failures to distinguish between intrinsic model limitations (such as difficulty with restrictive wording, modal qualifiers, or strong market bias) and issues stemming from ambiguous question formulations.

By bridging the gap between general academic exam evaluations and Agile software development workflows, this work provides key insights into the reliability of LLMs in highly prescriptive, normative Software Engineering domains.
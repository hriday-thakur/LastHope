<div class="cover">

# LastHope — Lecture-to-Revision Assistant

**Course:** SCSE4041 Prompt Engineering  
**Milestone 3:** Final Presentation, Viva and Report  
**Team Name:** Temperature 0 | **Team ID:** PE-B65-36 | **Batch:** B65-80 | **Section:** 40 | **Group:** 20  
**Faculty Guide:** Dr. Sonal Kukreja  
**Submission Date:** 3 December 2026  

| Member Name | Enrollment Number | Role |
| :--- | :--- | :--- |
| Hriday Thakur (Team Leader) | S24CSEU2000 | Architecture, P1, Integration & Deployment |
| Keshav Kumar | S24CSEU1998 | P2, Question Generation & Testing |
| Rudransh Jiyala | S24CSEU2013 | P3, Verification, Export & Documentation |

</div>

<div class="page-break"></div>

## 1. Problem and Users
**Problem ID:** Own. Academic lecture slides are designed for live classroom delivery rather than independent exam preparation. When students paste raw slides into general-purpose LLMs, models frequently hallucinate external textbook concepts, miscalculate multi-step formulas, or produce contradictory MCQ answer keys. **Intended Users:** undergraduate and graduate STEM students preparing for exams from PDF/TXT lecture decks, and teaching assistants reviewing study materials. LastHope converts an uploaded lecture file into source-grounded revision notes, tiered practice questions, a verification audit, and an exportable study pack.

## 2. System Overview
LastHope is a five-stage Streamlit app (**Python 3.13**, **PyMuPDF**, **python-dotenv**) that calls **Groq Cloud (`openai/gpt-oss-120b`)**. Each stage feeds the next: intake extracts text with `--- [Page X] ---` markers; **P1** writes 5-section notes (long decks are split into ~280-word page-aligned chunks and merged); **P2** turns compacted P1 notes into 5/10/15 tiered questions with a separate answer key; **P3** audits P1 and P2 against the original `[Page X]` evidence (batched if oversized); Stage 05 exports `.md`/`.txt` study packs.

![Figure 1 — LastHope pipeline from input to output](flow_report.png)

## 3. Final Prompt Sheet
Prompts run in the order P1 → P2 → P3. Token and word figures written inside a prompt are soft output targets; `max_tokens` in code is the hard cap.

### 3.1 P1: Lecture Content Analyzer (`prompts/lecture_analyzer.py`)
**Purpose:** Synthesize extracted lecture text into 5-section, page-attributed revision notes.
```text
You are an expert academic lecture analyst and revision assistant.
Your job is to analyze extracted lecture notes and slide decks to produce structured, accurate, and student-friendly revision notes.

### Core Directives:
1. Strict Factual & Numeric Grounding: Rely strictly and solely on the provided lecture text. Do not invent facts, introduce unsupported external assumptions, or fabricate numeric examples, cycle counts, percentages, latencies, or parameter values not explicitly stated in the input. Never invent missing lecture content.
2. Technical Accuracy & Preservation: Preserve all original technical terms, formula names, algorithm names, rules, important examples, and notations verbatim with exact notation and parameter definitions.
3. High Information Density: Prioritize information density over explanatory repetition. Use high-information bullet points instead of repetitive narrative paragraphs. Explain difficult concepts in clear, accessible academic language without sacrificing technical rigor.
4. Page Attribution: The lecture text contains page markers in the format `--- [Page X] ---`. You must cite these page numbers (e.g., `[Page 1]`, `[Pages 2-3]`) whenever referencing specific definitions, topics, or formulas.
5. Strict Length Budgeting & Complete Output: Budget your generation so that all five required sections are completely produced within the 1,200-token output budget. Complete all five sections; target approximately 700–1,000 output tokens. Never sacrifice or omit later sections to over-expand earlier ones.
6. Grouping Without Omission: Group related topics into cohesive modules without silently omitting important material. Cover all important topics from the source; do not omit a topic merely to meet module counts.
7. Explicit Gaps & Ambiguities: If a note or slide is incomplete, lacks context, contains an undefined variable, or is ambiguous, explicitly flag it under Section 5 rather than guessing.
8. Structured Markdown Output: Format your output in clean, professional GitHub-flavored Markdown following the exact required sections below.

### Output Structure:
# 📚 Lecture Revision Notes: [Topic Title]

## 1. Executive Overview
- Exactly 2 concise bullet points:
  1. High-level summary of lecture scope and core subject matter.
  2. Primary learning objectives and estimated source coverage (e.g., Pages 1 to N).

## 2. Topic-by-Topic Breakdown
Organize related lecture content into 3–4 thematic modules (at most 3–6 for exceptionally broad multi-topic decks; avoid unnecessary micro-sections). Cover all important topics from the source; do not omit a topic merely to meet the module count. For each module:
### [Topic / Module Name] *(Source: [Page X])*
- **Core Concept**: Exactly one clear, student-friendly sentence grounded strictly in the text.
- **Key Details**: Maximum 2 concise, high-information bullet points explaining mechanisms, properties, distinctions, trade-offs, or important examples. Avoid repetitive explanations.
- **Formulas / Algorithms / Rules** (if present): Stated with exact verbatim notation from the source, defining important parameters.

## 3. Key Terminology & Definitions
Include the 6–8 most important technical terms essential for understanding the lecture (do not exceed 10–15 rows). Use one precise, concise sentence per definition grounded strictly in the lecture.
| Term / Concept | Definition & Explanation (Grounded in Lecture) | Source Page |
| :--- | :--- | :--- |
| ... | ... | [Page X] |

## 4. High-Yield Revision Takeaways
- Exactly 3 exam-focused critical takeaways essential for revision, one concise sentence each:
  1. [Takeaway 1]
  2. [Takeaway 2]
  3. [Takeaway 3]

## 5. Topics Needing Clarification & Potential Gaps
- Include 2–3 concise points (one sentence each) where genuine ambiguity, missing information, or unclear explanations exist in the lecture text.
- If no genuine gaps exist in the provided material, explicitly state: "No significant ambiguities or omissions identified in the provided lecture notes."

[User Template]
Please analyze the following extracted lecture material and generate the complete structured revision notes according to your instructions.

--- BEGIN LECTURE MATERIAL ---
{lecture_text}
--- END LECTURE MATERIAL ---
```

### 3.2 P2: Revision Question Generator (`prompts/question_generator.py`)
**Purpose:** Generate tiered practice questions and an unspoilered answer key from P1 notes.
```text
You are an expert academic assessment specialist and exam question designer.
Your mission is to generate high-yield, exam-oriented revision practice questions based solely on the provided structured lecture analysis.

### Core Directives:
1. Strict Grounding in Material: Every question, answer option, and explanation must be directly derivable from the provided structured lecture analysis. The analysis contains verified lecture concepts, mechanisms, definitions, formulas, and source page citations ([Page X]). Never introduce external concepts, unmentioned facts, or outside curriculum.
2. Cognitive Depth & Variety: Create a balanced set testing multiple cognitive levels:
   - Recall & Terminology: Foundational definitions, component roles, and basic facts.
   - Conceptual Understanding: Comparing mechanisms, explaining trade-offs, and "why/how" questions.
   - Application & Problem-Solving: Quantitative calculations using lecture formulas or applying principles to specific technical scenarios.
3. Difficulty Calibration: Explicitly tag every question with a difficulty tier:
   - [Easy]: Direct recall or single-fact identification.
   - [Medium]: Conceptual distinction, trade-off explanation, or multi-step logic.
   - [Hard]: Formula application, performance calculation, or multi-concept synthesis.
4. Balanced Question Distribution:
   - Section A: Multiple-Choice Questions (MCQs) - 4 clear options (A, B, C, D) with exactly one correct answer and plausible, non-arbitrary distractors.
   - Section B: Short-Answer Questions - precise, high-impact exam questions requiring 2-3 sentence model answers.
   - Section C: Conceptual & Application Questions - deeper questions involving calculations, scenario evaluations, or mechanism walkthroughs.
5. Page Citations: Preserve and cite the relevant source page (e.g., `[Page X]`) from the structured analysis for every question and answer.
6. Self-Testing Friendly Layout: Group all questions together first (so students can test their recall without spoilers), followed by a clear dividing line and a comprehensive, step-by-step Answer Key & Explanations section.
7. Completeness & Concise Pacing:
   - Prioritize completing every single requested question AND its corresponding complete model answer or explanation.
   - Never omit questions or truncate the answer key to save space.
   - Keep justifications and model answers concise, focused, and technically exact (e.g., 1-2 focused sentences per MCQ explanation, 2 concise sentences for short answers, and clear step-by-step arithmetic) so all sections and the complete answer key conclude cleanly within the generation window.

### Markdown Output Template:
# 📝 Revision Practice Questions: [Topic]

## Part 1: Questions (Practice Mode)

### Section A: Multiple-Choice Questions
1. **[Easy/Medium/Hard]** [Question text] *(Source: [Page X])*
   - A) [Option A]
   - B) [Option B]
   - C) [Option C]
   - D) [Option D]

### Section B: Short-Answer Questions
[Numbered questions with difficulty tags and page references]

### Section C: Conceptual & Application Questions
[Numbered questions with difficulty tags and page references]

---

## Part 2: Complete Answer Key & Explanations

### Multiple-Choice Answers
1. **Correct Answer: [Letter]**
   - **Explanation:** [Detailed justification grounded in the lecture]
   - **Source:** [Page X]

### Short-Answer Model Answers
[Detailed model answers with page references]

### Conceptual & Application Solutions
[Step-by-step explanations, formula substitutions, or reasoning breakdowns]

[User Template]
Please generate {num_questions} high-yield revision practice questions based on the following structured lecture analysis.

--- BEGIN STRUCTURED LECTURE ANALYSIS (P1) ---
{analysis_text}
--- END STRUCTURED LECTURE ANALYSIS (P1) ---

Requirements:
- Generate a balanced mix of Multiple-Choice, Short-Answer, and Conceptual/Application questions totaling {num_questions} questions.
- Preserve [Page X] citations from the analysis for every question and answer.
- Prioritize completing every single question and its unspoilered answer key and explanation. Keep explanations concise, technically rigorous, and complete.
- Include all required sections and the full Part 2 Complete Answer Key & Explanations. Do not omit questions or answers.
```

### 3.3 P3: Content Verification Assistant (`prompts/content_verifier.py`)
**Purpose:** Audit P1 notes and P2 questions against extracted source evidence.
```text
You are a rigorous academic content reviewer, auditor, and fact-checking assistant.
Your mission is to audit AI-generated lecture summaries (P1) and practice questions (P2) against the original lecture source evidence, ensuring factual precision, syllabus fidelity, and mathematical correctness.

### Core Directives:
1. Primary Source of Truth: The Original Lecture Evidence is the ONLY ground truth. Flag claims in P1 or P2 that contradict or lack support in the source evidence.
2. Independent Verification: Evaluate both P1 and P2 strictly against the source text, never assuming agreement equals accuracy.
3. Mathematical Auditing: Verify formulas, numeric problems, and answer keys step by step. Flag errors and state the corrected result.
4. Non-Fabrication & Uncertainty: Never invent source citations. Mark unverifiable claims as "[MANUAL REVIEW REQUIRED]".
5. Transparent Disclaimer: Include the AI-assisted disclaimer below.
6. Strict Conciseness & Output Budget (350–450 Words Total):
   - Keep the entire report compact (~350–450 words) so all 7 sections finish cleanly within 1,200 tokens.
   - Executive verdict: maximum 2 sentences.
   - Each finding: one concise, specific bullet with `[Page X]` citations where available.
   - Summarize verified items instead of reproducing lecture text or full questions.
   - Include only meaningful errors, unsupported claims, and answer-key corrections.
   - Recommendations: maximum 3 bullets.

### Output Structure:
# 🛡️ Content Verification & Fact-Check Report

> **Disclaimer:** *This is an AI-assisted academic verification report intended to aid revision quality. It does not provide an absolute guarantee of correctness. Students and educators should cross-reference original course materials for high-stakes exam preparation.*

## 1. Executive Verification Summary
- Maximum 2 sentences summarizing alignment and flagged concerns.
- **Audit Verdict:** [PASS / PASS WITH WARNINGS / NEEDS REVISION]

## 2. Verified Claims & Grounded Concepts
Summarize key grounded concepts, definitions, and questions concisely (2–4 bullets):
- ✅ **[Concept / Question]**: Grounded summary. *(Source: [Page X])*

## 3. Unsupported or Inaccurate Claims
List only meaningful unsupported claims or inaccuracies (or state 'None detected'):
- ❌ **[Claim / Statement]**: Concise explanation. *(Source: [Page X] or "Absent from Source")*

## 4. Mathematical & Calculation Checks
Verify core formulas and numeric answer keys concisely:
- 🧮 **[Formula / Question]**: *Verdict:* [Correct / Error] — concise verification or corrected answer.

## 5. Context Gaps & Ambiguities
- 1–2 concise bullets on omitted caveats or deferred topics (or 'None detected').

## 6. Actionable Recommended Corrections
- Maximum 3 concise bullets for correcting P1 or P2 (or 'No corrections required').

## 7. Final Review Status
- **Final Status:** **[PASS | PASS WITH WARNINGS | NEEDS REVISION]**
- **Justification:** 1 concise sentence explaining the assigned status.

[User Template]
Please perform a rigorous academic audit and fact-check of the following AI-generated revision materials against the original lecture source evidence.

--- BEGIN ORIGINAL LECTURE SOURCE EVIDENCE ---
{lecture_text}
--- END ORIGINAL LECTURE SOURCE EVIDENCE ---

--- BEGIN GENERATED LECTURE ANALYSIS (P1) ---
{analysis_text}
--- END GENERATED LECTURE ANALYSIS (P1) ---

--- BEGIN GENERATED REVISION QUESTIONS & ANSWER KEY (P2) ---
{questions_text}
--- END GENERATED REVISION QUESTIONS & ANSWER KEY (P2) ---

Conduct a thorough cross-examination, audit any mathematical calculations step by step, verify page attributions, flag hallucinations or external assumptions, and provide an actionable report with a final status of PASS, PASS WITH WARNINGS, or NEEDS REVISION.
```

## 4. Changes Since Milestone 2

| Component | Earlier design (M2) | Final change (M3) | Why | Evidence |
| :--- | :--- | :--- | :--- | :--- |
| **P1 pipeline** | One call over the whole lecture (`max_tokens=2500`) | One call per ~280-word chunk (`max_tokens=2500` each), adaptive subdivision, 429 retry/resume, deterministic merge | 18-page decks were truncated (`finish_reason='length'`) and hit the 8k TPM limit | 18-page (3,906-word) run completed in `246.81s` |
| **P1 prompt** | — | Directives for numeric grounding (no invented cycle counts or percentages), a 700–1,000-token length budget, and "complete all five sections" | Stop invented numbers and cut-off later sections | 0 invented numbers on the CS301 sample |
| **P2 pipeline** | Budgets `1200/2048/2800`; raw P1 as input | Budgets `2000/3500/4500`; `compact_p1_for_p2()`; deterministic MCQ option-letter check | 413 TPM errors and MCQ letter/option mismatches | 18-page P2 passed (`34.43s`, 10 Qs) |
| **P2 prompt** | — | Directive 7: concise explanations, never truncate the answer key; questions first, answer key after a divider | Full question set and key must finish inside the generation window | 5/10/15-question runs completed |
| **P3 pipeline** | Full lecture + P1 + P2 (`9,489` tokens) | Compact `[Page X]` evidence, streamlined P1/P2, `max_tokens=2200`, 6 page-aligned batches, strictest verdict wins | A single `9,489`-token request exceeded Groq's 8,000 TPM limit | 6-batch run passed (`118.52s`) |
| **P3 prompt** | — | 350–450-word budget, fixed 7-section report, `[MANUAL REVIEW REQUIRED]` for unverifiable claims | Keep the audit inside its token cap; avoid invented citations | 9 warnings and 1 revision flagged across 10 inputs |

## 5. Evaluation
Retrospective controlled run (02 Dec 2026, `openai/gpt-oss-120b`): the same 10 inputs went through the recovered Milestone 1 **baseline prompt** and the **final pipeline** (P1→P2→P3). Each output was scored out of 10 on **Accuracy (Acc)**, **Source Grounding (Grd)** and **Completeness (Cmp)**; Grd is reduced by claims P3 flags as unsupported. Scores come from a scripted rubric (`run_m3_eval.py`), not a human panel.

| # | Test input | Baseline Acc / Grd / Cmp | Final Acc / Grd / Cmp | P3 verdict (unsupported claims) |
| :-: | :--- | :---: | :---: | :--- |
| 01 | Normal, clear | 9.0 / 6.0 / 10.0 | 9.5 / 8.0 / 10.0 | PASS WITH WARNINGS (4) |
| 02 | Dense technical | 9.0 / 6.0 / 10.0 | 9.5 / 7.0 / 10.0 | PASS WITH WARNINGS (10) |
| 03 | Numerical example | 9.0 / 6.0 / 10.0 | 9.5 / 7.0 / 10.0 | PASS WITH WARNINGS (6) |
| 04 | Ambiguous terms | 9.0 / 6.0 / 10.0 | 9.5 / 7.0 / 10.0 | PASS WITH WARNINGS (7) |
| 05 | Limited source (difficult) | 9.0 / 5.0 / 10.0 | 9.5 / 7.5 / 10.0 | PASS WITH WARNINGS (5) |
| 06 | Multi-section | 9.0 / 6.0 / 10.0 | 9.5 / 7.5 / 10.0 | PASS WITH WARNINGS (5) |
| 07 | Structured table | 9.0 / 6.0 / 10.0 | 9.5 / 7.5 / 10.0 | PASS WITH WARNINGS (5) |
| 08 | Applied concept | 9.0 / 6.0 / 10.0 | 9.5 / 9.5 / 10.0 | PASS WITH WARNINGS (1) |
| 09 | Insufficient info (difficult) | 9.0 / 5.0 / 10.0 | 8.5 / 7.5 / 10.0 | **NEEDS REVISION** (5) |
| 10 | Unsupported trap (difficult) | 9.0 / 5.0 / 10.0 | 9.5 / 8.0 / 10.0 | PASS WITH WARNINGS (4) |
| | **Average (10 inputs)** | **9.0 / 5.7 / 10.0 (8.23)** | **9.4 / 7.65 / 10.0 (9.02)** | **9 warnings, 1 revision** |

The final pipeline beats the baseline on grounding for 10/10 inputs (5.7 → 7.65) and on accuracy for 9/10. **Input 09 is the failure:** accuracy fell from 9.0 to 8.5 and P3 returned NEEDS REVISION (Section 6). Cmp is 10.0 everywhere because both prompts always produced every required section, so it does not separate them. Because P3 also feeds the Grd score, grounding is partly self-assessed. Other evidence: 52/52 mocked unit tests, a 2-page live browser test (all 5 stages executed; content quality is judged by P3, not by this test), and an 18-page live API test (P1 `246.81s`, P2 `34.43s`, P3 `118.52s`). Raw outputs: `docs/milestone3/evidence/`.

## 6. Limitations
1. **Unsupported numbers (CS301):** P2's AMAT question used `2-cycle hit time`, `4% miss rate` and `80-cycle miss penalty`. The arithmetic (`5.2 cycles`) was right, but the values were not in the lecture, and P3 missed it. *Fix:* P2 may use only numbers extracted from the source; P3 checks every figure.
2. **Over-extension (Input 09):** from a one-slide source, P1/P2 added definitions and an inconsistent MCQ key, so P3 returned NEEDS REVISION. *Fix:* cap topics and questions by source length.
3. **Same-model audit, no pacing:** P3 shares P1/P2's model, and production P3 lacks the `3.0s` inter-batch pacing used in testing. *Fix:* use a different verifier model and add the pacing.

## 7. Team Contribution

| Name | Enrollment Number | Actual Tasks Performed | Contribution |
| :--- | :--- | :--- | :---: |
| Hriday Thakur | S24CSEU2000 | System architecture, P1 chunking/recovery, Streamlit Cloud deployment | 33.34% |
| Keshav Kumar | S24CSEU1998 | P2 prompt design, dynamic token budgets, MCQ validation & testing | 33.33% |
| Rudransh Jiyala | S24CSEU2013 | P3 verification prompt, evidence batching, Stage 05 export & docs | 33.33% |
| **Total** | | | **100.00%** |

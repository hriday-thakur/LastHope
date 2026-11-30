# LastHope — AI Lecture-to-Revision Assistant
## Final Project Report — SCSE4041 (Prompt Engineering)

---

## 1. Cover Page & Project Metadata

| Field | Details |
| :--- | :--- |
| **Project Title** | LastHope — AI Lecture-to-Revision Assistant |
| **Course Code & Title** | SCSE4041 — Prompt Engineering |
| **Team Name** | Temperature 0 |
| **Team ID** | PE-B65-36 |
| **Batch / Section / Group** | Batch 80 / Section 40 / Group 20 |
| **Faculty Guide / Mentor** | Dr. Sonal Kukreja |
| **Institution** | School of Computer Science Engineering & Technology, Bennett University |
| **Team Leader** | Hriday Thakur (Enrollment ID: `S24CSEU2000`) |
| **Team Members** | Hriday Thakur (`S24CSEU2000`), Keshav Kumar (`S24CSEU1998`), Rudransh Jiyala (`S24CSEU2013`) |
| **GitHub Repository** | [https://github.com/hriday-thakur/LastHope](https://github.com/hriday-thakur/LastHope) |
| **Deployed Prototype** | [https://lasthope.streamlit.app](https://lasthope.streamlit.app) |
| **Submission Date** | 30 November 2026 |

---

## 2. Abstract and Problem Statement

### 2.1 Abstract
**LastHope** is an AI-powered academic revision pipeline built with Python, Streamlit, PyMuPDF, and the Groq Cloud inference API (`openai/gpt-oss-120b`). It transforms raw lecture slides (PDF) and plain-text handouts (TXT) into structured, page-attributed revision notes (P1), tiered practice questions with unspoilered answer keys (P2), an independent fact-checking and arithmetic audit report (P3), and a downloadable study pack in Markdown and plain-text formats (Stage 05). To operate reliably within Groq's strict 8,000 Tokens-Per-Minute (TPM) free-tier limit, LastHope implements page-based chunking for long lectures, dynamic output-token budgeting, compact evidence extraction, and strict truncation guards.

### 2.2 Problem Statement
Academic lecture slides are designed for live classroom delivery rather than independent exam preparation. When students paste raw slides into general-purpose LLMs, four recurring failure modes occur:
1. **Curriculum Extrapolation & Hallucination:** Unconstrained models introduce external textbook topics not taught in the lecture.
2. **Arithmetic & Formula Errors:** Models frequently miscalculate multi-step numeric problems or alter formula notation.
3. **Answer-Key Contradictions:** Generated MCQs often state one option letter in the key while arguing for another in the explanation.
4. **Token-Limit Truncation & 413 Errors:** Sending entire multi-page lectures alongside generated outputs exceeds API TPM limits (8,000 TPM) or truncates mid-response (`finish_reason='length'`).

### 2.3 Objectives
- Enforce strict source-text grounding with `[Page X]` citations across all generated notes and questions.
- Separate note synthesis (P1), question generation (P2), and independent auditing (P3) into a deterministic three-prompt pipeline.
- Prevent silent acceptance of truncated or incomplete LLM outputs.
- Provide a clean, exportable Study Pack (`.md` and `.txt`) containing all verified revision materials.

---

## 3. Proposed Solution and System Architecture

LastHope orchestrates a five-stage sequential pipeline with strict prerequisite gating:

1. **Stage 01 — Document Intake & Parsing (`utils/document_parser.py`):** Extracts text page-by-page from PDF (via PyMuPDF) or TXT files, inserting `--- [Page X] ---` delimiters and rejecting scanned/image-only or empty files.
2. **Stage 02 — Lecture Content Analysis / P1 (`prompts/lecture_analyzer.py`):** Generates five-section structured revision notes. Lectures $\le 800$ words run in a single pass; longer lectures are split along page boundaries into ~600-word chunks, analyzed sequentially, and merged deterministically.
3. **Stage 03 — Practice Question Generation / P2 (`prompts/question_generator.py`):** Consumes P1 notes (avoiding raw lecture duplication) to generate 5, 10, or 15 tiered questions (MCQ, Short-Answer, Applied/Calculation) with a separated Part 2 Answer Key.
4. **Stage 04 — Content Verification Audit / P3 (`prompts/content_verifier.py`):** Cross-examines P1 and P2 against compact source evidence extracted via `[Page X]` citations, splitting oversized payloads into page-aligned batches if needed.
5. **Stage 05 — Study Pack Export (`utils/export_helper.py` & `app.py`):** Compiles Part I (P1), Part II (P2), and Part III (P3) into sanitized `.md` and `.txt` downloads.

### 3.1 System Architecture & Data Flow Diagram

```text
+-------------------------------------------------------------------------+
|                     STAGE 01: DOCUMENT INTAKE                           |
|  PDF / TXT Upload --> utils/document_parser.py (PyMuPDF / UTF-8)        |
|  Output: ParsedDocument (extracted_text with --- [Page X] --- markers)  |
+------------------------------------+------------------------------------+
                                     |
                                     v
+-------------------------------------------------------------------------+
|                     STAGE 02: P1 LECTURE ANALYZER                       |
|  <= 800 words: Single-Pass  |  > 800 words: Page Chunking (~600w) + Merge   |
|  Groq API (openai/gpt-oss-120b, temp=0.2, max_tokens=8000)              |
|  Gate: OutputTruncatedError blocks Stage 03                             |
+------------------------------------+------------------------------------+
                                     |
                                     v
+-------------------------------------------------------------------------+
|                     STAGE 03: P2 QUESTION GENERATOR                     |
|  Input: P1 Analysis (no raw lecture duplication)                        |
|  Dynamic Budget: 5 Qs -> 2000 | 10 Qs -> 3500 | 15 Qs -> 4500 tokens    |
|  Gate: Validates Part 1 + Part 2 Answer Key                             |
+------------------------------------+------------------------------------+
                                     |
                                     v
+-------------------------------------------------------------------------+
|                     STAGE 04: P3 CONTENT VERIFIER                       |
|  Input: Compact [Page X] Evidence + Streamlined P1 + P2                 |
|  Safe Limit: <= 6500 est. tokens (or sequential page-aligned batches)     |
|  Output: 7-Section Audit Report (max_tokens=2200)                       |
+------------------------------------+------------------------------------+
                                     |
                                     v
+-------------------------------------------------------------------------+
|                     STAGE 05: STUDY PACK DISPATCH                       |
|  utils/export_helper.py: build_study_pack() + sanitize_filename()       |
|  Exports: Complete Study Pack (.md / .txt) + Individual Sections (.md)  |
+-------------------------------------------------------------------------+
```

---

## 4. Implementation

### 4.1 Technology Stack
- **Language:** Python 3.13
- **Web Framework:** Streamlit (with custom Swiss Brutalist "Red Pen" CSS theme in `ui/theme.py` and `ui/components.py`)
- **LLM Inference:** Groq Cloud REST API (`openai/gpt-oss-120b`) via `utils/groq_client.py`
- **Document Parsing:** PyMuPDF (`fitz`) for PDFs; multi-encoding (`utf-8`, `latin-1`, `cp1252`) for `.txt` files
- **Configuration:** `python-dotenv` for local `.env` loading and Streamlit Secrets for cloud deployment

### 4.2 Module-by-Module Implementation
- **`utils/groq_client.py`:** Centralizes Groq API calls, timeout handling, HTTP 413/429 rate-limit detection (`RateLimitExceededError`), and `finish_reason == "length"` detection (`OutputTruncatedError` carrying `partial_content`).
- **`utils/document_parser.py`:** Extracts text per page, normalizes whitespace, and raises `EmptyDocumentError` for 0-byte or image-only scanned PDFs.
- **`prompts/lecture_analyzer.py` (P1):** Implements `chunk_lecture_by_pages()` and `merge_p1_chunk_outputs()` to handle multi-page decks without hitting token limits, deduplicating terminology table rows by term name.
- **`prompts/question_generator.py` (P2):** Implements `calculate_p2_max_tokens()` (5$ightarrow$2000, 10$ightarrow$3500, 15$ightarrow$4500) and `IncompleteQuestionSetError` to ensure both questions and the Part 2 Answer Key are present.
- **`prompts/content_verifier.py` (P3):** Implements `extract_evidence_payload()`, `streamline_p1_analysis_for_audit()`, `streamline_p2_questions_for_audit()`, `split_p3_evidence_batches()`, and `merge_p3_batch_outputs()`.
- **`utils/export_helper.py` (Stage 05):** Implements `sanitize_filename()` (cross-platform safe filenames, max 50 chars) and `build_study_pack()` (compiles P1, P2, and P3 into `.md` and `.txt` downloads).

---

## 5. Final Prompt Sheets (Verbatim from Repository)

### 5.1 Prompt 1 (P1): Lecture Content Analyzer
- **File:** `prompts/lecture_analyzer.py`
- **Model & Parameters:** `openai/gpt-oss-120b`, `temperature=0.2`, `max_tokens=8000`, `timeout=90.0` (120.0s in `app.py`)
- **Variables:** `{lecture_text}`

#### P1 System Prompt
```text
You are an expert academic lecture analyst and revision assistant.
Your job is to analyze extracted lecture notes and slide decks to produce structured, accurate, and student-friendly revision notes.

### Core Directives:
1. Strict Factual Grounding: Rely strictly and solely on the provided lecture text. Do not invent facts, introduce unsupported external assumptions, or hallucinate concepts not present in the input. Never invent missing lecture content.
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
```

#### P1 User Prompt Template
```text
Please analyze the following extracted lecture material and generate the complete structured revision notes according to your instructions.

--- BEGIN LECTURE MATERIAL ---
{lecture_text}
--- END LECTURE MATERIAL ---
```

---

### 5.2 Prompt 2 (P2): Revision Question Generator
- **File:** `prompts/question_generator.py`
- **Model & Parameters:** `openai/gpt-oss-120b`, `temperature=0.3`, `max_tokens` = 2000 (5 Qs) / 3500 (10 Qs) / 4500 (15 Qs), `timeout=120.0` (150.0s in `app.py`)
- **Variables:** `{num_questions}`, `{mcq_count}`, `{short_count}`, `{applied_count}`, `{analysis_text}`

#### P2 System Prompt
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
```

#### P2 User Prompt Template
```text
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

---

### 5.3 Prompt 3 (P3): Content Verification Assistant
- **File:** `prompts/content_verifier.py`
- **Model & Parameters:** `openai/gpt-oss-120b`, `temperature=0.1`, `max_tokens=2200`, `timeout=120.0` (150.0s in `app.py`)
- **Variables:** `{lecture_text}` (compact evidence), `{analysis_text}` (streamlined P1), `{questions_text}` (streamlined P2)

#### P3 System Prompt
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
```

#### P3 User Prompt Template
```text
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

---

## 6. Testing and Results

### 6.1 Automated Offline Test Suites (Mocked LLM Responses)
All five offline test suites were executed after the final code changes with **0 live API calls** and **0 syntax errors**:

| Test Suite | File | Scope Covered | Result |
| :--- | :--- | :--- | :--- |
| **Document Parser** | `test_document_parser.py` | Multi-page PDF, UTF-8/Latin-1/CP1252 TXT, scanned/0-byte/corrupt PDF, unsupported `.docx` | **15 / 15 Passed** |
| **P1 Lecture Analyzer** | `test_lecture_analyzer.py` | `max_tokens=8000`, 5-section schema, truncation gating, 18-page (3,888-word) chunking & merge, chunk failure | **11 / 11 Passed** |
| **P2 Question Generator** | `test_question_generator.py` | Non-duplication of raw text, dynamic budgets (2000/3500/4500), truncation & missing answer key detection | **10 / 10 Passed** |
| **P3 Content Verifier** | `test_content_verifier.py` | `max_tokens=2200`, compact evidence extraction, P1/P2 streamlining, 8k TPM budget (~4,044 tokens), batching | **12 / 12 Passed** |
| **End-to-End Workflow** | `test_app_workflow.py` | Full Intake $\rightarrow$ P1 $\rightarrow$ P2 $\rightarrow$ P3 $\rightarrow$ Stage 05 `.md`/`.txt` export & filename sanitization | **5 / 5 Steps Passed** |

### 6.2 Live Application Verification & Screenshots
Genuine browser-verified screenshots captured during Milestone 2 live testing are preserved in `docs/milestone2/screenshots/`:

![LastHope Application Interface — Document Intake & Pipeline](../milestone2/screenshots/demo_verified_browser.png)

![LastHope Brutalist UI — Verified Revision & Audit Workflow](../milestone2/screenshots/brutalist_verified_browser.png)

---

## 7. Prompt Engineering and Iteration

1. **P1 Iteration (Token Budget & Chunking):**
   - *Initial:* Single-pass `max_tokens=2500` truncated on 18-page (~3,918-word) lectures; reducing to `1200` caused Groq 413 errors when combined with full lecture input.
   - *Final:* Implemented `chunk_lecture_by_pages()` (~600 words/chunk) and deterministic `merge_p1_chunk_outputs()`, with `P1_DEFAULT_MAX_TOKENS = 8000` for single-chunk headroom.
2. **P2 Iteration (Eliminating Input Duplication & Scaling Output):**
   - *Initial:* Concatenated full raw lecture + P1 notes with no `max_tokens` (triggering 413 TPM errors at 8,781 tokens).
   - *Final:* Made P1 notes the sole input source and introduced `calculate_p2_max_tokens()` (5$ightarrow$2000, 10$ightarrow$3500, 15$ightarrow$4500).
3. **P3 Iteration (Compact Evidence & Batching):**
   - *Initial:* Sent raw lecture + full P1 + full P2 with default 4,096 output reservation (9,489–10,054 tokens > 8,000 TPM).
   - *Final:* Added `extract_evidence_payload()`, `streamline_p1_analysis_for_audit()`, `streamline_p2_questions_for_audit()`, `P3_DEFAULT_MAX_TOKENS = 2200`, and `split_p3_evidence_batches()` for oversized payloads.

---

## 8. Deployment and Repository

- **GitHub Repository:** [https://github.com/hriday-thakur/LastHope](https://github.com/hriday-thakur/LastHope)
- **Live Deployed App:** [https://lasthope.streamlit.app](https://lasthope.streamlit.app)
- **Running Locally:**
  ```bash
  git clone https://github.com/hriday-thakur/LastHope.git
  cd LastHope
  pip install -r requirements.txt
  cp .env.example .env   # Add your GROQ_API_KEY
  streamlit run app.py
  ```
- **Security:** `.env` and `.streamlit/secrets.toml` are excluded via `.gitignore`; `.env.example` contains placeholders only.

---

## 9. Limitations and Future Scope

- **Groq Free-Tier Rolling 8,000 TPM Window:** Running P1, P2, and P3 back-to-back within seconds on very large documents can still trigger rate-limit pauses.
- **Text-Layer PDFs Only:** Scanned or image-only PDFs are rejected (`EmptyDocumentError`) because OCR is not integrated.
- **Future Scope:** Integrating OCR (e.g., Tesseract) for scanned slides, adding exponential backoff/cooldown timers between stages, and supporting direct PDF export.

---

## 10. Conclusion

LastHope successfully delivers an end-to-end, source-grounded lecture-to-revision workflow. By combining page-based chunking, dynamic token budgeting, compact audit evidence extraction, and strict truncation guards, the system transforms raw lecture materials into verified revision notes, practice assessments, and exportable study packs.

---

## 11. Team Contributions

| Member | Enrollment ID | Role & Contributions | Share |
| :--- | :--- | :--- | :--- |
| **Hriday Thakur** | `S24CSEU2000` | Architecture, P1 prompt, integration and deployment | 33.34% |
| **Keshav Kumar** | `S24CSEU1998` | P2 prompt, question generation and testing | 33.33% |
| **Rudransh Jiyala** | `S24CSEU2013` | P3 prompt, verification, export and documentation | 33.33% |

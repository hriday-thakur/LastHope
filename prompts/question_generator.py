"""
Prompt 2 (P2): Revision Question Generator for LastHope.
Generates balanced, exam-oriented practice questions (MCQ, Short Answer, Conceptual)
with difficulty ratings, page references, and an unspoilered answer key based on
the structured P1 lecture analysis as the primary ground truth.
"""

from typing import Dict, Optional
import re
from utils.groq_client import generate_response, OutputTruncatedError


class MissingAnalysisError(ValueError):
    """Raised when structured lecture analysis (P1) is missing or empty."""
    pass


class IncompleteQuestionSetError(ValueError):
    """Raised when generated questions are incomplete or missing the required answer key."""
    pass


def calculate_p2_max_tokens(num_questions: int) -> int:
    """
    Dynamically scales max_tokens based on requested question volume:
    - 5 questions: 2000 tokens
    - 10 questions: 3500 tokens
    - 15 questions: 4500 tokens
    """
    count = int(num_questions)
    if count <= 5:
        return 2000
    elif count <= 10:
        return 3500
    else:
        return 4500


# -----------------------------------------------------------------------------
# System Prompt: Defines Assessment Persona, Rules, and Output Layout
# -----------------------------------------------------------------------------
P2_SYSTEM_PROMPT = """You are an expert academic assessment specialist and exam question designer.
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
"""

# -----------------------------------------------------------------------------
# User Prompt Template
# -----------------------------------------------------------------------------
P2_USER_PROMPT_TEMPLATE = """Please generate {num_questions} high-yield revision practice questions based on the following structured lecture analysis.

--- BEGIN STRUCTURED LECTURE ANALYSIS (P1) ---
{analysis_text}
--- END STRUCTURED LECTURE ANALYSIS (P1) ---

Requirements:
- Generate a balanced mix of Multiple-Choice, Short-Answer, and Conceptual/Application questions totaling {num_questions} questions.
- Preserve [Page X] citations from the analysis for every question and answer.
- Prioritize completing every single question and its unspoilered answer key and explanation. Keep explanations concise, technically rigorous, and complete.
- Include all required sections and the full Part 2 Complete Answer Key & Explanations. Do not omit questions or answers.
"""


def compact_p1_for_p2(analysis_text: str, max_chars: int = 10000) -> str:
    """
    Compacts oversized P1 analysis (e.g. from 18-page chunked lectures) so P2
    stays within Groq's 8,000 TPM limit while preserving all modules, formulas,
    definitions, and [Page X] citations.
    """
    text = analysis_text.strip()
    if len(text) <= max_chars:
        return text

    lines = [l for l in text.replace("\r\n", "\n").split("\n") if not l.strip().startswith("---")]
    compact = re.sub(r"\n{3,}", "\n\n", "\n".join(lines)).strip()
    if len(compact) <= max_chars:
        return compact

    out_lines = []
    for line in compact.split("\n"):
        s = line.strip()
        if ":---" in s or (s.startswith("|") and re.match(r"^\|\s*(Term|Concept)\b", s, re.IGNORECASE)):
            continue
        if s.startswith("|"):
            cells = [c.strip() for c in s.split("|")[1:-1]]
            if len(cells) >= 3:
                out_lines.append(f"- **{cells[0]}** ({cells[2]}): {cells[1]}")
            elif len(cells) == 2:
                out_lines.append(f"- **{cells[0]}**: {cells[1]}")
            continue
        out_lines.append(line)

    compact = "\n".join(out_lines).strip()
    if len(compact) <= max_chars:
        return compact

    return compact[:max_chars].rsplit("\n", 1)[0].strip()


def format_p2_user_prompt(
    lecture_text: Optional[str] = None,
    analysis_text: Optional[str] = None,
    num_questions: int = 10,
) -> str:
    """
    Formats the P2 user prompt using structured lecture analysis (P1) as the primary ground truth.
    Accepts lecture_text for backward-compatible call signatures, but does not inject raw
    lecture text into the prompt when analysis_text is provided to prevent token duplication.
    """
    target_analysis = analysis_text
    if target_analysis is None and lecture_text is not None:
        target_analysis = lecture_text

    if not target_analysis or not str(target_analysis).strip():
        raise MissingAnalysisError(
            "Structured lecture analysis (P1) is missing or empty. "
            "Questions cannot be generated without verified lecture analysis."
        )

    safe_count = max(1, min(int(num_questions), 30))
    compact_analysis = compact_p1_for_p2(str(target_analysis).strip())

    return P2_USER_PROMPT_TEMPLATE.format(
        analysis_text=compact_analysis,
        num_questions=safe_count,
    )


def generate_questions(
    lecture_text: Optional[str] = None,
    analysis_text: Optional[str] = None,
    num_questions: int = 10,
    model: Optional[str] = None,
    temperature: float = 0.3,
    timeout: float = 120.0,
    max_tokens: Optional[int] = None,
) -> str:
    """
    Executes Prompt 2 (P2): Generates revision questions across difficulty tiers
    and cognitive levels with answers and explanations based on P1 structured analysis.

    Args:
        lecture_text: Optional/legacy lecture text preserved for backward-compatible call signatures.
        analysis_text: The structured notes generated by Prompt 1 (primary ground truth).
        num_questions: Total number of practice questions desired (default 10).
        model: Optional model override.
        temperature: Temperature setting (default 0.3 for balanced creativity & precision).
        timeout: Request timeout in seconds.
        max_tokens: Maximum tokens in response completion (defaults dynamically: 5->1200, 10->2048, 15->2800).

    Returns:
        Structured Markdown text containing practice questions and answer key.
    """
    target_analysis = analysis_text
    if target_analysis is None and lecture_text is not None and not analysis_text:
        target_analysis = lecture_text

    if not target_analysis or not str(target_analysis).strip():
        raise MissingAnalysisError(
            "Structured lecture analysis (P1) is missing or empty. "
            "Questions cannot be generated without verified lecture analysis."
        )

    # Determine dynamic token budget if not explicitly overridden
    effective_max_tokens = (
        max_tokens if (max_tokens is not None and max_tokens > 0)
        else calculate_p2_max_tokens(num_questions)
    )

    user_prompt = format_p2_user_prompt(
        lecture_text=lecture_text,
        analysis_text=target_analysis,
        num_questions=num_questions,
    )

    response = generate_response(
        system_prompt=P2_SYSTEM_PROMPT,
        user_prompt=user_prompt,
        model=model,
        temperature=temperature,
        max_tokens=effective_max_tokens,
        timeout=timeout,
    )

    # Validate that the answer key was not omitted or cut off
    if "## Part 2" not in response and "Answer Key" not in response:
        raise IncompleteQuestionSetError(
            "Generated output is missing the required Complete Answer Key & Explanations (Part 2). "
            "The generation was incomplete. Please try generating with a smaller question volume."
        )

    return validate_and_fix_mcq_answer_keys(response)


def validate_and_fix_mcq_answer_keys(response: str) -> str:
    """
    Deterministically validates MCQ option letters in Part 2 against Part 1 options.
    If an answer key declares option letter X, but the explanation text uniquely
    matches a different Part 1 option value Y (and not X's value), corrects the
    declared option letter to Y.
    """
    if "## Part 2" not in response:
        return response

    part1, part2 = response.split("## Part 2", 1)

    # Parse Part 1 MCQ options by question number
    mcq_options: Dict[str, Dict[str, str]] = {}
    q_blocks = re.split(r"(?m)^(?:\s*\d+\.|\s*#{3,4}\s*Question\s+\d+)\s*", part1)
    q_nums = re.findall(r"(?m)^(?:\s*(\d+)\.|\s*#{3,4}\s*Question\s+(\d+))\s*", part1)
    for idx, (n1, n2) in enumerate(q_nums):
        q_num = n1 or n2
        block = q_blocks[idx + 1] if idx + 1 < len(q_blocks) else ""
        opts: Dict[str, str] = {}
        for opt_m in re.finditer(r"(?m)^\s*[-\*]?\s*([A-D])\)\s*(.+)$", block):
            opts[opt_m.group(1).upper()] = opt_m.group(2).strip()
        if opts:
            mcq_options[q_num] = opts

    if not mcq_options:
        return response

    # Check and fix Part 2 answer blocks
    def fix_answer_block(match: re.Match) -> str:
        header = match.group(1)
        q_num = match.group(2)
        body = match.group(3)
        if q_num not in mcq_options:
            return match.group(0)

        opts = mcq_options[q_num]
        ans_m = re.search(r"(\*\*Correct Answer:\s*)([A-D])(\b|\*\*)", body, re.IGNORECASE)
        if not ans_m:
            return match.group(0)

        declared = ans_m.group(2).upper()
        if declared not in opts:
            return match.group(0)

        body_lower = body.lower()
        declared_val = opts[declared].lower()
        if declared_val in body_lower:
            return match.group(0)

        # Find if exactly one other option's exact value appears in the explanation
        matching_letters = [
            letter for letter, val in opts.items()
            if letter != declared and val and val.lower() in body_lower
        ]
        if len(matching_letters) == 1:
            correct_letter = matching_letters[0]
            fixed_body = (
                body[:ans_m.start(2)]
                + correct_letter
                + body[ans_m.end(2):]
            )
            return header + fixed_body
        return match.group(0)

    fixed_part2 = re.sub(
        r"(?ms)(^(?:\s*(\d+)\.\s*\*\*Correct Answer:|\s*#{3,4}\s*Question\s+(\d+)\b))(.*?)(?=^(?:\s*\d+\.\s*\*\*Correct Answer:|\s*#{3,4}\s*Question\s+\d+\b)|\Z)",
        lambda m: fix_answer_block_wrapper(m, mcq_options),
        part2,
    )
    return part1 + "## Part 2" + fixed_part2


def fix_answer_block_wrapper(match: re.Match, mcq_options: Dict[str, Dict[str, str]]) -> str:
    header = match.group(1)
    q_num = match.group(2) or match.group(3)
    body = match.group(4)
    if not q_num or q_num not in mcq_options:
        return match.group(0)

    opts = mcq_options[q_num]
    full_block = header + body
    ans_m = re.search(r"(\*\*Correct Answer:\s*)([A-D])(\b|\*\*)", full_block, re.IGNORECASE)
    if not ans_m:
        return match.group(0)

    declared = ans_m.group(2).upper()
    if declared not in opts:
        return match.group(0)

    body_lower = full_block.lower()
    if opts[declared].lower() in body_lower:
        return match.group(0)

    matching_letters = [
        letter for letter, val in opts.items()
        if letter != declared and val and val.lower() in body_lower
    ]
    if len(matching_letters) == 1:
        correct_letter = matching_letters[0]
        return full_block[:ans_m.start(2)] + correct_letter + full_block[ans_m.end(2):]
    return match.group(0)

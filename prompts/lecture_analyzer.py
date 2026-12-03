"""
Prompt 1 (P1): Lecture Content Analyzer for LastHope.
Analyzes extracted lecture notes/slides (PDF or TXT) and produces structured,
page-attributed revision notes while strictly minimizing hallucinations.
"""

from typing import Callable, List, Optional
import random
import re
import time
from utils.groq_client import generate_response, OutputTruncatedError, RateLimitExceededError

# -----------------------------------------------------------------------------
# System Prompt: Defines Persona, Rules, Grounding, and Output Format
# -----------------------------------------------------------------------------
P1_DEFAULT_MAX_TOKENS = 2500
P1_CHUNK_TARGET_WORDS = 280
P1_SINGLE_PASS_MAX_WORDS = 800
P1_INTER_CHUNK_DELAY_SECONDS = 2.0
P1_MAX_RATE_LIMIT_RETRIES = 3
P1_RETRY_BASE_DELAY_SECONDS = 15.0
P1_RETRY_MAX_DELAY_SECONDS = 60.0
P1_MAX_SUBDIVISION_DEPTH = 2

P1_SYSTEM_PROMPT = """You are an expert academic lecture analyst and revision assistant.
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
"""

# -----------------------------------------------------------------------------
# User Prompt Template
# -----------------------------------------------------------------------------
P1_USER_PROMPT_TEMPLATE = """Please analyze the following extracted lecture material and generate the complete structured revision notes according to your instructions.

--- BEGIN LECTURE MATERIAL ---
{lecture_text}
--- END LECTURE MATERIAL ---
"""


def format_p1_user_prompt(lecture_text: str) -> str:
    """Formats the user prompt with the provided lecture text."""
    if not lecture_text or not lecture_text.strip():
        raise ValueError("Lecture text cannot be empty.")
    return P1_USER_PROMPT_TEMPLATE.format(lecture_text=lecture_text.strip())


def chunk_lecture_by_pages(
    lecture_text: str,
    target_words: int = P1_CHUNK_TARGET_WORDS,
) -> List[str]:
    """
    Splits a long lecture into manageable chunks (~500-700 words) while
    preserving page boundaries (`--- [Page X] ---`) wherever possible.
    If a single page exceeds `target_words`, it is split by paragraphs while
    retaining its page header.
    """
    if not lecture_text or not lecture_text.strip():
        return []

    text = lecture_text.replace("\r\n", "\n").strip()
    page_splits = list(re.finditer(r"---\s*\[Page\s*(\d+)\]\s*---", text, re.IGNORECASE))

    if not page_splits:
        # Unpaged fallback: group paragraphs up to target_words
        paragraphs = [p.strip() for p in re.split(r"\n{2,}", text) if p.strip()]
        chunks: List[str] = []
        current: List[str] = []
        current_words = 0
        for para in paragraphs:
            w = len(para.split())
            if current and current_words + w > target_words:
                chunks.append("\n\n".join(current))
                current = [para]
                current_words = w
            else:
                current.append(para)
                current_words += w
        if current:
            chunks.append("\n\n".join(current))
        return chunks

    # Build list of (page_header, page_body)
    pages: List[str] = []
    for i, match in enumerate(page_splits):
        p_num = match.group(1)
        start_idx = match.end()
        end_idx = page_splits[i + 1].start() if (i + 1 < len(page_splits)) else len(text)
        body = text[start_idx:end_idx].strip()
        header = f"--- [Page {p_num}] ---"
        page_block = f"{header}\n{body}" if body else header

        # If a single page is oversized, split it by paragraphs keeping the header
        if len(page_block.split()) > target_words and body:
            paras = [p.strip() for p in re.split(r"\n{2,}", body) if p.strip()]
            sub_cur: List[str] = []
            sub_words = 0
            for para in paras:
                pw = len(para.split())
                if sub_cur and sub_words + pw > target_words:
                    pages.append(f"{header}\n" + "\n\n".join(sub_cur))
                    sub_cur = [para]
                    sub_words = pw
                else:
                    sub_cur.append(para)
                    sub_words += pw
            if sub_cur:
                pages.append(f"{header}\n" + "\n\n".join(sub_cur))
        else:
            pages.append(page_block)

    # Group pages into chunks around target_words
    chunks = []
    cur_pages: List[str] = []
    cur_words = 0
    for page_block in pages:
        pw = len(page_block.split())
        if cur_pages and cur_words + pw > target_words:
            chunks.append("\n\n".join(cur_pages))
            cur_pages = [page_block]
            cur_words = pw
        else:
            cur_pages.append(page_block)
            cur_words += pw
    if cur_pages:
        chunks.append("\n\n".join(cur_pages))

    return chunks


def merge_p1_chunk_outputs(chunk_outputs: List[str]) -> str:
    """
    Combines sequential P1 chunk outputs into a single unified five-section
    revision-note document, preserving formulas, definitions, examples, and
    [Page X] references while deduplicating repeated concepts and terms.
    """
    if not chunk_outputs:
        raise ValueError("Cannot merge empty chunk outputs.")
    if len(chunk_outputs) == 1:
        return chunk_outputs[0].strip()

    title_line = "# 📚 Lecture Revision Notes"
    sec1_bullets: List[str] = []
    sec2_blocks: List[str] = []
    sec3_rows: List[str] = []
    seen_terms: set = set()
    sec4_bullets: List[str] = []
    sec5_bullets: List[str] = []

    seen_s1: set = set()
    seen_s4: set = set()
    seen_s5: set = set()

    for out in chunk_outputs:
        text = out.replace("\r\n", "\n").strip()
        # Extract first title if present
        title_match = re.search(r"^#\s+.*$", text, re.MULTILINE)
        if title_match and title_line == "# 📚 Lecture Revision Notes":
            title_line = title_match.group(0).strip()

        # Split into sections 1..5
        sec_splits = list(re.finditer(r"^##\s+(\d+)\.\s+.*$", text, re.MULTILINE))
        sections = {}
        for idx, m in enumerate(sec_splits):
            sec_num = m.group(1)
            start = m.end()
            end = sec_splits[idx + 1].start() if idx + 1 < len(sec_splits) else len(text)
            sections[sec_num] = text[start:end].strip()

        if "1" in sections:
            for line in sections["1"].split("\n"):
                s = line.strip()
                if s and s.lower() not in seen_s1:
                    seen_s1.add(s.lower())
                    sec1_bullets.append(line)

        if "2" in sections and sections["2"]:
            sec2_blocks.append(sections["2"])

        if "3" in sections:
            for line in sections["3"].split("\n"):
                s = line.strip()
                if not s or s.startswith("---") or ":---" in s:
                    continue
                if re.match(r"^\|\s*(Term|Concept)\b", s, re.IGNORECASE):
                    continue
                if s.startswith("|"):
                    cells = [c.strip() for c in s.split("|")[1:-1]]
                    if cells:
                        term_key = re.sub(r"[*`]", "", cells[0]).strip().lower()
                        if term_key and term_key not in seen_terms:
                            seen_terms.add(term_key)
                            sec3_rows.append(s)

        if "4" in sections:
            for line in sections["4"].split("\n"):
                s = line.strip()
                if s and s.lower() not in seen_s4:
                    seen_s4.add(s.lower())
                    sec4_bullets.append(line)

        if "5" in sections:
            for line in sections["5"].split("\n"):
                s = line.strip()
                if s and s.lower() not in seen_s5:
                    seen_s5.add(s.lower())
                    sec5_bullets.append(line)

    parts = [title_line, ""]
    parts.append("## 1. Executive Overview")
    parts.append("\n".join(sec1_bullets) if sec1_bullets else "- Comprehensive revision notes synthesized across all lecture pages.")
    parts.append("")
    parts.append("## 2. Topic-by-Topic Breakdown")
    parts.append("\n\n".join(sec2_blocks) if sec2_blocks else "- No topic modules extracted.")
    parts.append("")
    parts.append("## 3. Key Terminology & Definitions")
    parts.append("| Term / Concept | Definition & Explanation (Grounded in Lecture) | Source Page |")
    parts.append("| :--- | :--- | :--- |")
    if sec3_rows:
        parts.extend(sec3_rows)
    parts.append("")
    parts.append("## 4. High-Yield Revision Takeaways")
    parts.append("\n".join(sec4_bullets) if sec4_bullets else "- Review all formulas and core concepts above.")
    parts.append("")
    parts.append("## 5. Topics Needing Clarification & Potential Gaps")
    if len(sec5_bullets) > 1:
        filtered_s5 = [b for b in sec5_bullets if "no genuine gaps" not in b.lower()]
        parts.append("\n".join(filtered_s5) if filtered_s5 else "\n".join(sec5_bullets))
    else:
        parts.append("\n".join(sec5_bullets) if sec5_bullets else "- No genuine gaps or ambiguities identified in the source text.")

    result = "\n".join(parts).strip()
    # Normalize non-bracketed 'Source: Page X' into 'Source: [Page X]' without inventing pages
    result = re.sub(r"(Source:\s*)Page\s+(\d+)", r"\1[Page \2]", result, flags=re.IGNORECASE)
    return result


def _parse_retry_after_seconds(error_message: str) -> Optional[float]:
    """Extracts a suggested retry delay (in seconds) from Groq rate-limit messages if present."""
    if not error_message:
        return None
    m = re.search(r"try again in\s+(\d+(?:\.\d+)?)\s*s", error_message, re.IGNORECASE)
    if m:
        return float(m.group(1))
    m2 = re.search(r"retry[-_ ]after[:\s]+(\d+(?:\.\d+)?)", error_message, re.IGNORECASE)
    if m2:
        return float(m2.group(1))
    return None


def _split_chunk_in_half(chunk_text: str) -> List[str]:
    """
    Splits a truncated chunk into two smaller subchunks while preserving
    `--- [Page X] ---` page markers on both halves.
    """
    text = chunk_text.strip()
    page_splits = list(re.finditer(r"---\s*\[Page\s*(\d+)\]\s*---", text, re.IGNORECASE))

    if len(page_splits) >= 2:
        mid = len(page_splits) // 2
        split_idx = page_splits[mid].start()
        first = text[:split_idx].strip()
        second = text[split_idx:].strip()
        if first and second:
            return [first, second]

    # Single page or unpaged: preserve page header on both halves
    header = ""
    body = text
    if page_splits:
        header = page_splits[0].group(0).strip()
        body = text[page_splits[0].end():].strip()

    words = body.split()
    if len(words) < 4:
        return [text]

    mid_w = len(words) // 2
    first_body = " ".join(words[:mid_w]).strip()
    second_body = " ".join(words[mid_w:]).strip()
    if header:
        return [f"{header}\n{first_body}", f"{header}\n{second_body}"]
    return [first_body, second_body]


def _sleep_with_progress(
    wait_seconds: float,
    completed: int,
    total: int,
    reason: str,
    progress_callback: Optional[Callable[[int, int, str], None]] = None,
) -> None:
    """Sleeps in bounded intervals while emitting periodic progress heartbeats."""
    if wait_seconds <= 0:
        return
    if not progress_callback:
        time.sleep(wait_seconds)
        return
    remaining = wait_seconds
    while remaining > 0:
        progress_callback(completed, total, f"{reason} ({remaining:.0f}s remaining)...")
        step = min(5.0, remaining)
        time.sleep(step)
        remaining -= step


def _analyze_chunk_with_recovery(
    chunk_text: str,
    model: Optional[str],
    temperature: float,
    max_tokens: int,
    timeout: float,
    depth: int = 0,
    chunk_idx: int = 1,
    total_chunks: int = 1,
    progress_callback: Optional[Callable[[int, int, str], None]] = None,
) -> List[str]:
    """
    Analyzes a single chunk with:
    1. Rate-limit retry (bounded exponential backoff + Retry-After hint + periodic heartbeat).
    2. Adaptive subdivision on OutputTruncatedError up to P1_MAX_SUBDIVISION_DEPTH.
    """
    user_prompt = format_p1_user_prompt(chunk_text)
    completed_base = max(0, chunk_idx - 1)
    for attempt in range(P1_MAX_RATE_LIMIT_RETRIES + 1):
        try:
            if progress_callback:
                label = f"Analyzing chunk {chunk_idx}/{total_chunks}" + (f" (depth {depth})" if depth > 0 else "")
                progress_callback(completed_base, total_chunks, f"{label}...")
            res = generate_response(
                system_prompt=P1_SYSTEM_PROMPT,
                user_prompt=user_prompt,
                model=model,
                temperature=temperature,
                max_tokens=max_tokens,
                timeout=timeout,
            )
            return [res]
        except RateLimitExceededError as e:
            if attempt >= P1_MAX_RATE_LIMIT_RETRIES:
                raise
            hint = getattr(e, "retry_after", None)
            if hint is None:
                hint = _parse_retry_after_seconds(str(e))
            backoff = min(P1_RETRY_BASE_DELAY_SECONDS * (2 ** attempt), P1_RETRY_MAX_DELAY_SECONDS)
            jitter = random.uniform(0.5, 2.5)
            wait_seconds = min(
                (max(hint + 0.5, backoff) if hint is not None else backoff) + jitter,
                P1_RETRY_MAX_DELAY_SECONDS,
            )
            _sleep_with_progress(
                wait_seconds,
                completed_base,
                total_chunks,
                f"Rate limit on chunk {chunk_idx}/{total_chunks}; retrying",
                progress_callback,
            )
        except OutputTruncatedError:
            if depth >= P1_MAX_SUBDIVISION_DEPTH:
                raise
            subchunks = _split_chunk_in_half(chunk_text)
            if len(subchunks) < 2:
                raise
            if progress_callback:
                progress_callback(
                    completed_base,
                    total_chunks,
                    f"Chunk {chunk_idx}/{total_chunks} truncated; subdividing into 2 subchunks...",
                )
            results: List[str] = []
            for sub_idx, sub in enumerate(subchunks):
                if sub_idx > 0 and P1_INTER_CHUNK_DELAY_SECONDS > 0:
                    time.sleep(P1_INTER_CHUNK_DELAY_SECONDS)
                results.extend(
                    _analyze_chunk_with_recovery(
                        chunk_text=sub,
                        model=model,
                        temperature=temperature,
                        max_tokens=max_tokens,
                        timeout=timeout,
                        depth=depth + 1,
                        chunk_idx=chunk_idx,
                        total_chunks=total_chunks,
                        progress_callback=progress_callback,
                    )
                )
            return results

    raise RateLimitExceededError("Rate limit retries exhausted.")


def analyze_lecture(
    lecture_text: str,
    model: Optional[str] = None,
    temperature: float = 0.2,
    max_tokens: int = P1_DEFAULT_MAX_TOKENS,
    timeout: float = 90.0,
    progress_callback: Optional[Callable[[int, int, str], None]] = None,
) -> str:
    """
    Executes Prompt 1 (P1): Ingests extracted lecture text, applies P1 directives,
    and returns structured Markdown revision notes via the Groq API.

    For short lectures (<= 800 words), runs a single-pass analysis.
    For longer lectures (> 800 words), splits by page boundaries into ~600-word
    chunks, analyzes each sequentially, and merges them into the unified
    five-section structure.

    Args:
        lecture_text: The cleaned, page-annotated lecture text.
        model: Optional model override (defaults to GROQ_MODEL in .env).
        temperature: Low temperature for grounded, factual output (default 0.2).
        max_tokens: Output token budget per request (default 1200).
        timeout: Request timeout in seconds.

    Returns:
        Structured Markdown text containing the full revision notes.
    """
    if not lecture_text or not lecture_text.strip():
        raise ValueError("Lecture text cannot be empty.")

    word_count = len(lecture_text.split())
    if word_count <= P1_SINGLE_PASS_MAX_WORDS:
        if progress_callback:
            progress_callback(0, 1, "Analyzing lecture (single pass)...")
        user_prompt = format_p1_user_prompt(lecture_text)
        res = generate_response(
            system_prompt=P1_SYSTEM_PROMPT,
            user_prompt=user_prompt,
            model=model,
            temperature=temperature,
            max_tokens=max_tokens,
            timeout=timeout,
        )
        if progress_callback:
            progress_callback(1, 1, "Analysis complete.")
        return res

    chunks = chunk_lecture_by_pages(lecture_text, target_words=P1_CHUNK_TARGET_WORDS)
    total_chunks = len(chunks)
    chunk_outputs: List[str] = []
    for idx, chunk in enumerate(chunks):
        if idx > 0 and P1_INTER_CHUNK_DELAY_SECONDS > 0:
            time.sleep(P1_INTER_CHUNK_DELAY_SECONDS)

        chunk_outputs.extend(
            _analyze_chunk_with_recovery(
                chunk_text=chunk,
                model=model,
                temperature=temperature,
                max_tokens=max_tokens,
                timeout=timeout,
                depth=0,
                chunk_idx=idx + 1,
                total_chunks=total_chunks,
                progress_callback=progress_callback,
            )
        )
        if progress_callback:
            progress_callback(idx + 1, total_chunks, f"Completed chunk {idx + 1}/{total_chunks}.")

    if progress_callback:
        progress_callback(total_chunks, total_chunks, "Merging chunk outputs...")
    return merge_p1_chunk_outputs(chunk_outputs)

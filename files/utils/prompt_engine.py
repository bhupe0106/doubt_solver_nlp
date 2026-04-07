"""
prompt_engine.py
────────────────
Builds optimised prompt strings and performs lightweight NLP intent
detection so the LLM receives the most targeted instruction possible.

Intent detection uses keyword scoring rather than a heavy NLP library,
keeping the app fast and dependency-light.
"""

import re
from collections import defaultdict

# ── Intent keyword vocabulary ─────────────────────────────────────────────────
_INTENT_KEYWORDS: dict[str, list[str]] = {
    "problem_solving": [
        "solve", "calculate", "compute", "find", "evaluate", "simplify",
        "differentiate", "integrate", "prove", "derive", "how many",
        "what is the value", "=", "+", "-", "*", "/", "^", "equation",
        "inequality", "expression", "formula", "algorithm", "code",
        "program", "debug", "implement", "write a function",
    ],
    "concept_explanation": [
        "explain", "how does", "why does", "what happens", "describe",
        "illustrate", "demonstrate", "show", "mechanism", "process",
        "work", "function", "difference between", "compare", "contrast",
        "relationship", "effect", "cause",
    ],
    "definition": [
        "what is", "what are", "define", "definition", "meaning of",
        "term", "concept", "what do you mean", "full form", "abbreviation",
        "stands for", "refers to",
    ],
}

# ── Difficulty system prompt fragments ───────────────────────────────────────
_DIFFICULTY_MAP: dict[str, str] = {
    "Basic": (
        "Use very simple language suitable for beginners. "
        "Avoid jargon; when technical terms are needed, define them immediately. "
        "Keep sentences short and use plenty of analogies."
    ),
    "Intermediate": (
        "Assume the student has foundational knowledge of the subject. "
        "Balance clarity with appropriate technical depth."
    ),
    "Advanced": (
        "Provide a thorough, rigorous explanation suitable for an advanced learner. "
        "Include mathematical notation, formal definitions, or code where relevant. "
        "You may skip basic definitions and focus on deeper insight."
    ),
}


def detect_intent(question: str) -> str:
    """
    Score the question against each intent bucket and return the winner.

    Returns one of: 'problem_solving' | 'concept_explanation' | 'definition'
    """
    q_lower = question.lower()
    scores: dict[str, int] = defaultdict(int)

    for intent, keywords in _INTENT_KEYWORDS.items():
        for kw in keywords:
            if kw in q_lower:
                scores[intent] += 1

    if not any(scores.values()):
        # Default: if the sentence is a question starting with "what", lean definition
        if q_lower.startswith(("what is", "what are", "define")):
            return "definition"
        return "concept_explanation"

    return max(scores, key=lambda k: scores[k])


def _clean_input(text: str) -> str:
    """Basic NLP preprocessing: strip, collapse whitespace, remove control chars."""
    text = text.strip()
    text = re.sub(r"[\r\n\t]+", " ", text)
    text = re.sub(r" {2,}", " ", text)
    return text


def build_prompt(
    question: str,
    subject: str,
    difficulty: str,
    intent: str,
    include_example: bool = True,
    include_formula: bool = True,
    word_limit: int = 350,
) -> str:
    """
    Construct a structured prompt tailored to the question context.

    Parameters
    ----------
    question        : str   – Raw student question
    subject         : str   – e.g. "📐 Mathematics"
    difficulty      : str   – "Basic" | "Intermediate" | "Advanced"
    intent          : str   – Output of detect_intent()
    include_example : bool  – Whether to ask for a worked example
    include_formula : bool  – Whether to include formulas / code snippets
    word_limit      : int   – Approximate maximum response length in words

    Returns
    -------
    str – Complete prompt ready to send to the LLM
    """
    clean_q = _clean_input(question)
    subject_clean = subject.split(" ", 1)[-1]  # Strip emoji prefix
    difficulty_instruction = _DIFFICULTY_MAP.get(difficulty, _DIFFICULTY_MAP["Intermediate"])

    # Build intent-specific instruction block
    intent_block = _build_intent_block(intent, include_example, include_formula)

    prompt = f"""You are an expert tutor specialising in {subject_clean}.

DIFFICULTY LEVEL: {difficulty}
{difficulty_instruction}

STUDENT QUESTION:
{clean_q}

RESPONSE INSTRUCTIONS:
{intent_block}

FORMATTING RULES:
- Use **bold** for key terms and important values
- Use numbered lists (1. 2. 3.) for sequential steps
- Use bullet points (•) for non-sequential items
- Use inline code backticks for any code or formulas: `example`
- Keep each step concise — one idea per step
- Aim for approximately {word_limit} words total (be thorough but not verbose)
- End with a one-sentence encouraging note for the student

Now provide your answer:"""

    return prompt


# ─── Private helpers ──────────────────────────────────────────────────────────

def _build_intent_block(intent: str, include_example: bool, include_formula: bool) -> str:
    """Return the intent-specific instruction section of the prompt."""

    example_line = (
        "\n4. **Worked Example** — Show a concrete example with full working."
        if include_example else ""
    )
    formula_line = (
        "\n   (Include relevant formulas, equations, or code snippets using backticks.)"
        if include_formula else ""
    )

    if intent == "problem_solving":
        return f"""Structure your response as follows:
1. **Problem Restatement** — Briefly restate what needs to be solved.
2. **Key Concepts / Formulas** — List the relevant theory or formulas needed.{formula_line}
3. **Step-by-Step Solution** — Solve the problem one step at a time, showing all working.{example_line}
5. **Final Answer** — State the answer clearly, boxed or highlighted."""

    if intent == "definition":
        return f"""Structure your response as follows:
1. **Definition** — Give a clear, precise definition in 1-2 sentences.
2. **Simple Explanation** — Explain it in plain language as if to a friend.
3. **Key Characteristics** — List the most important properties or features.{example_line}{formula_line}"""

    # concept_explanation (default)
    return f"""Structure your response as follows:
1. **Direct Answer** — Answer the question in 1-2 sentences.
2. **Detailed Explanation** — Explain the concept thoroughly.{formula_line}
3. **Step-by-Step Breakdown** — Walk through the concept step by step.{example_line}
4. **Real-World Application** — Briefly mention where this concept is used in practice."""

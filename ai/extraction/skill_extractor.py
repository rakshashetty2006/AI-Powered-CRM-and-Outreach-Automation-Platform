
"""
AI-24: Tech Stack & Role Skill Tag Extractor.

Extracts normalized technical skills from job descriptions.
"""

import re
from typing import List, Optional, Protocol


CONFIDENCE_THRESHOLD = 0.6


# Canonical skill names and their possible variations.
SKILL_KEYWORDS = {
    # Programming languages
    "Python": ["python", "python3"],
    "Java": ["java"],
    "JavaScript": ["javascript"],
    "TypeScript": ["typescript"],
    "C": [],
    "C++": ["c++"],
    "C#": ["c#"],

    # Frameworks
    "React": ["react", "react.js", "reactjs"],
    "Angular": ["angular"],
    "Vue.js": ["vue", "vue.js"],
    "Django": ["django"],
    "FastAPI": ["fastapi"],
    "Flask": ["flask"],
    "Spring Boot": ["spring boot"],
    "Node.js": ["node.js", "nodejs"],
    "Express.js": ["express.js"],

    # Frontend
    "HTML": ["html", "html5"],
    "CSS": ["css", "css3"],
    "Bootstrap": ["bootstrap"],
    "Tailwind CSS": ["tailwind", "tailwind css"],

    # Databases
    "PostgreSQL": ["postgresql", "postgres"],
    "MySQL": ["mysql"],
    "MongoDB": ["mongodb"],
    "SQLite": ["sqlite"],
    "Redis": ["redis"],

    # AI / ML
    "Machine Learning": ["machine learning"],
    "Deep Learning": ["deep learning"],
    "TensorFlow": ["tensorflow"],
    "PyTorch": ["pytorch"],
    "Scikit-learn": ["scikit-learn", "sklearn"],
    "Pandas": ["pandas"],
    "NumPy": ["numpy"],
    "Natural Language Processing": [
        "natural language processing",
        "nlp",
    ],

    # APIs and tools
    "REST API": [
        "rest api",
        "rest apis",
        "restful api",
        "restful apis",
    ],
    "GraphQL": ["graphql"],
    "Git": ["git"],
    "GitHub": ["github"],
    "Docker": ["docker"],
    "Kubernetes": ["kubernetes"],
    "AWS": ["aws", "amazon web services"],
    "Azure": ["azure"],
}


class LLMClient(Protocol):
    """Expected interface for the Gemini client."""

    def generate(self, prompt: str, *args, **kwargs):
        ...


def _contains_keyword(text: str, keyword: str) -> bool:
    """Match a keyword without matching it inside another word."""

    pattern = (
        r"(?<![a-zA-Z0-9])"
        + re.escape(keyword)
        + r"(?![a-zA-Z0-9+#])"
    )

    return re.search(pattern, text, re.IGNORECASE) is not None


def extract_skills_from_rules(text: str) -> List[str]:
    """Extract known skills using deterministic keyword matching."""

    if not isinstance(text, str) or not text.strip():
        return []

    found_skills = []

    for skill, keywords in SKILL_KEYWORDS.items():
        for keyword in keywords:
            if _contains_keyword(text, keyword):
                found_skills.append(skill)
                break

    # Detect C only when programming-language context is clear.
    if (
        re.search(
            r"\bC\s*(?:,|/)\s*(?:C\+\+|C#)",
            text,
            re.IGNORECASE,
        )
        or re.search(
            r"\bC\s+(?:programming|language|developer)\b",
            text,
            re.IGNORECASE,
        )
    ):
        if "C" not in found_skills:
            found_skills.insert(0, "C")

    return found_skills


def _get_rule_confidence(text: str, skills: List[str]) -> float:
    """
    Calculate coverage of known skills mentioned in the text.

    This measures known-skill detection coverage, not completeness
    across unknown technologies.
    """

    if not isinstance(text, str) or not text.strip():
        return 1.0

    mentioned_skills = set()

    for skill in SKILL_KEYWORDS:
        if _is_skill_mentioned(skill, text):
            mentioned_skills.add(skill)

    if not mentioned_skills:
        return 1.0

    detected_skills = set(skills)
    correctly_detected = mentioned_skills.intersection(detected_skills)

    return len(correctly_detected) / len(mentioned_skills)


_AI_PROMPT = """
You are a technical skill extraction assistant.

Extract technical skills from the job description.

Return ONLY valid JSON in this format:
{{
    "skills": ["Python", "Django", "React"]
}}

Rules:
1. Return only skills explicitly mentioned in the job description.
2. Use canonical names for skills in the provided list.
3. For other explicitly mentioned technical skills,
   return their standard technology names.
4. Do not return duplicate skills.
5. Do not invent skills.
6. Ignore non-technical skills.

Allowed skills:
{allowed_skills}

Job description:
{text}
"""


def _is_skill_mentioned(skill: str, text: str) -> bool:
    """
    Check whether an AI-generated skill is explicitly mentioned.
    Handle C separately because it is also a common English letter.
    """

    if not isinstance(skill, str) or not isinstance(text, str):
        return False

    skill = skill.strip()

    if not skill:
        return False

    # C requires clear programming-language context.
    if skill.lower() == "c":
        return bool(
            re.search(
                r"\bC\s*(?:,|/)\s*(?:C\+\+|C#)",
                text,
                re.IGNORECASE,
            )
            or re.search(
                r"\bC\s+(?:programming|language|developer)\b",
                text,
                re.IGNORECASE,
            )
        )

    candidates = [skill]

    for canonical, aliases in SKILL_KEYWORDS.items():
        all_names = [canonical] + aliases

        if skill.lower() in [name.lower() for name in all_names]:
            candidates = aliases or [canonical]
            break

    return any(
        _contains_keyword(text, candidate)
        for candidate in candidates
    )


def _parse_with_ai(
    text: str,
    client: LLMClient,
) -> Optional[List[str]]:
    """Extract and normalize skills using the AI client."""

    try:
        prompt = _AI_PROMPT.format(
            allowed_skills=", ".join(SKILL_KEYWORDS.keys()),
            text=text,
        )

        data, _usage = client.generate(prompt)

        if not isinstance(data, dict):
            return None

        skills = data.get("skills")

        if not isinstance(skills, list):
            return None

        normalized = []
        seen = set()

        for skill in skills:
            if not isinstance(skill, str):
                continue

            skill = skill.strip()

            if not skill:
                continue

            # Reject skills not grounded in the job description.
            if not _is_skill_mentioned(skill, text):
                continue

            canonical = None

            for name, keywords in SKILL_KEYWORDS.items():
                all_names = [name] + keywords

                if skill.lower() in [
                    keyword.lower() for keyword in all_names
                ]:
                    canonical = name
                    break

            final_skill = canonical or skill

            if final_skill.lower() not in seen:
                normalized.append(final_skill)
                seen.add(final_skill.lower())

        return normalized

    except Exception:
        return None


def extract_skills(
    text: str,
    use_ai: bool = False,
    client: Optional[LLMClient] = None,
    threshold: float = CONFIDENCE_THRESHOLD,
) -> List[str]:
    """
    Extract technical skills using rules and optional AI fallback.

    AI can discover explicitly mentioned technologies outside the
    known-skill dictionary.
    """

    # Step 1: Extract known skills using rules.
    rules = extract_skills_from_rules(text)

    # Step 2: Calculate how completely rules detected known skills.
    confidence = _get_rule_confidence(text, rules)

    # Step 3: Return rules when AI is disabled or unavailable.
    if not use_ai or client is None:
        return rules

    # Step 4: Run AI to discover explicitly mentioned skills.
    ai_skills = _parse_with_ai(text, client)

    if ai_skills is None:
        return rules

    # Step 5: When confidence is high, use AI only for unknown skills.
    if confidence >= threshold:
        known_skills = {
            skill.lower() for skill in SKILL_KEYWORDS
        }

        ai_skills = [
            skill
            for skill in ai_skills
            if skill.lower() not in known_skills
        ]

    # Step 6: Combine results without duplicates.
    return list(dict.fromkeys(rules + ai_skills))

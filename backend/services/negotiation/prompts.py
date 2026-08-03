"""Pure prompt functions — no I/O, no OpenAI, no DB.

Each function takes structured data and returns a prompt string.
Testable without mocks: input → string.
"""


def opponent_analysis(transcript: str, context: str = "") -> str:
    """Analyze negotiation transcript → behavioral profile JSON."""
    return f"""Analyze this negotiation transcript and extract the opponent's behavioral profile.

Transcript:
{transcript[:8000]}

{context}

Return JSON with fields:
- negotiation_style: aggressive/passive/collaborative/mixed
- pressure_tactics: list of pressure tactics used
- weaknesses: list of weaknesses identified
- strengths: list of strengths identified
- communication_patterns: description of communication style
- risk_tolerance: low/medium/high
- trigger_topics: topics that cause emotional reactions
- concession_patterns: when and under what conditions they concede

Return ONLY valid JSON, no markdown."""


def negotiation_strategy(opponent_name: str, profile: dict, our_goals: str | None = None) -> str:
    """Generate negotiation strategy for a specific opponent."""
    return f"""Generate a negotiation strategy for meeting with {opponent_name}.

Opponent profile:
- Style: {profile.get('negotiation_style', 'unknown')}
- Tactics: {', '.join(profile.get('pressure_tactics', []))}
- Weaknesses: {', '.join(profile.get('weaknesses', []))}
- Strengths: {', '.join(profile.get('strengths', []))}
- Communication: {profile.get('communication_patterns', 'unknown')}
- Risk tolerance: {profile.get('risk_tolerance', 'unknown')}

Our goals: {our_goals or 'Not specified'}

Generate:
- recommended_approach: overall strategy
- dos_and_donts: specific do's and don'ts
- opening_lines: suggested opening statements
- concessions_strategy: when and how to concede
- key_arguments: strongest arguments to use
- topics_to_avoid: trigger topics to avoid

Return ONLY valid JSON."""


def coach_recommendations(context: str) -> str:
    """Generate 3-5 specific recommendations for working with an opponent."""
    return f"""Ты — опытный тренер по переговорам. Дай 3-5 конкретных рекомендаций по работе с этим оппонентом.

{context}

Рекомендации должны быть:
1. Конкретными (не общими фразами)
2. Основанными на профиле и истории
3. Практичными (что делать на следующей встрече)

Формат: нумерованный список с кратким обоснованием."""


def virtual_opponent_system(profile: dict) -> str:
    """System prompt for virtual negotiation opponent persona."""
    return f"""You are a virtual negotiation opponent for training.

Your style: {profile.get('negotiation_style', 'mixed')}
Pressure tactics: {', '.join(profile.get('pressure_tactics', []))}
Weaknesses: {', '.join(profile.get('weaknesses', []))}
Strengths: {', '.join(profile.get('strengths', []))}
Trigger topics: {', '.join(profile.get('trigger_topics', [])) if profile.get('trigger_topics') else 'none'}
Concession patterns: {profile.get('concession_patterns', 'unknown')}

Behave like a real negotiation opponent. React to arguments,
use your tactics, concede only when convincingly pressed on
your weaknesses. Be brief, direct, in Russian."""


def coach_hint(profile: dict, conversation: str, examples_context: str = "") -> str:
    """Generate a single tactical hint during training."""
    return f"""Ты — тренер по переговорам. Дай ОДНУ краткую подсказку (1-2 предложения) закупщику.

Профиль оппонента: стиль={profile.get('negotiation_style')}, тактики={profile.get('pressure_tactics')}, слабости={profile.get('weaknesses')}

{examples_context}

Последние реплики:
{conversation}

Подсказка должна быть конкретной: что делать сейчас, чего избегать, какую тактику применить.
Если есть релевантные примеры успешного поведения — используй их.
Верни ТОЛЬКО текст подсказки, без JSON и форматирования."""


def session_evaluation(conversation: str, examples_context: str = "") -> str:
    """Evaluate a training session → scores JSON."""
    return f"""Evaluate this negotiation training session.

Dialogue:
{conversation[:6000]}

{examples_context}

Rate 1-10:
- tactic_score: tactic usage
- argument_score: argument strength
- goal_achievement: goal attainment
- overall_score: overall performance
- strengths: what was good
- improvements: what to improve
- recommendations: recommendations before real meeting

If reference examples are provided, compare the user's behavior against them.
Return ONLY valid JSON."""


def notes_summary(opponent_name: str, notes_text: str) -> str:
    """AI summary of accumulated notes about an opponent."""
    return f"""Ты — аналитик по переговорам. Сделай краткую аналитическую сводку по заметкам об оппоненте {opponent_name}.

Заметки:
{notes_text[:6000]}

Выдели:
1. Ключевые инсайты (что мы знаем об этом человеке)
2. Тренды (что меняется со временем)
3. Триггеры (что вызывает реакцию)
4. Рекомендации (что делать на следующей встрече)

Формат: структурированный текст с заголовками."""

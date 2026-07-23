"""Negotiation strategy generation based on opponent profile."""
import openai
import os
import json


def generate_strategy(profile: dict, opponent_name: str, our_goals: str = None) -> dict:
    """Generate negotiation strategy for a specific opponent."""
    client = openai.OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

    prompt = f"""Generate a negotiation strategy for meeting with {opponent_name}.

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

    response = client.chat.completions.create(
        model="gpt-4o",
        messages=[{"role": "user", "content": prompt}],
        response_format={"type": "json_object"},
    )

    return json.loads(response.choices[0].message.content)

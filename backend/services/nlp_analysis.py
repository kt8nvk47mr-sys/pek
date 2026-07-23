"""NLP analysis of negotiation transcripts for opponent profiling."""
import openai
import os
import json


def analyze_transcript(transcript_text: str) -> dict:
    """Analyze transcript and extract opponent behavioral profile."""
    client = openai.OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
    
    prompt = f"""Analyze this negotiation transcript and extract the opponent's behavioral profile.

Transcript:
{transcript_text[:8000]}

Return JSON with fields:
- negotiation_style: aggressive/passive/collaborative/mixed
- pressure_tactics: list of pressure tactics used (ultimatum, authority_reference, good_cop_bad_cop, scarcity)
- weaknesses: list of weaknesses identified
- strengths: list of strengths identified
- communication_patterns: description of communication style
- risk_tolerance: low/medium/high
- trigger_topics: topics that cause emotional reactions
- concession_patterns: when and under what conditions they concede

Return ONLY valid JSON, no markdown."""
    
    response = client.chat.completions.create(
        model="gpt-4o",
        messages=[{"role": "user", "content": prompt}],
        response_format={"type": "json_object"},
    )
    
    return json.loads(response.choices[0].message.content)

"""Virtual opponent for negotiation training."""
import openai
import os
import json

client = openai.OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

def create_system_prompt(profile: dict) -> str:
    """Create system prompt for virtual opponent based on profile."""
    return f"""You are a virtual negotiation opponent for training.

Your style: {profile.get('negotiation_style', 'mixed')}
Pressure tactics: {', '.join(profile.get('pressure_tactics', []))}
Weaknesses: {', '.join(profile.get('weaknesses', []))}
Strengths: {', '.join(profile.get('strengths', []))}
Trigger topics: {', '.join(profile.get('trigger_topics', []))}
Concession patterns: {profile.get('concession_patterns', 'unknown')}

Behave like a real negotiation opponent. React to arguments,
use your tactics, concede only when convincingly pressed on
your weaknesses. Be brief, direct, in Russian."""

def start_session(profile: dict, scenario: str) -> list[dict]:
    """Start a training session."""
    system_prompt = create_system_prompt(profile)
    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": f"Scenario: {scenario}. Let's begin negotiations."},
    ]
    response = client.chat.completions.create(model="gpt-4o", messages=messages)
    assistant_msg = response.choices[0].message.content
    messages.append({"role": "assistant", "content": assistant_msg})
    return messages

def continue_conversation(messages: list[dict], user_message: str) -> str:
    """Continue training conversation."""
    messages.append({"role": "user", "content": user_message})
    response = client.chat.completions.create(model="gpt-4o", messages=messages)
    assistant_msg = response.choices[0].message.content
    messages.append({"role": "assistant", "content": assistant_msg})
    return assistant_msg

def evaluate_session(messages: list[dict]) -> dict:
    """Evaluate training session."""
    conversation = "\n".join([f"{m['role']}: {m['content']}" for m in messages if m['role'] != 'system'])
    prompt = f"""Evaluate this negotiation training session.

Dialogue:
{conversation[:6000]}

Rate 1-10:
- tactic_score: tactic usage
- argument_score: argument strength
- goal_achievement: goal attainment
- overall_score: overall performance
- strengths: what was good
- improvements: what to improve
- recommendations: recommendations before real meeting

Return ONLY valid JSON."""

    response = client.chat.completions.create(
        model="gpt-4o",
        messages=[{"role": "user", "content": prompt}],
        response_format={"type": "json_object"},
    )
    return json.loads(response.choices[0].message.content)

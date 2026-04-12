"""
Baseline inference script for Physics Verifier Environment.
Uses OpenAI-compatible client to run an LLM agent against the environment.

Required env vars:
  API_BASE_URL  - LLM API endpoint
  MODEL_NAME    - Model identifier
  HF_TOKEN      - API key
"""
import os
import sys
import json
import time
import requests

from openai import OpenAI

from dotenv import load_dotenv
load_dotenv()


# TODO USE SOME OTHER MODEL PROVIDER TO USE BETTER MODELS   

API_BASE_URL = os.environ.get("API_BASE_URL", "https://api.openai.com/v1")
MODEL_NAME = os.environ.get("MODEL_NAME", "z-ai/glm-4.7")
HF_TOKEN = os.environ.get("HF_TOKEN")

ENV_URL = os.environ.get("ENV_URL", "http://localhost:8000")

client = OpenAI(base_url=API_BASE_URL, api_key=HF_TOKEN)


# *These are not accurate 
# * The final tasks will involve GRAVITATION . MECHANICS(INCLUDES ROTATIONAL) . MOMENTUM AND COLLISION . KINEMATICS (1D+2D) 



TASKS = [
    # Kinematics 1D
    "kin1d_easy",
    "kin1d_medium",
    "kin1d_hard",
    # Kinematics 2D
    "kin2d_easy",
    "kin2d_medium",
    "kin2d_hard",
    # Momentum & Collisions
    "momentum_easy",
    "momentum_medium",
    "momentum_hard",
    # Rotational + Newtonian
    "rotation_easy",
    "rotation_medium",
    "rotation_hard",
]


# TODO better system prompt rewrite this is shit 

SYSTEM_PROMPT = """You are a physics problem solver. You will receive a physics problem and must solve it step by step.

For each step, respond with EXACTLY one JSON object (no markdown, no extra text):
{
  "step_type": "equation" | "substitution" | "final_answer",
  "variable": "<variable you are solving for>",
  "expression": "<SymPy-parseable expression>",
  "explanation": "<brief explanation>"
}

Step types:
- "equation": State the physics law/formula you'll use. Expression should be symbolic (e.g. "u + a*t").
- "substitution": Plug in numbers. Expression should evaluate numerically (e.g. "0 + 3*8").
- "final_answer": Give the final numeric value (e.g. "24").

Solve for ALL target variables listed. Work through them one at a time: equation → substitution → final_answer for each.

Use standard SymPy notation:
- sin(x), cos(x), sqrt(x), pi
- Rational(1,2) for fractions
- ** for exponents
"""


def call_llm(messages: list) -> str:
    """Call the LLM and return the response text."""
    try:
        response = client.chat.completions.create(
            model=MODEL_NAME,
            messages=messages,
            temperature=0.0,
            max_tokens=500,
        )
        return response.choices[0].message.content.strip()
    except Exception as e:
        return json.dumps({
            "step_type": "final_answer",
            "variable": "error",
            "expression": "0",
            "explanation": f"LLM error: {e}",
        })


def parse_action(response_text: str) -> dict:
    """Parse LLM response into action dict."""
    text = response_text.strip()
    # Strip markdown code fences if present
    if text.startswith("```"):
        lines = text.split("\n")
        lines = [l for l in lines if not l.startswith("```")]
        text = "\n".join(lines).strip()
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        # Try to find JSON in the response
        start = text.find("{")
        end = text.rfind("}") + 1
        if start >= 0 and end > start:
            try:
                return json.loads(text[start:end])
            except json.JSONDecodeError:
                pass
    return {
        "step_type": "final_answer",
        "variable": "parse_error",
        "expression": "0",
        "explanation": "Could not parse LLM response.",
    }


def run_task(task_id: str) -> dict:
    """Run one task and return results."""
    # Reset
    reset_resp = requests.post(
        f"{ENV_URL}/reset",
        json={"task_id": task_id},
    ).json()

    obs = reset_resp["observation"]
    done = reset_resp.get("done", False)
    total_reward = 0.0
    step_count = 0

    # Build initial prompt
    problem_text = (
        f"Problem: {obs['problem_statement']}\n\n"
        f"Known variables: {json.dumps(obs['known_variables'])}\n"
        f"Target variables to solve for: {obs['target_variables']}\n\n"
        f"Solve step by step. Respond with one JSON action per message."
    )

    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": problem_text},
    ]

    print(f"[START] task_id={task_id} problem={obs['problem_statement'][:80]}...")

    while not done and step_count < obs.get("max_steps", 15):
        # Get LLM action
        llm_response = call_llm(messages)
        action = parse_action(llm_response)

        # Step
        step_resp = requests.post(
            f"{ENV_URL}/step",
            json=action,
        ).json()

        obs = step_resp["observation"]
        reward = step_resp.get("reward", 0.0)
        done = step_resp.get("done", False)
        total_reward += reward
        step_count += 1

        print(
            f"[STEP] task_id={task_id} step={step_count} "
            f"step_type={action.get('step_type','')} "
            f"variable={action.get('variable','')} "
            f"reward={reward:.4f} "
            f"cumulative_score={obs.get('score', 0.0):.4f} "
            f"feedback={obs.get('feedback', '')[:60]}"
        )

        # Add to conversation
        messages.append({"role": "assistant", "content": llm_response})
        feedback_msg = (
            f"Feedback: {obs.get('feedback', '')}\n"
            f"Steps: {obs.get('steps_taken', 0)}/{obs.get('max_steps', 15)}\n"
            f"Score so far: {obs.get('score', 0.0):.4f}\n"
        )
        if not done:
            feedback_msg += "Continue solving. Send next step as JSON."
        messages.append({"role": "user", "content": feedback_msg})

    final_score = obs.get("score", 0.0)
    print(
        f"[END] task_id={task_id} "
        f"final_score={final_score:.4f} "
        f"total_steps={step_count} "
        f"total_reward={total_reward:.4f}"
    )

    return {
        "task_id": task_id,
        "score": final_score,
        "steps": step_count,
        "total_reward": total_reward,
    }


def main():
    results = []
    for task_id in TASKS:
        result = run_task(task_id)
        results.append(result)
        time.sleep(1)

    print("\n" + "=" * 60)
    print("SUMMARY")
    print("=" * 60)
    for r in results:
        print(
            f"  {r['task_id']:40s} score={r['score']:.4f} "
            f"steps={r['steps']}"
        )
    avg = sum(r["score"] for r in results) / len(results) if results else 0
    print(f"\n  Average score: {avg:.4f}")


if __name__ == "__main__":
    main()

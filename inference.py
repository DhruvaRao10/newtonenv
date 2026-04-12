"""
Baseline inference script for Physics Verifier Environment.
Optimized to complete all tasks in under 20 minutes.

Optimizations:
  - Tasks run concurrently via ThreadPoolExecutor
  - Per-task wall-clock timeout (default 90s)
  - Step cap per difficulty tier
  - Lean system prompt (fewer tokens per call)
  - max_tokens capped at 300

Required env vars:
  HF_TOKEN    - OpenRouter API key
  MODEL_NAME  - Model to use (default z-ai/glm-4.7)
  ENV_URL     - Physics verifier base URL (default http://localhost:8000)
"""

import os
import json
import time
import requests
import signal
from concurrent.futures import ThreadPoolExecutor, as_completed, TimeoutError as FuturesTimeout

from openai import OpenAI

# ── Config ────────────────────────────────────────────────────────────────────
API_KEY      = os.getenv("HF_TOKEN") or os.getenv("API_KEY")
API_BASE_URL = os.getenv("API_BASE_URL", "https://openrouter.ai/api/v1")
MODEL_NAME   = os.getenv("MODEL_NAME", "z-ai/glm-4.7")
ENV_URL      = os.getenv("ENV_URL", "http://localhost:8000")

# How long (seconds) we allow a single task to run before giving up
TASK_TIMEOUT_SEC = 90

# Step caps by difficulty suffix — keeps easy tasks snappy
STEP_CAP = {
    "easy":   6,
    "medium": 10,
    "hard":   14,
}
DEFAULT_STEP_CAP = 12

# Max parallel workers — 3 avoids hammering the env server
MAX_WORKERS = 3

client = OpenAI(api_key=API_KEY, base_url=API_BASE_URL)

TASKS = [
    "kin_easy",
    "kin_medium",
    "kin_hard",
    "newton_easy",
    "newton_medium",
    "newton_hard",
    "momentum_easy",
    "momentum_medium",
    "momentum_hard",
    "grav_easy",
    "grav_medium",
    "grav_hard",
]

# Lean system prompt 
SYSTEM_PROMPT = """You are a physics solver. Each turn output EXACTLY one JSON object, no markdown:
{"step_type": "equation"|"substitution"|"final_answer", "variable": "<target>", "expression": "<sympy expr>", "explanation": "<brief>"}

Rules:
- equation   → symbolic formula  e.g. "u + a*t"
- substitution → numbers plugged in e.g. "0 + 3*8"
- final_answer → numeric result   e.g. "24"
- Solve equation→substitution→final_answer for EACH target variable in order.
- "variable" must exactly match one of the listed target variables.
- Use SymPy notation: sin, cos, sqrt, pi, ** for powers."""


# ── Helpers ───────────────────────────────────────────────────────────────────

def _difficulty(task_id: str) -> str:
    for d in ("easy", "medium", "hard"):
        if task_id.endswith(d):
            return d
    return "medium"


def call_llm(messages: list) -> str:
    try:
        resp = client.chat.completions.create(
            model=MODEL_NAME,
            messages=messages,
            temperature=0.0,
            max_tokens=300,          # was uncapped before — saves ~30% latency
        )
        return resp.choices[0].message.content.strip()
    except Exception as e:
        return json.dumps({
            "step_type": "final_answer",
            "variable": "error",
            "expression": "0",
            "explanation": str(e),
        })


def parse_action(text: str) -> dict:
    text = text.strip()
    if text.startswith("```"):
        lines = [l for l in text.split("\n") if not l.startswith("```")]
        text = "\n".join(lines).strip()
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        s, e = text.find("{"), text.rfind("}") + 1
        if s >= 0 and e > s:
            try:
                return json.loads(text[s:e])
            except json.JSONDecodeError:
                pass
    return {"step_type": "final_answer", "variable": "parse_error",
            "expression": "0", "explanation": "parse failed"}


# ── Core task runner ──────────────────────────────────────────────────────────

def run_task(task_id: str) -> dict:
    success   = False
    final_score = 0.0
    step_count  = 0
    rewards     = []

    def log_start(env, model):
        print(f"[START] task={task_id} env={env} model={model}", flush=True)

    def log_step(step, action, reward, done, error=None):
        error_val = error if error else "null"
        print(
            f"[STEP] step={step} "
            f"action={json.dumps({k: action.get(k,'') for k in ('step_type','variable','expression')})} "
            f"reward={reward:.2f} done={str(done).lower()} error={error_val}",
            flush=True,
        )

    def log_end(success, steps, score, rewards):
        print(
            f"[END] success={str(success).lower()} steps={steps} "
            f"score={score:.3f} rewards={','.join(f'{r:.2f}' for r in rewards)}",
            flush=True,
        )

    try:
        reset_resp = requests.post(f"{ENV_URL}/reset", json={"task_id": task_id}, timeout=15).json()
        obs  = reset_resp["observation"]
        done = reset_resp.get("done", False)

        log_start(env="physics_verifier", model=MODEL_NAME)

        step_cap = STEP_CAP.get(_difficulty(task_id), DEFAULT_STEP_CAP)
        # Also respect the env's own max_steps, take the smaller of the two
        env_max  = obs.get("max_steps", 15)
        max_steps = min(step_cap, env_max)

        problem_text = (
            f"Problem: {obs['problem_statement']}\n"
            f"Known: {json.dumps(obs['known_variables'])}\n"
            f"Solve for: {obs['target_variables']}\n"
            f"Reply with one JSON action."
        )
        messages = [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user",   "content": problem_text},
        ]

        while not done and step_count < max_steps:
            llm_response = call_llm(messages)
            action = parse_action(llm_response)

            step_resp = requests.post(f"{ENV_URL}/step", json=action, timeout=15).json()
            obs    = step_resp["observation"]
            reward = step_resp.get("reward", 0.0)
            done   = step_resp.get("done", False)

            rewards.append(reward)
            step_count += 1

            log_step(step_count, action, reward, done)

            messages.append({"role": "assistant", "content": llm_response})
            if not done:
                remaining = [v for v in obs.get("target_variables", [])
                             if v not in step_resp.get("info", {}).get("solved_variables", [])]
                feedback = (
                    f"Feedback: {obs.get('feedback', '')}\n"
                    f"Score so far: {obs.get('score', 0.0):.4f}\n"
                    f"Remaining targets: {remaining}\n"
                    f"Respond with one JSON action. 'variable' must be one of: {obs['target_variables']}"
                )
                messages.append({"role": "user", "content": feedback})

        final_score = obs.get("score", 0.0)
        success = final_score > 0.0

    except Exception as e:
        print(f"[DEBUG] Task {task_id} error: {e}", flush=True)

    log_end(success=success, steps=step_count, score=final_score, rewards=rewards)
    return {"task_id": task_id, "score": final_score, "steps": step_count, "rewards": rewards}


# ── Main — concurrent execution ───────────────────────────────────────────────

def main():
    wall_start = time.time()
    results    = []

    print(f"Running {len(TASKS)} tasks | workers={MAX_WORKERS} | task_timeout={TASK_TIMEOUT_SEC}s\n")

    with ThreadPoolExecutor(max_workers=MAX_WORKERS) as pool:
        futures = {pool.submit(run_task, tid): tid for tid in TASKS}

        for future in as_completed(futures, timeout=TASK_TIMEOUT_SEC * len(TASKS)):
            tid = futures[future]
            try:
                result = future.result(timeout=TASK_TIMEOUT_SEC)
                results.append(result)
            except FuturesTimeout:
                print(f"[TIMEOUT] {tid} exceeded {TASK_TIMEOUT_SEC}s — recording score=0", flush=True)
                results.append({"task_id": tid, "score": 0.0, "steps": 0, "rewards": []})
            except Exception as e:
                print(f"[ERROR] {tid}: {e}", flush=True)
                results.append({"task_id": tid, "score": 0.0, "steps": 0, "rewards": []})

    wall_elapsed = time.time() - wall_start

    print("\n" + "=" * 60)
    print("SUMMARY")
    print("=" * 60)
    # Print in original task order
    order = {tid: i for i, tid in enumerate(TASKS)}
    results.sort(key=lambda r: order.get(r["task_id"], 999))
    for r in results:
        print(f"  {r['task_id']:40s} score={r['score']:.4f}  steps={r['steps']}")

    avg = sum(r["score"] for r in results) / len(results) if results else 0
    print(f"\n  Average score : {avg:.4f}")
    print(f"  Wall time     : {wall_elapsed:.1f}s  ({wall_elapsed/60:.1f} min)")


if __name__ == "__main__":
    main()
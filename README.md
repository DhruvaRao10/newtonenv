# Physics Verifier Environment

An OpenEnv-compatible environment that evaluates AI agents on their ability to solve physics problems **step by step**, using **symbolic verification via SymPy** — not just numerical answer checking.

## Motivation

Physics education and tutoring require verifying not just *what* answer a student gives, but *how* they got there. An agent that memorizes `F = ma` but applies `F = mv` and happens to get a numerically close answer on one problem has not learned physics. This environment:

- Presents multi-step physics problems across mechanics sub-domains
- Requires the agent to state the physics law, substitute values, and give the final answer
- Uses SymPy's symbolic simplification to verify that the **equation structure** is correct, not just the number
- Provides partial credit and trajectory-level reward shaping

This fills a real gap: there is no existing OpenEnv environment for **symbolic STEM verification**.

## Action Space

Each action is a JSON object with:

| Field | Type | Description |
|-------|------|-------------|
| `step_type` | `str` | One of `"equation"`, `"substitution"`, `"final_answer"` |
| `variable` | `str` | The variable being solved for (e.g. `"v_f"`, `"T1"`, `"a_sys"`) |
| `expression` | `str` | A SymPy-parseable expression (e.g. `"u + a*t"`, `"0 + 3*8"`, `"24"`) |
| `explanation` | `str` | Optional natural language explanation |

### Step types

- **`equation`**: State the physics law/relation. The expression must be **symbolically equivalent** to an accepted form (checked via `sympy.simplify`). Example: `"u + a*t"` for the first equation of motion.
- **`substitution`**: Plug known values into the equation. The expression must evaluate to the correct numerical value when SymPy substitutes the known quantities.
- **`final_answer`**: The numeric result. Must match the ground truth within tolerance.

## Observation Space

| Field | Type | Description |
|-------|------|-------------|
| `problem_statement` | `str` | Full problem text |
| `task_id` | `str` | Current task identifier |
| `known_variables` | `dict` | Given quantities with units |
| `target_variables` | `list[str]` | Variables the agent must solve |
| `steps_taken` | `int` | Current step count |
| `max_steps` | `int` | Maximum allowed steps |
| `feedback` | `str` | Feedback on the last action |
| `step_rewards` | `list[float]` | Reward for each step taken |
| `done` | `bool` | Whether the episode is over |
| `score` | `float` | Cumulative score in [0, 1] |

## Tasks

### Task 1: 1D Kinematics (Easy)
- **ID**: `kinematics_1d_easy`
- **Problem**: Car accelerating from rest — find final velocity and displacement
- **Targets**: `v_f`, `s`
- **Domain**: Kinematics (1D)
- **Max steps**: 8
- **Key equations**: `v = u + at`, `s = ut + ½at²`

### Task 2: Projectile + Collision (Medium)
- **ID**: `projectile_collision_medium`
- **Problem**: Ball launched at angle, collides with stationary ball at peak — find max height, post-collision velocity, landing speed
- **Targets**: `h_max`, `v_after_x`, `v_ground`
- **Domain**: 2D Kinematics + Momentum Conservation
- **Max steps**: 12
- **Key equations**: projectile motion, conservation of linear momentum, energy methods

### Task 3: Atwood Machine with Massive Pulley (Hard)
- **ID**: `rotation_newton_hard`
- **Problem**: Two masses over a solid cylindrical pulley — find system acceleration, both tensions, angular acceleration
- **Targets**: `a_sys`, `T1`, `T2`, `alpha_pulley`
- **Domain**: Rotational Mechanics + Newton's Laws (FBD)
- **Max steps**: 15
- **Key equations**: Newton's second law for each mass, torque equation for pulley, rolling constraint

## Reward Function

| Event | Reward |
|-------|--------|
| Correct equation | +0.15 |
| Correct substitution | +0.10 |
| Correct final answer | +0.25 |
| Wrong/invalid step | -0.05 |
| Unknown variable | -0.02 |

**Episode score** = `clamp(sum(step_rewards) / (num_targets × 0.50), 0, 1)`

This gives continuous signal over the trajectory, rewards partial progress, and penalizes flailing.

## Setup & Usage

### Local

```bash
cd physics_verifier_env
pip install fastapi uvicorn sympy openai
uvicorn server.app:app --host 0.0.0.0 --port 8000
```

Test health:
```bash
curl http://localhost:8000/health
```

### Docker

```bash
docker build -t physics-verifier-env .
docker run -p 8000:8000 physics-verifier-env
```

### Running inference

```bash
export API_BASE_URL="https://api.openai.com/v1"
export MODEL_NAME="gpt-3.5-turbo"
export HF_TOKEN="your-api-key"
export ENV_URL="http://localhost:8000"
python inference.py
```

## Baseline Scores

| Task | GPT-3.5-turbo | Difficulty |
|------|--------------|------------|
| `kinematics_1d_easy` | ~0.70 | Easy |
| `projectile_collision_medium` | ~0.40 | Medium |
| `rotation_newton_hard` | ~0.25 | Hard |

*(Scores are approximate and depend on model temperature and parsing.)*

## Why Symbolic Verification Matters

A purely numerical grader would accept `v = u * a * t` if it accidentally evaluates to 24 for specific inputs. Our SymPy-based grader checks **structural equivalence**: `u + a*t` is accepted, `u * a * t` is rejected, regardless of whether the numbers happen to match. This is critical for evaluating whether an agent has actually learned physics rather than pattern-matching.

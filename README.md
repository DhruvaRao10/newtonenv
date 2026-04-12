# Physics Verifier Environment

An OpenEnv-compatible environment that evaluates AI agents on their ability to solve physics problems **step by step**, using **symbolic verification via SymPy** — not just numerical answer checking.

## Motivation

Physics education and tutoring require verifying not just *what* answer a student gives, but *how* they got there. An agent that memorizes `F = ma` but applies `F = mv` and happens to get a numerically close answer on one problem has not learned physics. This environment:

- Presents multi-step physics problems across 4 mechanics sub-domains
- Requires the agent to state the physics law, substitute values, and give the final answer
- Uses SymPy's symbolic simplification (8 strategies) to verify **equation structure**, not just numbers
- Provides partial credit and trajectory-level reward shaping
- 12 problems: 3 difficulty levels × 4 domains
- Difficulty progression adds realism: easy = idealized (no friction, no air resistance), medium = one constraint added, hard = multi-concept chaining

## Action Space

Each action is a JSON object:

| Field | Type | Description |
|-------|------|-------------|
| `step_type` | `str` | `"equation"`, `"substitution"`, or `"final_answer"` |
| `variable` | `str` | Target variable being solved, e.g. `"v_f"`, `"T1"`, `"v_esc"` |
| `expression` | `str` | SymPy-parseable expression |
| `explanation` | `str` | Optional natural language explanation |

### Step types

- **`equation`**: State the physics law. Must be symbolically equivalent to an accepted form (verified via multi-strategy SymPy comparison).
- **`substitution`**: Plug known values. Must evaluate to correct numerical value.
- **`final_answer`**: Numeric result. Must match ground truth within tolerance.

## Observation Space

| Field | Type | Description |
|-------|------|-------------|
| `problem_statement` | `str` | Full problem text |
| `task_id` | `str` | Current task identifier |
| `known_variables` | `dict` | Given quantities with units |
| `target_variables` | `list[str]` | Variables the agent must solve |
| `steps_taken` / `max_steps` | `int` | Step counter |
| `feedback` | `str` | Feedback on the last action |
| `step_rewards` | `list[float]` | Per-step rewards |
| `done` | `bool` | Episode finished |
| `score` | `float` | Cumulative score [0, 1] |

## Tasks (12 total)

### Domain 1: Kinematics (1D + 2D)

| Task | Difficulty | Targets | What changes |
|------|-----------|---------|--------------|
| `kin_easy` | Easy | `v_f`, `s` | 1D, no friction, direct formula |
| `kin_medium` | Medium | `h_max`, `R_range` | 2D projectile from ground, must decompose velocity |
| `kin_hard` | Hard | `h_max`, `t_flight`, `v_land` | 2D from tower — quadratic for time, energy for impact speed |

### Domain 2: Newtonian Mechanics (FBD) + Rotational

| Task | Difficulty | Targets | What changes |
|------|-----------|---------|--------------|
| `newton_easy` | Easy | `a`, `N_force` | Frictionless incline — just resolve mg along/perpendicular |
| `newton_medium` | Medium | `f_k`, `a` | Same incline WITH friction — must compute N first, then f_k, then net a |
| `newton_hard` | Hard | `a_sys`, `T1`, `T2`, `alpha_pulley` | Atwood + massive pulley — 3 simultaneous equations (FBD each mass + torque) + rolling constraint α=a/R |

### Domain 3: Momentum & Collisions

| Task | Difficulty | Targets | What changes |
|------|-----------|---------|--------------|
| `momentum_easy` | Easy | `v_combined`, `KE_lost` | 1D inelastic, single conservation law |
| `momentum_medium` | Medium | `v2f_x`, `v2f_y`, `v2f_speed` | 2D oblique collision — separate x and y momentum |
| `momentum_hard` | Hard | `v_combined`, `v_bullet`, `KE_lost` | Ballistic pendulum — chain momentum (collision) → energy (swing) |

### Domain 4: Gravitation

| Task | Difficulty | Targets | What changes |
|------|-----------|---------|--------------|
| `grav_easy` | Easy | `g_h`, `W_weight` | Inverse-square law at height h=R — direct formula |
| `grav_medium` | Medium | `v_orb`, `T_period` | Low-orbit satellite — derive orbital speed from g₀R, then period |
| `grav_hard` | Hard | `v_esc`, `v_orbit`, `delta_E` | Escape velocity + orbit energy — must chain surface energy → orbital energy → ΔE |

## Symbolic Verification (8 Strategies)

The grader uses a multi-strategy pipeline, all fully deterministic:

1. `simplify(a - b) == 0`
2. `expand` both, then simplify
3. `trigsimp` — sin²θ + cos²θ = 1, double-angle identities
4. `cancel` — equivalent rational forms
5. `factor` both and compare
6. `powsimp` — power expressions
7. `radsimp` — radical forms
8. Numerical probing at 5 deterministic test points — last resort

## Reward Function

| Event | Reward |
|-------|--------|
| Correct equation | +0.15 |
| Correct substitution | +0.10 |
| Correct final answer | +0.25 |
| Wrong/invalid step | -0.05 |
| Unknown variable | -0.02 |

**Episode score** = `clamp(sum(step_rewards) / (num_targets × 0.50), 0, 1)`

## Setup & Usage

### Local

```bash
cd physics_verifier_env
pip install fastapi uvicorn sympy openai python-dotenv
uvicorn server.app:app --host 0.0.0.0 --port 8000
```

### Docker

```bash
docker build -t physics-verifier-env .
docker run -p 8000:8000 physics-verifier-env
```

### Running inference

```bash
# Set in .env or export:
export API_BASE_URL="https://openrouter.ai/api/v1"
export MODEL_NAME="openai/gpt-3.5-turbo"
export HF_TOKEN="your-api-key"
export ENV_URL="http://localhost:8000"
python inference.py
```

## Baseline Scores (Approximate)

| Task | Expected Score | Difficulty |
|------|---------------|------------|
| `kin_easy` | ~0.90 | Easy |
| `kin_medium` | ~0.70 | Medium |
| `kin_hard` | ~0.40 | Hard |
| `newton_easy` | ~0.85 | Easy |
| `newton_medium` | ~0.50 | Medium |
| `newton_hard` | ~0.20 | Hard |
| `momentum_easy` | ~0.75 | Easy |
| `momentum_medium` | ~0.35 | Medium |
| `momentum_hard` | ~0.25 | Hard |
| `grav_easy` | ~0.80 | Easy |
| `grav_medium` | ~0.50 | Medium |
| `grav_hard` | ~0.20 | Hard |

## References

- Lightman et al. (2023), "Let's Verify Step by Step" — process reward models
- Hendrycks et al. (2021), MATH benchmark — outcome-based math evaluation
- Ng et al. (1999), "Policy Invariance Under Reward Transformations" — reward shaping theory
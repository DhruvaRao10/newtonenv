# Physics Verifier Environment

An OpenEnv-compatible environment that evaluates AI agents on their ability to solve physics problems **step by step**, using **symbolic verification via SymPy** — not just numerical answer checking.

## Motivation

Physics education and tutoring require verifying not just *what* answer a student gives, but *how* they got there. An agent that memorizes `F = ma` but applies `F = mv` and happens to get a numerically close answer on one problem has not learned physics. This environment:

- Presents multi-step physics problems across 4 mechanics sub-domains
- Requires the agent to state the physics law, substitute values, and give the final answer
- Uses SymPy's symbolic simplification (8 strategies) to verify that the **equation structure** is correct, not just the number
- Provides partial credit and trajectory-level reward shaping
- 12 problems: 3 difficulty levels × 4 sub-domains

This fills a real gap: there is no existing OpenEnv environment for **symbolic STEM verification**.

## Action Space

Each action is a JSON object with:

| Field | Type | Description |
|-------|------|-------------|
| `step_type` | `str` | One of `"equation"`, `"substitution"`, `"final_answer"` |
| `variable` | `str` | The variable being solved for, e.g. `"v_f"`, `"T1"`, `"a_cm"` |
| `expression` | `str` | SymPy-parseable expression, e.g. `"u + a*t"`, `"0 + 3*8"`, `"24"` |
| `explanation` | `str` | Optional natural language explanation |

### Step types

- **`equation`**: State the physics law/relation. The expression must be **symbolically equivalent** to an accepted form (checked via multi-strategy SymPy comparison). Example: `"u + a*t"` for the first equation of motion.
- **`substitution`**: Plug known values into the equation. The expression must evaluate to the correct numerical value when SymPy substitutes the known quantities. Example: `"0 + 3*8"`.
- **`final_answer`**: The numeric result. Must match the ground truth within tolerance. Example: `"24"` or `"4*sqrt(3)"`.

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

## Tasks (12 total)

### Domain 1: Kinematics 1D

| Task | Difficulty | Targets | Description |
|------|-----------|---------|-------------|
| `kin1d_easy` | Easy | `v_f`, `s` | Uniform acceleration from rest — one equation per target |
| `kin1d_medium` | Medium | `v_max`, `t_stop`, `s_total` | Two-phase motion (accelerate then brake) — requires chaining two phases |
| `kin1d_hard` | Hard | `t_meet`, `s_meet`, `v_f` | Two cars, one accelerating from rest, one at constant speed with 50m head start — requires solving a quadratic |

### Domain 2: Kinematics 2D (Projectile Motion)

| Task | Difficulty | Targets | Description |
|------|-----------|---------|-------------|
| `kin2d_easy` | Easy | `h_max`, `R_range` | Ground-level launch at 45° — direct formula application |
| `kin2d_medium` | Medium | `t_flight`, `x_land` | Launch from a 20m cliff at 30° — requires solving a quadratic for time |
| `kin2d_hard` | Hard | `h_max`, `t_flight`, `v_land` | Launch from 80m tower at 30° — combines quadratic (time), height addition, and energy conservation (impact speed) |

### Domain 3: Momentum & Collisions

| Task | Difficulty | Targets | Description |
|------|-----------|---------|-------------|
| `momentum_easy` | Easy | `v_combined`, `KE_lost` | Perfectly inelastic 1D collision — direct momentum conservation |
| `momentum_medium` | Medium | `v2f_x`, `v2f_y`, `v2f_speed` | 2D collision with deflection — momentum conservation in x and y separately |
| `momentum_hard` | Hard | `v_combined`, `v_bullet`, `KE_lost` | Ballistic pendulum — chains two conservation laws (momentum during collision, energy during swing) |

### Domain 4: Rotational Mechanics + Newtonian (FBD)

| Task | Difficulty | Targets | Description |
|------|-----------|---------|-------------|
| `rotation_easy` | Easy | `alpha_rot`, `omega_f` | Disk with tangential force — torque and angular kinematics |
| `rotation_medium` | Medium | `a_cm`, `f_friction`, `mu_s` | Solid sphere rolling without slipping down incline — rolling constraint + FBD + friction analysis |
| `rotation_hard` | Hard | `a_sys`, `T1`, `T2`, `alpha_pulley` | Atwood machine with massive pulley — requires 3 simultaneous equations (FBD for each mass + torque for pulley) |

## Symbolic Verification (8 Strategies)

The grader does NOT just call `sympy.simplify`. It uses a multi-strategy pipeline, all fully deterministic:

1. `simplify(a - b) == 0` — standard simplification
2. `expand` both, then simplify — catches `(a+b)²` vs `a²+2ab+b²`
3. `trigsimp` — catches `sin²θ + cos²θ = 1`, double-angle identities
4. `cancel` — catches equivalent rational forms like `(a²-b²)/(a+b)` vs `(a-b)`
5. `factor` both and compare — catches factored vs expanded polynomials
6. `powsimp` — catches `aᵐ·aⁿ = aᵐ⁺ⁿ`
7. `radsimp` — catches equivalent radical forms
8. Numerical probing at 5 deterministic test points — last resort fallback

This means `2*(m1-m2)*g/(2*m1+2*m2+M)` is correctly recognized as equivalent to `(m1-m2)*g/(m1+m2+M/2)`, and `v0²(1-cos2θ)/(4g)` is recognized as equivalent to `v0²sin²θ/(2g)`.

## Reward Function

| Event | Reward |
|-------|--------|
| Correct equation | +0.15 |
| Correct substitution | +0.10 |
| Correct final answer | +0.25 |
| Wrong/invalid step | -0.05 |
| Unknown variable | -0.02 |

**Episode score** = `clamp(sum(step_rewards) / (num_targets × 0.50), 0, 1)`

This gives continuous signal over the trajectory, rewards partial progress, and penalizes flailing. The -0.05 penalty is mild enough that an agent can recover from mistakes but can't profit from random guessing.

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
# {"status": "healthy"}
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

## Baseline Scores (Approximate)

| Task | Expected Score | Difficulty |
|------|---------------|------------|
| `kin1d_easy` | ~0.80 | Easy |
| `kin1d_medium` | ~0.50 | Medium |
| `kin1d_hard` | ~0.35 | Hard |
| `kin2d_easy` | ~0.75 | Easy |
| `kin2d_medium` | ~0.45 | Medium |
| `kin2d_hard` | ~0.30 | Hard |
| `momentum_easy` | ~0.70 | Easy |
| `momentum_medium` | ~0.40 | Medium |
| `momentum_hard` | ~0.25 | Hard |
| `rotation_easy` | ~0.70 | Easy |
| `rotation_medium` | ~0.30 | Medium |
| `rotation_hard` | ~0.20 | Hard |

Scores depend on model capability and JSON parsing reliability. Hard tasks genuinely challenge frontier models because they require chaining multiple physics concepts and producing SymPy-parseable expressions.

## Why Symbolic Verification Matters

A purely numerical grader would accept `v = u * a * t` if it accidentally evaluates to 24 for specific inputs. Our SymPy-based grader checks **structural equivalence**: `u + a*t` is accepted, `u * a * t` is rejected, regardless of whether the numbers happen to match. This is critical for evaluating whether an agent has actually learned physics rather than pattern-matching.

## References

- Lightman et al. (2023), "Let's Verify Step by Step" — process reward models for math
- Hendrycks et al. (2021), MATH benchmark — outcome-based math evaluation
- Ng et al. (1999), "Policy Invariance Under Reward Transformations" — reward shaping theory

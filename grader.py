"""
Deterministic symbolic grader for physics solutions.

Uses SymPy with multi-strategy equivalence checking:
1. simplify(a - b) == 0
2. expand then simplify
3. trigsimp for trig identities
4. cancel for rational expressions
5. factor comparison
6. powsimp / radsimp for power/radical forms
7. numerical probing at deterministic seed points

All strategies are deterministic
""" 

import sympy as sp
from sympy.parsing.sympy_parser import (
    parse_expr,
    standard_transformations,
    implicit_multiplication_application,
    convert_xor,
)
from typing import Dict, Tuple, Optional, List
import math

TRANSFORMATIONS = standard_transformations + (
    implicit_multiplication_application,
    convert_xor,
)

# Symbol dictionary 

_SYMBOL_DEFS = {
    # Kinematics 1D
    "t": "real", "u": "real", "v": "real", "a": "real", "s": "real",
    "v_f": "real", "v_i": "real", "s1": "real", "s2": "real",
    "s_total": "real", "t1": "real", "t2": "real", "t_total": "real",
    "t_stop": "real", "a1": "real", "a2": "real",
    "v_max": "real", "d": "real", "d_gap": "real",
    "t_meet": "real", "s_meet": "real",
    "u1": "real", "u2": "real", "v_B0": "real",

    # Kinematics 2D
    "v0": "real", "v0x": "real", "v0y": "real",
    "v_x": "real", "v_y": "real",
    "v_y_final": "real", "v_after_x": "real",
    "h_max": "real", "h": "real", "H": "real",
    "R_range": "real", "x_land": "real", "y_land": "real",
    "t_flight": "real", "t_up": "real",
    "v_ground": "real", "v_land": "real",
    "theta": "real", "phi": "real", "theta_A": "real", "theta_B": "real",
    "x_meet": "real", "y_meet": "real", "t_meet_proj": "real",
    "v0_A": "real", "v0_B": "real",

    # Momentum & Collisions
    "m": "real", "m1": "real", "m2": "real",
    "v1": "real", "v2": "real", "v1i": "real", "v2i": "real",
    "v1f": "real", "v2f": "real", "v_cm": "real",
    "p": "real", "p1": "real", "p2": "real",
    "p_total": "real", "p_x": "real", "p_y": "real",
    "KE_i": "real", "KE_f": "real", "KE_lost": "real",
    "v_combined": "real",
    "v_bullet": "real", "m_bullet": "real", "m_block": "real",
    "h_pendulum": "real", "h_swing": "real",
    "v2f_x": "real", "v2f_y": "real", "v2f_speed": "real",
    "v1f_x": "real", "v1f_y": "real",

    # Rotational mechanics
    "omega": "real", "omega_0": "real", "omega_f": "real",
    "alpha": "real", "alpha_pulley": "real", "alpha_rot": "real",
    "I": "real", "I_cm": "real", "I_disk": "real", "I_sphere": "real",
    "tau": "real", "tau_net": "real",
    "r": "real", "R": "real",
    "L": "real", "L_angular": "real",
    "a_cm": "real",

    # Newton's laws / FBD
    "F": "real", "F_net": "real", "F_applied": "real",
    "N": "real", "N_force": "real",
    "T": "real", "T1": "real", "T2": "real",
    "f_friction": "real", "f_s": "real", "f_k": "real",
    "mu": "real", "mu_s": "real", "mu_k": "real",
    "a_sys": "real",
    "M": "real", "M_pulley": "real",

    # Energy
    "KE": "real", "PE": "real", "E_total": "real",
    "W": "real", "P_power": "real",

    # Gravity
    "g": "real", "G_const": "positive",
}

LOCAL_DICT = {}
for name, assumption in _SYMBOL_DEFS.items():
    if assumption == "positive":
        LOCAL_DICT[name] = sp.Symbol(name, positive=True)
    else:
        LOCAL_DICT[name] = sp.Symbol(name, real=True)

# Constants and functions
LOCAL_DICT["pi"] = sp.pi
LOCAL_DICT.update({
    "sin": sp.sin, "cos": sp.cos, "tan": sp.tan,
    "sqrt": sp.sqrt, "Rational": sp.Rational,
    "asin": sp.asin, "acos": sp.acos, "atan": sp.atan,
    "atan2": sp.atan2, "abs": sp.Abs,
    "log": sp.log, "ln": sp.log, "exp": sp.exp,
})


def safe_parse(expr_str: str) -> Optional[sp.Expr]:
    """Parse a string into a SymPy expression safely."""
    try:
        return parse_expr(
            expr_str,
            local_dict=LOCAL_DICT,
            transformations=TRANSFORMATIONS,
            evaluate=True,
        )
    except Exception:
        return None


# trying to make the canonical form reduction more robust 

def _are_symbolically_equal(expr_a: sp.Expr, expr_b: sp.Expr) -> bool:
    """
    Check symbolic equivalence using multiple deterministic strategies.
    Returns True if ANY strategy confirms equivalence.
    """
    diff = expr_a - expr_b

    try:
        if sp.simplify(diff) == 0:
            return True
    except Exception:
        pass

    try:
        if sp.simplify(sp.expand(expr_a) - sp.expand(expr_b)) == 0:
            return True
    except Exception:
        pass

    try:
        if sp.trigsimp(diff) == 0:
            return True
    except Exception:
        pass

    try:
        if sp.cancel(diff) == 0:
            return True
    except Exception:
        pass

    try:
        if sp.simplify(sp.factor(expr_a) - sp.factor(expr_b)) == 0:
            return True
    except Exception:
        pass

    try:
        if sp.simplify(sp.powsimp(expr_a) - sp.powsimp(expr_b)) == 0:
            return True
    except Exception:
        pass

    try:
        if sp.radsimp(diff) == 0:
            return True
    except Exception:
        pass

    free_syms = sorted(diff.free_symbols, key=str)
    if free_syms:
        test_points = _deterministic_test_points(len(free_syms))
        all_zero = True
        for vals in test_points:
            pt = {s: v for s, v in zip(free_syms, vals)}
            try:
                val = complex(diff.subs(pt).evalf())
                if abs(val) > 1e-8:
                    all_zero = False
                    break
            except Exception:
                all_zero = False
                break
        if all_zero:
            return True

    return False


def _deterministic_test_points(n_vars: int) -> list:
    """
    Generate 5 sets of deterministic test values for n_vars variables.
    Uses carefully chosen values: no zeros, no pi/2 multiples,
    all distinct .
    """
    base_sets = [
        [sp.Rational(7, 3), sp.Rational(11, 5), sp.Rational(13, 7),
         sp.Rational(17, 9), sp.Rational(19, 11), sp.Rational(23, 13)],
        [sp.Rational(2, 1), sp.Rational(3, 1), sp.Rational(5, 1),
         sp.Rational(7, 1), sp.Rational(11, 1), sp.Rational(13, 1)],
        [sp.Rational(1, 2), sp.Rational(1, 3), sp.Rational(1, 5),
         sp.Rational(1, 7), sp.Rational(1, 11), sp.Rational(1, 13)],
        [sp.Rational(3, 2), sp.Rational(5, 3), sp.Rational(7, 5),
         sp.Rational(9, 7), sp.Rational(11, 9), sp.Rational(13, 11)],
        [sp.Rational(4, 3), sp.Rational(8, 5), sp.Rational(14, 9),
         sp.Rational(16, 11), sp.Rational(20, 13), sp.Rational(22, 15)],
    ]
    return [vals[:n_vars] for vals in base_sets]


# Verification Functions 

def verify_equation(
    variable: str,
    expr_str: str,
    acceptable_equations: List[str],
) -> Tuple[bool, str]:
    """
    Check if the submitted equation is symbolically equivalent
    to one of the acceptable equations for this variable.
    Uses multi-strategy comparison.
    """
    submitted = safe_parse(expr_str)
    if submitted is None:
        return False, f"Could not parse expression: '{expr_str}'"

    for ref_str in acceptable_equations:
        ref_expr = safe_parse(ref_str)
        if ref_expr is None:
            continue
        if _are_symbolically_equal(submitted, ref_expr):
            return True, "Correct equation identified."

    return False, (
        f"The equation '{expr_str}' for '{variable}' does not match any "
        "accepted physics law for this sub-problem."
    )


def verify_substitution(
    expr_str: str,
    symbolic_known: Dict[str, float],
    expected_value: float,
    tolerance: float = 1e-6,
) -> Tuple[bool, str]:
    """
    Substitute known values into expression and check if it evaluates
    to the expected numerical value.
    """
    expr = safe_parse(expr_str)
    if expr is None:
        return False, f"Could not parse expression: '{expr_str}'"

    subs_dict = {}
    for k, val in symbolic_known.items():
        sym = LOCAL_DICT.get(k)
        if sym is not None and isinstance(sym, sp.Basic):
            subs_dict[sym] = val

    try:
        result_expr = expr.subs(subs_dict)
        result = float(result_expr.evalf())
    except Exception as e:
        return False, f"Could not evaluate after substitution: {e}"

    if not math.isfinite(result):
        return False, f"Substitution produced non-finite value: {result}"

    if math.isclose(result, expected_value, rel_tol=tolerance, abs_tol=tolerance):
        return True, f"Substitution correct: {result:.6g}"
    else:
        return False, (
            f"Substitution gives {result:.6g}, expected {expected_value:.6g}."
        )


def verify_final_answer(
    expr_str: str,
    expected_value: float,
    tolerance: float = 1e-3,
) -> Tuple[bool, str]:
    """
    Check if the final answer expression evaluates to the expected value.
    Accepts both exact symbolic forms (4*sqrt(3)) and numeric (6.928).
    """
    expr = safe_parse(expr_str)
    if expr is not None:
        try:
            val = float(expr.evalf())
        except Exception:
            return False, f"Could not evaluate final answer: '{expr_str}'"
    else:
        # Fallback: try direct float parse
        try:
            val = float(expr_str)
        except ValueError:
            return False, f"Could not parse final answer: '{expr_str}'"

    if not math.isfinite(val):
        return False, f"Final answer is non-finite: {val}"

    if math.isclose(val, expected_value, rel_tol=tolerance, abs_tol=tolerance):
        return True, f"Correct! Value = {val:.6g}"
    else:
        return False, f"Incorrect. Got {val:.6g}, expected {expected_value:.6g}."


#Step grading 

def grade_step(
    step_type: str,
    variable: str,
    expression: str,
    task_config: dict,
) -> Tuple[float, str]:
    """
    Grade a single step. Returns reward and feedback 

    Reward scheme:
    - equation:     +0.15 per correct equation
    - substitution: +0.10 per correct substitution
    - final_answer: +0.25 per correct final answer
    - wrong step:   -0.05 penalty
    - invalid:      -0.02 minor penalty
    """
    target_vars = task_config["target_variables"]
    acceptable = task_config.get("acceptable_equations", {})
    ground_truth = task_config["ground_truth"]
    symbolic_known = task_config.get("symbolic_known", {})

    if variable not in target_vars and variable not in ground_truth:
        return -0.02, f"Variable '{variable}' is not a target variable for this problem."

    if step_type == "equation":
        eq_list = acceptable.get(variable, [])
        if not eq_list:
            return -0.02, f"No accepted equations registered for '{variable}'."
        ok, fb = verify_equation(variable, expression, eq_list)
        return (0.15, fb) if ok else (-0.05, fb)

    elif step_type == "substitution":
        expected = ground_truth.get(variable)
        if expected is None:
            return -0.02, f"No ground truth for '{variable}'."
        ok, fb = verify_substitution(expression, symbolic_known, expected)
        return (0.10, fb) if ok else (-0.05, fb)

    elif step_type == "final_answer":
        expected = ground_truth.get(variable)
        if expected is None:
            return -0.02, f"No ground truth for '{variable}'."
        ok, fb = verify_final_answer(expression, expected)
        return (0.25, fb) if ok else (-0.05, fb)

    else:
        return -0.02, (
            f"Unknown step_type '{step_type}'. "
            "Use 'equation', 'substitution', or 'final_answer'."
        )


def compute_episode_score(step_rewards: list, task_config: dict) -> float:
    """
    Compute normalized episode score in [0, 1].
    Max possible = num_targets × (0.15 + 0.10 + 0.25) = num_targets × 0.50
    """
    n_targets = len(task_config["target_variables"])
    max_possible = n_targets * 0.50
    raw = sum(step_rewards)
    return max(0.0, min(1.0, raw / max_possible)) if max_possible > 0 else 0.0

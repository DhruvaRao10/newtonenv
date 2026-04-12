"""
Deterministic symbolic grader for physics solutions.

Uses SymPy to verify:
1. Whether the equation/law cited is valid for the target variable.
2. Whether substitution is algebraically correct.
3. Whether the final numerical answer matches ground truth.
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

# Allowed symbols for parsing
# TODO symbols for mechanics and gravitation are not sufficient 



SYMBOL_NAMES = {
    "t", "u", "v", "a", "s", "g", "m", "m1", "m2",
    "v0", "v1", "v2", "v1f", "v2f", "v0x", "v0y",
    "v_f", "v_y_final", "v_after_x", "h_max", "v_ground",
    "theta", "omega", "alpha", "I", "tau", "r", "F", "N",
    "M", "M_pulley", "R", "G_const", "h",
    "T1", "T2", "a_sys", "alpha_pulley",
    "pi",
}

LOCAL_DICT = {}
for name in SYMBOL_NAMES:
    if name == "pi":
        LOCAL_DICT["pi"] = sp.pi
    elif name == "I":
        LOCAL_DICT["I"] = sp.Symbol("I", real=True)
    else:
        LOCAL_DICT[name] = sp.Symbol(name, real=True)

# Also allow standard math functions
LOCAL_DICT.update({
    "sin": sp.sin, "cos": sp.cos, "tan": sp.tan,
    "sqrt": sp.sqrt, "Rational": sp.Rational,
    "asin": sp.asin, "acos": sp.acos, "atan": sp.atan,
    "atan2": sp.atan2, "abs": sp.Abs,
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


def verify_equation(
    variable: str,
    expr_str: str,
    acceptable_equations: List[str],
) -> Tuple[bool, str]:
    """
    Check if the submitted equation is symbolically equivalent
    to one of the acceptable equations for this variable.
    Returns (is_valid, feedback).
    """
    submitted = safe_parse(expr_str)
    if submitted is None:
        return False, f"Could not parse expression: {expr_str}"

    for ref_str in acceptable_equations:
        ref_expr = safe_parse(ref_str)
        if ref_expr is None:
            continue
        diff = sp.simplify(submitted - ref_expr)
        if diff == 0:
            return True, "Correct equation identified."
        # Also check if structurally equivalent via expand
        if sp.simplify(sp.expand(submitted) - sp.expand(ref_expr)) == 0:
            return True, "Correct equation identified (equivalent form)."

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
    substitute and verify if results in expected value 
    """
    expr = safe_parse(expr_str)
    if expr is None:
        return False, f"Could not parse expression: {expr_str}"

    subs_dict = {}
    for k, val in symbolic_known.items():
        sym = LOCAL_DICT.get(k)
        if sym is not None and isinstance(sym, sp.Basic):
            subs_dict[sym] = val

    try:
        result = float(expr.subs(subs_dict).evalf())
    except Exception as e:
        return False, f"Could not evaluate after substitution: {e}"

    if math.isclose(result, expected_value, rel_tol=tolerance, abs_tol=tolerance):
        return True, f"Substitution correct: {result:.6g}"
    else:
        return False, (
            f"Substitution gives {result:.6g}, expected {expected_value:.6g}."
        )


def verify_final_answer(
    expr_str: str,
    expected_value: float,
    tolerance: float = 1e-4,
) -> Tuple[bool, str]:
    """
    answer should match expected ground truth value  
    """
    expr = safe_parse(expr_str)
    if expr is None:
        # Try direct float parse
        try:
            val = float(expr_str)
        except ValueError:
            return False, f"Could not parse final answer: {expr_str}"
    else:
        try:
            val = float(expr.evalf())
        except Exception:
            return False, f"Could not evaluate final answer: {expr_str}"

    if math.isclose(val, expected_value, rel_tol=tolerance, abs_tol=tolerance):
        return True, f"Correct! Value = {val:.6g}"
    else:
        return False, f"Incorrect. Got {val:.6g}, expected {expected_value:.6g}."


def grade_step(
    step_type: str,
    variable: str,
    expression: str,
    task_config: dict,
) -> Tuple[float, str]:
    """
    Grade a single step. Returns (reward, feedback).

    Reward scheme:
    - equation:     0.15 per correct equation
    - substitution: 0.10 per correct substitution
    - final_answer: 0.25 per correct final answer
    - wrong step:   -0.05 penalty
    """
    
    target_vars = task_config["target_variables"]
    acceptable = task_config.get("acceptable_equations", {})
    ground_truth = task_config["ground_truth"]
    symbolic_known = task_config.get("symbolic_known", {})

    if variable not in target_vars and variable not in ground_truth:
        return -0.02, f"Variable '{variable}' is not a target variable."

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
        return -0.02, f"Unknown step_type '{step_type}'. Use equation/substitution/final_answer."


def compute_episode_score(step_rewards: list, task_config: dict) -> float:
    """
    Compute normalized episode score in [0, 1].
    Max possible = num_targets * (0.15 + 0.10 + 0.25) = num_targets * 0.5
    """
    n_targets = len(task_config["target_variables"])
    max_possible = n_targets * 0.50
    raw = sum(step_rewards)
    return max(0.0, min(1.0, raw / max_possible)) if max_possible > 0 else 0.0

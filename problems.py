"""
Physics problem bank with symbolic ground truth solutions.
Each task defines problems, known variables, target variables,
acceptable equations, and the symbolic derivation chain.
"""
import sympy as sp

# Common symbols
t, u, v, a, s, g = sp.symbols('t u v a s g', real=True)
m, m1, m2, v1, v2, v1f, v2f = sp.symbols('m m1 m2 v1 v2 v1f v2f', real=True)
theta, omega, alpha, I, tau, r, F, N = sp.symbols(
    'theta omega alpha I tau r F N', real=True
)
M, R, G_const, h = sp.symbols('M R G_const h', positive=True)


# Task DEF

TASKS = {
    # 1D kinematics 
    
    "kinematics_1d_easy": {
        "domain": "kinematics_1d",
        "difficulty": "easy",
        "problem_statement": (
            "A car starts from rest and accelerates uniformly at 3 m/s² "
            "for 8 seconds. Find: (a) the final velocity, (b) the distance "
            "travelled."
        ),
        "known_variables": {
            "u": "0 m/s",
            "a": "3 m/s²",
            "t": "8 s",
        },
        "target_variables": ["v_f", "s"],
        "ground_truth": {
            "v_f": 24.0,   # u + a*t = 0 + 3*8
            "s": 96.0,     # u*t + 0.5*a*t² = 0 + 0.5*3*64
        },
        "acceptable_equations": {
            "v_f": [
                "u + a*t",
            ],
            "s": [
                "u*t + Rational(1,2)*a*t**2",
                "u*t + a*t**2/2",
                "(u + v_f)*t/2",
            ],
        },
        "symbolic_known": {"u": 0, "a": 3, "t": 8},
        "max_steps": 8,
    },

    # medium -> momentum collision + projectile motion 
    "projectile_collision_medium": {
        "domain": "kinematics_2d_momentum",
        "difficulty": "medium",
        "problem_statement": (
            "A ball of mass 2 kg is launched at 20 m/s at 30° above the "
            "horizontal from the ground. At its highest point it collides "
            "with a stationary ball of mass 3 kg and sticks to it. "
            "Find: (a) the maximum height reached before collision, "
            "(b) the horizontal velocity of the combined mass just after "
            "collision, (c) the speed at which the combined mass hits the "
            "ground (ignoring air resistance, g = 10 m/s²)."
        ),
        "known_variables": {
            "m1": "2 kg",
            "v0": "20 m/s",
            "theta": "30°",
            "m2": "3 kg",
            "v2_i": "0 m/s",
            "g": "10 m/s²",
        },
        "target_variables": ["h_max", "v_after_x", "v_ground"],
        "ground_truth": {
            # v0y = 20*sin(30°) = 10 m/s, v0x = 20*cos(30°) = 10√3
            # h = v0y²/(2g) = 100/20 = 5 m
            "h_max": 5.0,
            # momentum cons: m1*v0x = (m1+m2)*v_after_x
            # v_after_x = 2*10√3 / 5 = 4√3 ≈ 6.9282
            "v_after_x": float(4 * sp.sqrt(3)),
            # falling from h=5: v_y² = 2*g*h = 100, v_y = 10
            # v = sqrt(v_after_x² + v_y²) = sqrt(48+100) = sqrt(148)
            "v_ground": float(sp.sqrt(148)),
        },
        "acceptable_equations": {
            "h_max": [
                "v0y**2 / (2*g)",
                "(v0*sin(theta))**2 / (2*g)",
            ],
            "v_after_x": [
                "m1*v0x / (m1 + m2)",
                "m1*v0*cos(theta) / (m1 + m2)",
            ],
            "v_ground": [
                "sqrt(v_after_x**2 + 2*g*h_max)",
                "sqrt(v_after_x**2 + v_y_final**2)",
            ],
        },
        "symbolic_known": {
            "m1": 2, "v0": 20, "theta": sp.pi / 6,
            "m2": 3, "g": 10,
        },
        "max_steps": 12,
    },

    # Atwood pulley problems 
    # TODO have to select more curated problems even for running tests 
    
    "rotation_newton_hard": {
        "domain": "rotational_newtonian",
        "difficulty": "hard",
        "problem_statement": (
            "An Atwood machine consists of masses m₁ = 8 kg and m₂ = 5 kg "
            "connected by a massless inextensible string over a solid "
            "cylindrical pulley of mass M = 4 kg and radius R = 0.2 m. "
            "The string does not slip on the pulley. "
            "Find: (a) the linear acceleration of the system, "
            "(b) the tensions T₁ and T₂ in the string on each side, "
            "(c) the angular acceleration of the pulley. "
            "(Use g = 10 m/s².)"
        ),
        "known_variables": {
            "m1": "8 kg",
            "m2": "5 kg",
            "M_pulley": "4 kg",
            "R": "0.2 m",
            "g": "10 m/s²",
        },
        "target_variables": ["a_sys", "T1", "T2", "alpha_pulley"],
        "ground_truth": {
            # I = MR²/2 = 4*0.04/2 = 0.08
            # (m1-m2)*g = (m1+m2+M/2)*a  (equivalent mass for solid cylinder)
            # (8-5)*10 = (8+5+2)*a => 30 = 15*a => a = 2 m/s²
            "a_sys": 2.0,
            # T1 = m1*(g - a) = 8*(10-2) = 64 N
            "T1": 64.0,
            # T2 = m2*(g + a) = 5*(10+2) = 60 N
            "T2": 60.0,
            # alpha = a/R = 2/0.2 = 10 rad/s²
            "alpha_pulley": 10.0,
        },
        "acceptable_equations": {
            "a_sys": [
                "(m1 - m2)*g / (m1 + m2 + M_pulley/2)",
                "(m1 - m2)*g / (m1 + m2 + I/R**2)",
            ],
            "T1": [
                "m1*(g - a_sys)",
                "m1*g - m1*a_sys",
            ],
            "T2": [
                "m2*(g + a_sys)",
                "m2*g + m2*a_sys",
            ],
            "alpha_pulley": [
                "a_sys / R",
            ],
        },
        "symbolic_known": {
            "m1": 8, "m2": 5, "M_pulley": 4, "R": sp.Rational(1, 5), "g": 10,
        },
        "max_steps": 15,
    },
}

TASK_IDS = list(TASKS.keys())

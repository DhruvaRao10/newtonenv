"""
Physics problem bank: 4 subdomains × 3 difficulties = 12 tasks.

Subdomains:
  1. Kinematics (1D + 2D)         — easy=1D, medium=2D ground, hard=2D from height
  2. Newtonian Mechanics + Rotational — easy=frictionless FBD, medium=friction, hard=Atwood+pulley
  3. Momentum & Collisions        — easy=inelastic 1D, medium=2D oblique, hard=ballistic pendulum
  4. Gravitation                  — easy=g at height, medium=orbital speed/period, hard=escape+orbit energy

Difficulty philosophy:
  Easy   → direct formula application, idealized (no friction, no air resistance)
  Medium → two-step reasoning, one realistic constraint (friction, quadratic, 2D decomposition)
  Hard   → multi-concept chaining, multiple constraints (rotational + FBD, energy + momentum, orbit energy)
"""
import sympy as sp


#  DOMAIN 1: KINEMATICS (1D + 2D)

kin_easy = {
    "domain": "kinematics",
    "difficulty": "easy",
    "problem_statement": (
        "A car starts from rest and accelerates uniformly at 3 m/s² "
        "for 8 seconds. No friction or air resistance. "
        "Find: (a) the final velocity, (b) the distance travelled."
    ),
    "known_variables": {
        "u": "0 m/s",
        "a": "3 m/s²",
        "t": "8 s",
    },
    "target_variables": ["v_f", "s"],
    "ground_truth": {
        "v_f": 24.0,
        "s": 96.0,
    },
    "acceptable_equations": {
        "v_f": [
            "u + a*t",
        ],
        "s": [
            "u*t + a*t**2/2",
            "u*t + Rational(1,2)*a*t**2",
            "(u + v_f)*t/2",
            "v_f*t - a*t**2/2",
        ],
    },
    "symbolic_known": {"u": 0, "a": 3, "t": 8},
    "max_steps": 8,
}

kin_medium = {
    "domain": "kinematics",
    "difficulty": "medium",
    "problem_statement": (
        "A ball is launched from ground level at 45° above the horizontal "
        "with an initial speed of 20 m/s. Ignore air resistance. "
        "Find: (a) the maximum height reached, "
        "(b) the horizontal range. "
        "(Use g = 10 m/s².)"
    ),
    "known_variables": {
        "v0": "20 m/s",
        "theta": "45°",
        "g": "10 m/s²",
    },
    "target_variables": ["h_max", "R_range"],
    "ground_truth": {
        # h = v0² sin²45 / (2g) = 400×0.5/20 = 10
        "h_max": 10.0,
        # R = v0² sin90 / g = 400/10 = 40
        "R_range": 40.0,
    },
    "acceptable_equations": {
        "h_max": [
            "(v0*sin(theta))**2 / (2*g)",
            "v0**2 * sin(theta)**2 / (2*g)",
            "v0y**2 / (2*g)",
        ],
        "R_range": [
            "v0**2 * sin(2*theta) / g",
            "2 * v0**2 * sin(theta)*cos(theta) / g",
            "v0x * 2 * v0y / g",
        ],
    },
    "symbolic_known": {"v0": 20, "theta": sp.pi / 4, "g": 10},
    "max_steps": 10,
}

kin_hard = {
    "domain": "kinematics",
    "difficulty": "hard",
    "problem_statement": (
        "A ball is projected from the top of a tower of height 80 m at "
        "30° above the horizontal with a speed of 40 m/s. Ignore air "
        "resistance. Find: "
        "(a) the maximum height above the ground, "
        "(b) the total time of flight until it hits the ground, "
        "(c) the speed just before it hits the ground. "
        "(Use g = 10 m/s².)"
    ),
    "known_variables": {
        "v0": "40 m/s",
        "theta": "30°",
        "H": "80 m (tower height)",
        "g": "10 m/s²",
    },
    "target_variables": ["h_max", "t_flight", "v_land"],
    "ground_truth": {
        # v0y = 40 sin30 = 20, v0x = 40 cos30 = 20√3
        # h_max = 80 + 20²/(2×10) = 80 + 20 = 100
        "h_max": 100.0,
        # -80 = 20t - 5t² → 5t² - 20t - 80 = 0 → t²-4t-16=0
        # t = (4+√(16+64))/2 = (4+√80)/2 = 2+2√5
        "t_flight": float(2 + 2 * sp.sqrt(5)),
        # energy: v² = v0² + 2gH = 1600+1600 = 3200 → v = 40√2
        "v_land": float(40 * sp.sqrt(2)),
    },
    "acceptable_equations": {
        "h_max": [
            "H + (v0*sin(theta))**2 / (2*g)",
            "H + v0y**2 / (2*g)",
            "H + v0**2 * sin(theta)**2 / (2*g)",
        ],
        "t_flight": [
            "(v0*sin(theta) + sqrt((v0*sin(theta))**2 + 2*g*H)) / g",
            "(v0y + sqrt(v0y**2 + 2*g*H)) / g",
        ],
        "v_land": [
            "sqrt(v0**2 + 2*g*H)",
            "sqrt(v0x**2 + v0y**2 + 2*g*H)",
        ],
    },
    "symbolic_known": {"v0": 40, "theta": sp.pi / 6, "H": 80, "g": 10},
    "max_steps": 12,
}


# ═══════════════════════════════════════════════════════════════════
#  DOMAIN 2: NEWTONIAN MECHANICS (FBD) + ROTATIONAL
# ═══════════════════════════════════════════════════════════════════

newton_easy = {
    "domain": "newtonian_rotational",
    "difficulty": "easy",
    "problem_statement": (
        "A 5 kg block slides down a frictionless inclined plane that "
        "makes an angle of 30° with the horizontal. "
        "Find: (a) the acceleration of the block down the incline, "
        "(b) the normal force exerted by the incline on the block. "
        "(Use g = 10 m/s².)"
    ),
    "known_variables": {
        "m": "5 kg",
        "theta": "30°",
        "g": "10 m/s²",
        "friction": "none (frictionless)",
    },
    "target_variables": ["a", "N_force"],
    "ground_truth": {
        # a = g sinθ = 10 × 0.5 = 5 m/s²
        "a": 5.0,
        # N = mg cosθ = 50 × cos30 = 25√3 ≈ 43.30 N
        "N_force": float(25 * sp.sqrt(3)),
    },
    "acceptable_equations": {
        "a": [
            "g*sin(theta)",
        ],
        "N_force": [
            "m*g*cos(theta)",
        ],
    },
    "symbolic_known": {"m": 5, "theta": sp.pi / 6, "g": 10},
    "max_steps": 8,
}

newton_medium = {
    "domain": "newtonian_rotational",
    "difficulty": "medium",
    "problem_statement": (
        "A 5 kg block slides down an inclined plane at 30 degrees to the "
        "horizontal. The coefficient of kinetic friction is μ_k = 0.2. "
        "Find: (a) the friction force acting on the block, "
        "(b) the net acceleration of the block down the incline. "
        "(Use g = 10 m/s².)"
    ),
    "known_variables": {
        "m": "5 kg",
        "theta": "30°",
        "mu_k": "0.2",
        "g": "10 m/s²",
    },
    "target_variables": ["f_k", "a"],
    "ground_truth": {
        # N = mg cosθ = 25√3
        # f_k = μ_k × N = 0.2 × 25√3 = 5√3 ≈ 8.66 N
        "f_k": float(5 * sp.sqrt(3)),
        # a = g(sinθ − μ_k cosθ) = 10(0.5 − 0.2×√3/2) = 5 − √3 ≈ 3.27
        "a": float(5 - sp.sqrt(3)),
    },
    "acceptable_equations": {
        "f_k": [
            "mu_k * m * g * cos(theta)",
            "mu_k * N_force",
        ],
        "a": [
            "g*(sin(theta) - mu_k*cos(theta))",
            "g*sin(theta) - mu_k*g*cos(theta)",
            "(m*g*sin(theta) - f_k) / m",
        ],
    },
    "symbolic_known": {
        "m": 5, "theta": sp.pi / 6, "g": 10, "mu_k": sp.Rational(1, 5),
    },
    "max_steps": 10,
}

newton_hard = {
    "domain": "newtonian_rotational",
    "difficulty": "hard",
    "problem_statement": (
        "An Atwood machine consists of masses m₁ = 8 kg and m₂ = 5 kg "
        "connected by a massless inextensible string over a solid "
        "cylindrical pulley of mass M = 4 kg and radius R = 0.2 m. "
        "The string does not slip on the pulley. "
        "Find: (a) the linear acceleration of the system, "
        "(b) the tension T1 in the string on the m₁ side, "
        "(c) the tension T2 in the string on the m₂ side, "
        "(d) the angular acceleration of the pulley. "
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
        # I = MR²/2; effective: (m1-m2)g = (m1+m2+M/2)a
        # 30 = 15a → a = 2 m/s²
        "a_sys": 2.0,
        # T1 = m1(g−a) = 8×8 = 64 N
        "T1": 64.0,
        # T2 = m2(g+a) = 5×12 = 60 N
        "T2": 60.0,
        # α = a/R = 2/0.2 = 10 rad/s²
        "alpha_pulley": 10.0,
    },
    "acceptable_equations": {
        "a_sys": [
            "(m1 - m2)*g / (m1 + m2 + M_pulley/2)",
            "(m1 - m2)*g / (m1 + m2 + I/(R**2))",
            "2*(m1 - m2)*g / (2*m1 + 2*m2 + M_pulley)",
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
            "(T1 - T2)*2 / (M_pulley*R)",
        ],
    },
    "symbolic_known": {
        "m1": 8, "m2": 5, "M_pulley": 4,
        "R": sp.Rational(1, 5), "g": 10,
    },
    "max_steps": 15,
}


# ═══════════════════════════════════════════════════════════════════
#  DOMAIN 3: MOMENTUM & COLLISIONS
# ═══════════════════════════════════════════════════════════════════

momentum_easy = {
    "domain": "momentum_collisions",
    "difficulty": "easy",
    "problem_statement": (
        "A 4 kg block moving at 6 m/s collides head-on with a 2 kg block "
        "at rest. They stick together (perfectly inelastic collision). "
        "Find: (a) the velocity of the combined mass after collision, "
        "(b) the kinetic energy lost in the collision."
    ),
    "known_variables": {
        "m1": "4 kg",
        "v1i": "6 m/s",
        "m2": "2 kg",
        "v2i": "0 m/s",
    },
    "target_variables": ["v_combined", "KE_lost"],
    "ground_truth": {
        # p cons: 4×6 = 6×v → v = 4
        "v_combined": 4.0,
        # KE_i = 72, KE_f = 48, lost = 24
        "KE_lost": 24.0,
    },
    "acceptable_equations": {
        "v_combined": [
            "m1*v1i / (m1 + m2)",
            "(m1*v1i + m2*v2i) / (m1 + m2)",
        ],
        "KE_lost": [
            "Rational(1,2)*m1*v1i**2 - Rational(1,2)*(m1+m2)*v_combined**2",
            "m1*v1i**2/2 - (m1+m2)*v_combined**2/2",
            "Rational(1,2)*m1*m2*v1i**2 / (m1 + m2)",
            "m1*m2*v1i**2 / (2*(m1+m2))",
        ],
    },
    "symbolic_known": {"m1": 4, "v1i": 6, "m2": 2, "v2i": 0},
    "max_steps": 8,
}

momentum_medium = {
    "domain": "momentum_collisions",
    "difficulty": "medium",
    "problem_statement": (
        "A 2 kg ball moving at 6 m/s along the x-axis collides with a "
        "stationary 2 kg ball. After the collision, the first ball moves "
        "at 3√3 m/s at 30° above the x-axis. "
        "Find: (a) the x-component of the second ball's velocity after "
        "collision, (b) the y-component of the second ball's velocity "
        "after collision, (c) the speed of the second ball after collision."
    ),
    "known_variables": {
        "m1": "2 kg",
        "m2": "2 kg",
        "v1i": "6 m/s (along x)",
        "v1f": "3√3 m/s",
        "phi": "30° (angle of m₁ after collision, above x-axis)",
    },
    "target_variables": ["v2f_x", "v2f_y", "v2f_speed"],
    "ground_truth": {
        # p_x: 12 = 2×3√3×cos30 + 2×v2f_x = 9 + 2v2f_x → v2f_x = 1.5
        "v2f_x": 1.5,
        # p_y: 0 = 2×3√3×sin30 − 2×v2f_y → v2f_y = 3√3/2
        "v2f_y": float(3 * sp.sqrt(3) / 2),
        # speed = √(9/4 + 27/4) = √(36/4) = 3
        "v2f_speed": 3.0,
    },
    "acceptable_equations": {
        "v2f_x": [
            "(m1*v1i - m1*v1f*cos(phi)) / m2",
            "m1*(v1i - v1f*cos(phi)) / m2",
        ],
        "v2f_y": [
            "m1*v1f*sin(phi) / m2",
        ],
        "v2f_speed": [
            "sqrt(v2f_x**2 + v2f_y**2)",
        ],
    },
    "symbolic_known": {
        "m1": 2, "m2": 2, "v1i": 6,
        "v1f": float(3 * sp.sqrt(3)), "phi": sp.pi / 6,
    },
    "max_steps": 12,
}

momentum_hard = {
    "domain": "momentum_collisions",
    "difficulty": "hard",
    "problem_statement": (
        "A bullet of mass 50 g is fired horizontally into a wooden block "
        "of mass 950 g suspended from a string (ballistic pendulum). "
        "The bullet embeds in the block, and the block-bullet system "
        "swings to a maximum height of 0.8 m. "
        "Find: (a) the velocity of the block-bullet system just after "
        "impact, (b) the initial velocity of the bullet, "
        "(c) the kinetic energy lost in the collision. "
        "(Use g = 10 m/s².)"
    ),
    "known_variables": {
        "m_bullet": "0.05 kg",
        "m_block": "0.95 kg",
        "h_swing": "0.8 m",
        "g": "10 m/s²",
    },
    "target_variables": ["v_combined", "v_bullet", "KE_lost"],
    "ground_truth": {
        # energy: v = √(2gh) = √16 = 4
        "v_combined": 4.0,
        # momentum: v_bullet = (m_b+M)/m_b × v = 1/0.05 × 4 = 80
        "v_bullet": 80.0,
        # KE_i = 0.5×0.05×6400 = 160, KE_f = 0.5×1×16 = 8, lost = 152
        "KE_lost": 152.0,
    },
    "acceptable_equations": {
        "v_combined": [
            "sqrt(2*g*h_swing)",
        ],
        "v_bullet": [
            "(m_bullet + m_block) * v_combined / m_bullet",
            "(m_bullet + m_block) * sqrt(2*g*h_swing) / m_bullet",
        ],
        "KE_lost": [
            "Rational(1,2)*m_bullet*v_bullet**2 - Rational(1,2)*(m_bullet+m_block)*v_combined**2",
            "m_bullet*v_bullet**2/2 - (m_bullet+m_block)*v_combined**2/2",
            "Rational(1,2)*m_bullet*v_bullet**2 - (m_bullet+m_block)*g*h_swing",
        ],
    },
    "symbolic_known": {
        "m_bullet": sp.Rational(1, 20),
        "m_block": sp.Rational(19, 20),
        "h_swing": sp.Rational(4, 5),
        "g": 10,
    },
    "max_steps": 12,
}


# ═══════════════════════════════════════════════════════════════════
#  DOMAIN 4: GRAVITATION
# ═══════════════════════════════════════════════════════════════════

grav_easy = {
    "domain": "gravitation",
    "difficulty": "easy",
    "problem_statement": (
        "The acceleration due to gravity at Earth's surface is "
        "g₀ = 10 m/s². Earth's radius is R = 6400 km. "
        "A satellite of mass 80 kg is at a height h = R above "
        "the surface (i.e., at distance 2R from Earth's centre). "
        "Find: (a) the gravitational acceleration at that height, "
        "(b) the weight of the satellite at that height."
    ),
    "known_variables": {
        "g_0": "10 m/s²",
        "R_E": "6400 km = 6.4 × 10⁶ m",
        "h": "6400 km = R (height above surface)",
        "m": "80 kg",
    },
    "target_variables": ["g_h", "W_weight"],
    "ground_truth": {
        # g_h = g₀ R²/(R+h)² = g₀ R²/(2R)² = g₀/4 = 2.5
        "g_h": 2.5,
        # W = m × g_h = 80 × 2.5 = 200 N
        "W_weight": 200.0,
    },
    "acceptable_equations": {
        "g_h": [
            "g_0 * R_E**2 / (R_E + h)**2",
            "g_0 / 4",
            "g_0 * R_E**2 / (2*R_E)**2",
        ],
        "W_weight": [
            "m * g_h",
            "m * g_0 * R_E**2 / (R_E + h)**2",
        ],
    },
    "symbolic_known": {
        "g_0": 10, "R_E": 6400000, "h": 6400000, "m": 80,
    },
    "max_steps": 8,
}

grav_medium = {
    "domain": "gravitation",
    "difficulty": "medium",
    "problem_statement": (
        "A satellite orbits Earth in a circular orbit just above the "
        "surface (low orbit approximation, orbital radius ≈ R). "
        "Given: surface gravity g₀ = 10 m/s², "
        "Earth's radius R = 6400 km = 6.4 × 10⁶ m. "
        "Find: (a) the orbital speed, "
        "(b) the orbital period."
    ),
    "known_variables": {
        "g_0": "10 m/s²",
        "R_E": "6.4 × 10⁶ m",
    },
    "target_variables": ["v_orb", "T_period"],
    "ground_truth": {
        "v_orb": 8000.0,
        "T_period": float(1600 * sp.pi),
    },
    "acceptable_equations": {
        "v_orb": [
            "sqrt(g_0 * R_E)",
            "sqrt(G_const * M / R_E)",
        ],
        "T_period": [
            "2*pi*R_E / v_orb",
            "2*pi*R_E / sqrt(g_0*R_E)",
            "2*pi*sqrt(R_E / g_0)",
        ],
    },
    "symbolic_known": {
        "g_0": 10, "R_E": sp.Rational(32000000, 5),  # 6.4e6 exact
    },
    "max_steps": 10,
}

grav_hard = {
    "domain": "gravitation",
    "difficulty": "hard",
    "problem_statement": (
        "A probe of mass 500 kg is on the surface of a planet with "
        "radius R = 6400 km = 6.4 × 10⁶ m and surface gravity "
        "g₀ = 10 m/s². "
        "Find: (a) the escape velocity from the surface, "
        "(b) the orbital speed in a circular orbit at height h = R "
        "above the surface (i.e., at radius 2R from centre), "
        "(c) the total energy required to move the probe from the "
        "surface to that circular orbit. "
        "(Hint: total orbital energy = −GMm/(2r).)"
    ),
    "known_variables": {
        "m": "500 kg",
        "R_E": "6.4 × 10⁶ m",
        "g_0": "10 m/s²",
        "h": "R (so orbital radius r = 2R)",
    },
    "target_variables": ["v_esc", "v_orbit", "delta_E"],
    "ground_truth": {
        "v_esc": float(8000 * sp.sqrt(2)),
        "v_orbit": float(4000 * sp.sqrt(2)),
        "delta_E": 2.4e10,
    },
    "acceptable_equations": {
        "v_esc": [
            "sqrt(2*g_0*R)"
            "sqrt(2*g_0*R_E)",
            "sqrt(2*G_const*M/R_E)",
        ],
        "v_orbit": [
            "sqrt(g_0*R_E/2)",
            "sqrt(g_0*R_E**2 / (2*R_E))",
            "sqrt(G_const*M/(2*R_E))",
        ],
        "delta_E": [
            "g_0*R_E*m - g_0*R_E*m/4",
            "3*g_0*R_E*m/4",
            "Rational(3,4)*g_0*R_E*m",
        ],
    },
    "symbolic_known": {
        "g_0": 10,
        "R_E": sp.Rational(32000000, 5), 
        "m": 500,
    },
    "max_steps": 12,
}


#  TASK REGISTRY

TASKS = {
    # Kinematics (1D + 2D)
    "kin_easy":         kin_easy,
    "kin_medium":       kin_medium,
    "kin_hard":         kin_hard,
    # Newtonian Mechanics + Rotational
    "newton_easy":      newton_easy,
    "newton_medium":    newton_medium,
    "newton_hard":      newton_hard,
    # Momentum & Collisions
    "momentum_easy":    momentum_easy,
    "momentum_medium":  momentum_medium,
    "momentum_hard":    momentum_hard,
    # Gravitation
    "grav_easy":        grav_easy,
    "grav_medium":      grav_medium,
    "grav_hard":        grav_hard,
}

TASK_IDS = list(TASKS.keys())
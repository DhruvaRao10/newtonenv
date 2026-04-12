"""
Physics problem bank: 4 subdomains × 3 difficulties = 12 tasks.

Subdomains:
  1. Kinematics 1D+2D
  2. Newtonian Mechanics (FBD problems) + Rotational
  3. Momentum & Collisions
  4. Gravitation

Each task has:
  - problem_statement (text)
  - known_variables (display dict with units)
  - target_variables (list of variable names to solve)
  - ground_truth (dict of variable → numeric value)
  - acceptable_equations (dict of variable → list of SymPy-parseable law forms)
  - symbolic_known (dict of variable → numeric value for substitution)
  - max_steps (int)
"""
import sympy as sp


#  DOMAIN 1: KINEMATICS 1-D

kin1d_easy = {
    "domain": "kinematics_1d",
    "difficulty": "easy",
    "problem_statement": (
        "A car starts from rest and accelerates uniformly at 3 m/s² "
        "for 8 seconds. Find: (a) the final velocity, (b) the distance "
        "travelled. (Use standard kinematic equations.)"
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

kin1d_medium = {
    "domain": "kinematics_1d",
    "difficulty": "medium",
    "problem_statement": (
        "A car starts from rest and accelerates uniformly at 4 m/s² for "
        "5 seconds, then the driver applies brakes and decelerates "
        "uniformly at 2 m/s² until the car stops. "
        "Find: (a) the maximum velocity reached, "
        "(b) the time taken to stop after braking begins, "
        "(c) the total distance covered from start to stop."
    ),
    "known_variables": {
        "u": "0 m/s",
        "a1": "4 m/s²",
        "t1": "5 s",
        "a2": "2 m/s² (deceleration magnitude)",
    },
    "target_variables": ["v_max", "t_stop", "s_total"],
    "ground_truth": {
        # v_max = 0 + 4*5 = 20 m/s
        "v_max": 20.0,
        # t_stop = v_max / a2 = 20/2 = 10 s
        "t_stop": 10.0,
        # s1 = 0.5*4*25 = 50 m, s2 = 20*10 - 0.5*2*100 = 100 m
        # s_total = 150 m
        "s_total": 150.0,
    },
    "acceptable_equations": {
        "v_max": [
            "u + a1*t1",
            "a1*t1",
        ],
        "t_stop": [
            "v_max / a2",
            "a1*t1 / a2",
        ],
        "s_total": [
            "u*t1 + a1*t1**2/2 + v_max*t_stop - a2*t_stop**2/2",
            "a1*t1**2/2 + v_max**2/(2*a2)",
            "Rational(1,2)*a1*t1**2 + v_max**2/(2*a2)",
        ],
    },
    "symbolic_known": {"u": 0, "a1": 4, "t1": 5, "a2": 2},
    "max_steps": 10,
}

kin1d_hard = {
    "domain": "kinematics_1d",
    "difficulty": "hard",
    "problem_statement": (
        "Car A starts from rest and accelerates uniformly at 2 m/s². "
        "Car B is 50 m ahead of A at the same instant, moving at a "
        "constant velocity of 5 m/s in the same direction. "
        "Find: (a) the time at which A catches B, "
        "(b) the position of A (from A's starting point) when it catches B, "
        "(c) A's velocity at the moment it catches B."
    ),
    "known_variables": {
        "a": "2 m/s² (car A)",
        "u": "0 m/s (car A initial velocity)",
        "d_gap": "50 m",
        "v_B0": "5 m/s (car B constant velocity)",
    },
    "target_variables": ["t_meet", "s_meet", "v_f"],
    "ground_truth": {
        "t_meet": 10.0,
        "s_meet": 100.0,
        "v_f": 20.0,
    },
    "acceptable_equations": {
        "t_meet": [
            "(v_B0 + sqrt(v_B0**2 + 2*a*d_gap)) / a",
        ],
        "s_meet": [
            "a*t_meet**2/2",
            "Rational(1,2)*a*t_meet**2",
            "u*t_meet + a*t_meet**2/2",
        ],
        "v_f": [
            "u + a*t_meet",
            "a*t_meet",
            "sqrt(u**2 + 2*a*s_meet)",
        ],
    },
    "symbolic_known": {"a": 2, "u": 0, "d_gap": 50, "v_B0": 5},
    "max_steps": 12,
}


#  DOMAIN 2: KINEMATICS 2-D 

kin2d_easy = {
    "domain": "kinematics_2d",
    "difficulty": "easy",
    "problem_statement": (
        "A ball is launched from ground level at 45° with an initial "
        "speed of 20 m/s. Ignoring air resistance (g = 10 m/s²), find: "
        "(a) the maximum height, (b) the horizontal range."
    ),
    "known_variables": {
        "v0": "20 m/s",
        "theta": "45°",
        "g": "10 m/s²",
    },
    "target_variables": ["h_max", "R_range"],
    "ground_truth": {
        # h = v0² sin²45 / (2g) = 400*0.5/20 = 10 m
        "h_max": 10.0,
        # R = v0² sin(90°) / g = 400/10 = 40 m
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
    "max_steps": 8,
}

kin2d_medium = {
    "domain": "kinematics_2d",
    "difficulty": "medium",
    "problem_statement": (
        "A ball is launched at 30° above the horizontal with an initial "
        "speed of 30 m/s from the edge of a cliff 20 m above the ground. "
        "Find: (a) the total time of flight until it hits the ground, "
        "(b) the horizontal distance from the base of the cliff where it "
        "lands. (Use g = 10 m/s².)"
    ),
    "known_variables": {
        "v0": "30 m/s",
        "theta": "30°",
        "H": "20 m (cliff height)",
        "g": "10 m/s²",
    },
    "target_variables": ["t_flight", "x_land"],
    "ground_truth": {
     
        "x_land": float(60 * sp.sqrt(3)),
    },
    "acceptable_equations": {
        "t_flight": [
            "( v0*sin(theta) + sqrt( (v0*sin(theta))**2 + 2*g*H ) ) / g",
            "( v0y + sqrt(v0y**2 + 2*g*H) ) / g",
        ],
        "x_land": [
            "v0*cos(theta)*t_flight",
            "v0x * t_flight",
        ],
    },
    "symbolic_known": {"v0": 30, "theta": sp.pi / 6, "H": 20, "g": 10},
    "max_steps": 10,
}

kin2d_hard = {
    "domain": "kinematics_2d",
    "difficulty": "hard",
    "problem_statement": (
        "A ball is projected from the top of a tower of height 80 m at "
        "30° above the horizontal with a speed of 40 m/s. "
        "Find: (a) the maximum height above the ground, "
        "(b) the total time of flight, "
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
        "h_max": 100.0,
        "t_flight": float(2 + 2 * sp.sqrt(5)),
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
            "sqrt(v0x**2 + (v0y**2 + 2*g*H))",
        ],
    },
    "symbolic_known": {"v0": 40, "theta": sp.pi / 6, "H": 80, "g": 10},
    "max_steps": 12,
}



#  DOMAIN 3: MOMENTUM & COLLISIONS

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
        "v_combined": 4.0,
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
            "Rational(1,2) * m1*m2 * v1i**2 / (m1 + m2)",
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
        "v2f_x": 1.5,
        "v2f_y": float(3 * sp.sqrt(3) / 2),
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
        "v_combined": 4.0,
        "v_bullet": 80.0,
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


#  DOMAIN 4: ROTATIONAL MECHANICS + NEWTONIAN (FBD)

rotation_easy = {
    "domain": "rotational_newtonian",
    "difficulty": "easy",
    "problem_statement": (
        "A uniform solid disk of mass 5 kg and radius 0.4 m is free to "
        "rotate about its central axis. A tangential force of 10 N is "
        "applied at the rim. Starting from rest, find: "
        "(a) the angular acceleration, "
        "(b) the angular velocity after 4 seconds."
    ),
    "known_variables": {
        "M": "5 kg",
        "R": "0.4 m",
        "F": "10 N (tangential, at rim)",
        "t": "4 s",
        "omega_0": "0 rad/s",
    },
    "target_variables": ["alpha_rot", "omega_f"],
    "ground_truth": {
        "alpha_rot": 10.0,
        "omega_f": 40.0,
    },
    "acceptable_equations": {
        "alpha_rot": [
            "F*R / (M*R**2/2)",
            "F*R / (Rational(1,2)*M*R**2)",
            "tau / I",
            "2*F / (M*R)",
        ],
        "omega_f": [
            "omega_0 + alpha_rot*t",
            "alpha_rot * t",
        ],
    },
    "symbolic_known": {
        "M": 5, "R": sp.Rational(2, 5), "F": 10, "t": 4, "omega_0": 0,
    },
    "max_steps": 8,
}

rotation_medium = {
    "domain": "rotational_newtonian",
    "difficulty": "medium",
    "problem_statement": (
        "A solid sphere of mass 3 kg and radius 0.2 m rolls without "
        "slipping down an incline of angle 30°. "
        "Find: (a) the linear acceleration of the centre of mass, "
        "(b) the friction force acting on the sphere, "
        "(c) the minimum coefficient of static friction required. "
        "(Use g = 10 m/s².)"
    ),
    "known_variables": {
        "m": "3 kg",
        "R": "0.2 m",
        "theta": "30°",
        "g": "10 m/s²",
        "I_cm": "2mR²/5 (solid sphere)",
    },
    "target_variables": ["a_cm", "f_friction", "mu_s"],
    "ground_truth": {
        "a_cm": float(sp.Rational(25, 7)),
        "f_friction": float(sp.Rational(30, 7)),
        "mu_s": float(2 * sp.sqrt(3) / 21),
    },
    "acceptable_equations": {
        "a_cm": [
            "g*sin(theta) / (1 + Rational(2,5))",
            "5*g*sin(theta) / 7",
            "g*sin(theta) / (1 + I_cm/(m*R**2))",
        ],
        "f_friction": [
            "2*m*a_cm / 5",
            "m*g*sin(theta) - m*a_cm",
            "I_cm * a_cm / R**2",
            "2*m*g*sin(theta) / 7",
        ],
        "mu_s": [
            "f_friction / (m*g*cos(theta))",
            "2*tan(theta) / 7",
        ],
    },
    "symbolic_known": {
        "m": 3, "R": sp.Rational(1, 5), "theta": sp.pi / 6, "g": 10,
    },
    "max_steps": 12,
}

rotation_hard = {
    "domain": "rotational_newtonian",
    "difficulty": "hard",
    "problem_statement": (
        "An Atwood machine consists of masses m1 = 8 kg and m2 = 5 kg "
        "connected by a massless inextensible string over a solid "
        "cylindrical pulley of mass M = 4 kg and radius R = 0.2 m. "
        "The string does not slip on the pulley. "
        "Find: (a) the linear acceleration of the system, "
        "(b) the tension T1 in the string on the m1 side, "
        "(c) the tension T2 in the string on the m2 side, "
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
        "a_sys": 2.0,
        # T1 = m1*(g - a) = 8*8 = 64 N
        "T1": 64.0,
        # T2 = m2*(g + a) = 5*12 = 60 N
        "T2": 60.0,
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
            "(T1 - T2) / (M_pulley*R**2/2) * R",
            "(T1 - T2)*2 / (M_pulley*R)",
        ],
    },
    "symbolic_known": {
        "m1": 8, "m2": 5, "M_pulley": 4,
        "R": sp.Rational(1, 5), "g": 10,
    },
    "max_steps": 15,
}


#  TASK REGISTRY

TASKS = {
    # Kinematics 1D
    "kin1d_easy":       kin1d_easy,
    "kin1d_medium":     kin1d_medium,
    "kin1d_hard":       kin1d_hard,
    # Kinematics 2D
    "kin2d_easy":       kin2d_easy,
    "kin2d_medium":     kin2d_medium,
    "kin2d_hard":       kin2d_hard,
    # Momentum & Collisions
    "momentum_easy":    momentum_easy,
    "momentum_medium":  momentum_medium,
    "momentum_hard":    momentum_hard,
    # Rotational + Newtonian
    "rotation_easy":    rotation_easy,
    "rotation_medium":  rotation_medium,
    "rotation_hard":    rotation_hard,
}

TASK_IDS = list(TASKS.keys())

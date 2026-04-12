"""Typed Pydantic models for Physics Verifier Environment."""
from typing import Optional, Dict, List, Any
from pydantic import BaseModel, Field


class PhysicsAction(BaseModel):
    """Action: agent submits a symbolic solution step or final answer."""
    step_type: str = Field(
        ...,
        description="One of: 'equation', 'substitution', 'final_answer'. "
                    "'equation' states a physics law/relation, "
                    "'substitution' plugs in known values, "
                    "'final_answer' gives the numeric/symbolic result."
    )
    variable: str = Field(
        ...,
        description="The variable being solved for, e.g. 'v_f', 'theta', 'a_net'."
    )
    expression: str = Field(
        ...,
        description="SymPy-parseable expression string, e.g. 'u + a*t', '10*sin(pi/6)'."
    )
    explanation: str = Field(
        default="",
        description="Natural language explanation of this step."
    )


class PhysicsObservation(BaseModel):
    """Observation returned to the agent after each step."""
    problem_statement: str = Field(..., description="The physics problem text.")
    task_id: str = Field(..., description="Current task identifier.")
    known_variables: Dict[str, str] = Field( 
        default_factory=dict,
        description="Known quantities as {name: value_with_units}."
    )
    target_variables: List[str] = Field(
        default_factory=list,
        description="Variables the agent must solve for."
    )
    steps_taken: int = Field(default=0)
    max_steps: int = Field(default=15)
    feedback: str = Field(default="", description="Feedback on the last action.")
    step_rewards: List[float] = Field(default_factory=list)
    done: bool = Field(default=False)
    score: float = Field(default=0.0, description="Current cumulative score 0-1.")


class PhysicsState(BaseModel):
    """Internal state of the environment."""
    task_id: str = ""
    episode_id: str = ""
    steps_taken: int = 0
    max_steps: int = 15
    solved_variables: Dict[str, Any] = Field(default_factory=dict)
    target_variables: List[str] = Field(default_factory=list)
    known_variables: Dict[str, str] = Field(default_factory=dict)
    ground_truth: Dict[str, Any] = Field(default_factory=dict)
    step_rewards: List[float] = Field(default_factory=list)
    #
    done: bool = False
    total_score: float = 0.0
    equations_used: List[str] = Field(default_factory=list)
    problem_domain: str = ""

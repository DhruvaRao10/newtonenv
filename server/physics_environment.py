"""Physics Verifier Environment - OpenEnv compatible."""
import uuid
from typing import Optional

try:
    from ..models import PhysicsAction, PhysicsObservation, PhysicsState
    from ..problems import TASKS, TASK_IDS
    from ..grader import grade_step, compute_episode_score
except ImportError:
    from models import PhysicsAction, PhysicsObservation, PhysicsState
    from problems import TASKS, TASK_IDS
    from grader import grade_step, compute_episode_score


class PhysicsVerifierEnvironment:
    """
    An OpenEnv environment that presents physics problems and
    grades agent solutions using symbolic (SymPy) verification.
    """

    def __init__(self):
        self._state = PhysicsState()
        self._task_config = None
        self._current_task_idx = 0

    def reset(self, task_id: Optional[str] = None) -> dict:
        """Reset environment with a specific or next task."""
        if task_id and task_id in TASKS:
            tid = task_id
        else:
            tid = TASK_IDS[self._current_task_idx % len(TASK_IDS)]
            self._current_task_idx += 1

        self._task_config = TASKS[tid]
        self._state = PhysicsState(
            task_id=tid,
            episode_id=str(uuid.uuid4()),
            steps_taken=0,
            max_steps=self._task_config["max_steps"],
            target_variables=list(self._task_config["target_variables"]),
            known_variables=dict(self._task_config["known_variables"]),
            ground_truth=dict(self._task_config["ground_truth"]),
            step_rewards=[],
            done=False,
            total_score=0.0,
            equations_used=[],
            solved_variables={},
            problem_domain=self._task_config["domain"],
        )

        obs = PhysicsObservation(
            problem_statement=self._task_config["problem_statement"],
            task_id=tid,
            known_variables=self._task_config["known_variables"],
            target_variables=self._task_config["target_variables"],
            steps_taken=0,
            max_steps=self._task_config["max_steps"],
            feedback="Environment reset. Solve the problem step by step.",
            step_rewards=[],
            done=False,
            score=0.0,
        )

        return {
            "observation": obs.model_dump(),
            "reward": 0.0,
            "done": False,
            "info": {"task_id": tid, "difficulty": self._task_config["difficulty"]},
        }

    def step(self, action_data: dict) -> dict:
        """Process one solution step from the agent."""
        if self._state.done:
            obs = PhysicsObservation(
                problem_statement=self._task_config["problem_statement"],
                task_id=self._state.task_id,
                known_variables=self._state.known_variables,
                target_variables=self._state.target_variables,
                steps_taken=self._state.steps_taken,
                max_steps=self._state.max_steps,
                feedback="Episode already finished. Call reset().",
                step_rewards=self._state.step_rewards,
                done=True,
                score=self._state.total_score,
            )
            return {
                "observation": obs.model_dump(),
                "reward": 0.0,
                "done": True,
                "info": {},
            }

        # Parse action
        try:
            action = PhysicsAction(**action_data)
        except Exception as e:
            self._state.steps_taken += 1
            self._state.step_rewards.append(-0.05)
            feedback = f"Invalid action format: {e}"
            done = self._state.steps_taken >= self._state.max_steps
            self._state.done = done
            self._state.total_score = compute_episode_score(
                self._state.step_rewards, self._task_config
            )
            obs = PhysicsObservation(
                problem_statement=self._task_config["problem_statement"],
                task_id=self._state.task_id,
                known_variables=self._state.known_variables,
                target_variables=self._state.target_variables,
                steps_taken=self._state.steps_taken,
                max_steps=self._state.max_steps,
                feedback=feedback,
                step_rewards=self._state.step_rewards,
                done=done,
                score=self._state.total_score,
            )
            return {
                "observation": obs.model_dump(),
                "reward": -0.05,
                "done": done,
                "info": {},
            }

        # Grade the step
        reward, feedback = grade_step(
            action.step_type,
            action.variable,
            action.expression,
            self._task_config,
        )

        self._state.steps_taken += 1
        self._state.step_rewards.append(reward)

        if action.step_type == "equation" and reward > 0:
            self._state.equations_used.append(action.expression)

        if action.step_type == "final_answer" and reward > 0:
            self._state.solved_variables[action.variable] = action.expression

        # Check termination
        all_solved = all(
            v in self._state.solved_variables
            for v in self._state.target_variables
        )
        done = all_solved or self._state.steps_taken >= self._state.max_steps
        self._state.done = done
        self._state.total_score = compute_episode_score(
            self._state.step_rewards, self._task_config
        )

        obs = PhysicsObservation(
            problem_statement=self._task_config["problem_statement"],
            task_id=self._state.task_id,
            known_variables=self._state.known_variables,
            target_variables=self._state.target_variables,
            steps_taken=self._state.steps_taken,
            max_steps=self._state.max_steps,
            feedback=feedback,
            step_rewards=self._state.step_rewards,
            done=done,
            score=self._state.total_score,
        )

        return {
            "observation": obs.model_dump(),
            "reward": reward,
            "done": done,
            "info": {
                "solved_variables": list(self._state.solved_variables.keys()),
                "all_solved": all_solved,
            },
        }

    @property
    def state(self) -> dict:
        return self._state.model_dump()

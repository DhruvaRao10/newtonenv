"""FastAPI application for the Physics Verifier Environment."""
from fastapi import FastAPI
from pydantic import BaseModel
from typing import Optional, Dict, Any

try:
    from .physics_environment import PhysicsVerifierEnvironment
except ImportError:
    from physics_environment import PhysicsVerifierEnvironment


app = FastAPI(
    title="Physics Verifier Environment",
    description="An OpenEnv environment for verifying physics problem solutions using symbolic computation (SymPy).",
    version="1.0.0",
)

# Store per-session environments
_sessions: Dict[str, PhysicsVerifierEnvironment] = {}


def _get_env(session_id: str = "default") -> PhysicsVerifierEnvironment:
    if session_id not in _sessions:
        _sessions[session_id] = PhysicsVerifierEnvironment()
    return _sessions[session_id]


class ResetRequest(BaseModel):
    task_id: Optional[str] = None
    session_id: str = "default"


class StepRequest(BaseModel):
    step_type: str
    variable: str
    expression: str
    explanation: str = ""
    session_id: str = "default"


class SessionRequest(BaseModel):
    session_id: str = "default"


@app.get("/health")
def health():
    return {"status": "healthy"}


@app.post("/reset")
def reset(req: ResetRequest = ResetRequest()):
    env = _get_env(req.session_id)
    return env.reset(task_id=req.task_id)


@app.post("/step")
def step(req: StepRequest):
    env = _get_env(req.session_id)
    action_data = {
        "step_type": req.step_type,
        "variable": req.variable,
        "expression": req.expression,
        "explanation": req.explanation,
    }
    return env.step(action_data)


@app.get("/state")
def state(session_id: str = "default"):
    env = _get_env(session_id)
    return env.state


def main():
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=7860)


if __name__ == "__main__":
    main()
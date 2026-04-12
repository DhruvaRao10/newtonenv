---
title: Physics Verifier Env
emoji: ⚛️
colorFrom: blue
colorTo: purple
sdk: docker
app_port: 8000
tags:
  - openenv
pinned: false
---

# Physics Verifier Environment

An OpenEnv environment that grades physics problem solutions using **symbolic verification (SymPy)**.

See the full [README](./README.md) for details on tasks, action/observation spaces, and baseline scores.

## Quick Test

```bash
curl -X POST https://<your-space>.hf.space/reset -H "Content-Type: application/json" -d '{"task_id": "kinematics_1d_easy"}'
```

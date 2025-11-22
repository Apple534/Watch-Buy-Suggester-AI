# crewai.py
"""
Chaining Crew placeholder for local testing.

- Agent: flexible placeholder; provides run()/act() that accept arbitrary kwargs.
- Task: stores extra attributes (context, expected_output, etc.). When called it will attempt
        to pass an input payload to the function/agent if provided.
- Crew: runs tasks sequentially, passing result_i -> result_i+1, and returns detailed outputs.

This implementation is defensive:
- If a func/agent doesn't accept the provided kwargs it will try without them,
  preventing TypeError crashes.
- Task.__call__ accepts an optional input_data that will be forwarded to func/agent.
"""

from typing import List, Any, Callable, Optional
import traceback
import inspect

class Agent:
    """Flexible placeholder Agent class that accepts arbitrary keyword args."""
    def __init__(self, name: str = "", role: str = "", goal: str = "", **kwargs):
        self.name = name
        self.role = role
        self.goal = goal
        for k, v in kwargs.items():
            setattr(self, k, v)

    def run(self, *args, **kwargs):
        """Default run: accept args/kwargs and return a descriptive result (placeholder)."""
        return {
            "agent": getattr(self, "name", "anonymous"),
            "action": "run",
            "args": args,
            "kwargs": kwargs,
            "note": "placeholder Agent.run executed"
        }

    def act(self, *args, **kwargs):
        return self.run(*args, **kwargs)

    def to_dict(self):
        base = {"name": getattr(self, "name", None),
                "role": getattr(self, "role", None),
                "goal": getattr(self, "goal", None)}
        extras = {k: v for k, v in self.__dict__.items() if k not in base}
        base.update(extras)
        return base

    def __repr__(self):
        return f"<Agent name={self.name!r} role={self.role!r}>"


class Task:
    """
    Lightweight Task wrapper.

    - Accepts arbitrary kwargs (context, expected_output, etc.) and stores them as attributes.
    - func: if provided, will be called to produce the task output.
    - If func is not provided, Task will try to call agent.run or agent.act.
    - __call__(input_data=None) will attempt to pass input_data to the function/agent in a robust way.
    """
    def __init__(self,
                 name: str = "",
                 agent: Optional[Any] = None,
                 func: Optional[Callable] = None,
                 args: Optional[List[Any]] = None,
                 kwargs: Optional[dict] = None,
                 description: str = "",
                 **extra_kwargs):
        self.name = name
        self.agent = agent
        self.func = func
        self.args = args or []
        self.kwargs = kwargs or {}
        self.description = description

        # store arbitrary extra kwargs (context, expected_output, backstory, etc.)
        for k, v in extra_kwargs.items():
            setattr(self, k, v)

    def _build_call_kwargs(self):
        call_kwargs = dict(self.kwargs or {})
        for k, v in self.__dict__.items():
            if k in ("name", "agent", "func", "args", "kwargs", "description"):
                continue
            if callable(v):
                continue
            # don't overwrite explicit call kwargs
            if k not in call_kwargs:
                call_kwargs[k] = v
        return call_kwargs

    def _try_call(self, target_callable, *pos_args, **pos_kwargs):
        """
        Try to call the target with provided args/kwargs. If TypeError arises due to unexpected
        kwargs, retry without kwargs. Other exceptions are propagated.
        """
        try:
            return target_callable(*pos_args, **pos_kwargs)
        except TypeError as te:
            # retry without kwargs (positional-only or no-kwargs function)
            try:
                return target_callable(*pos_args)
            except Exception:
                # re-raise original for Crew to catch
                raise te
        except Exception:
            raise

    def __call__(self, input_data: Any = None):
        """
        Execute the task.
        - If self.func provided: try to call func with (input_data, *args, **call_kwargs)
        - Else try agent.run/act similarly.
        - If neither exists, return a placeholder/dict describing the task.
        """
        call_kwargs = self._build_call_kwargs()

        # Build candidate argument lists. We'll try a few patterns (most specific -> fallback)
        # 1) provide input_data as first positional arg plus stored args and kwargs
        # 2) provide no positional input but include input_data in kwargs under common names
        # 3) call without input at all

        def _call_with_fallback(target):
            # Try positional input first
            if input_data is not None:
                try:
                    return self._try_call(target, input_data, *self.args, **call_kwargs)
                except TypeError:
                    # fallback to using input_data inside kwargs as 'input' or 'context' keys
                    pass

                # try passing input as 'input' kwarg
                for key in ("input", "context", "data"):
                    if key not in call_kwargs:
                        try:
                            kw = dict(call_kwargs)
                            kw[key] = input_data
                            return self._try_call(target, *self.args, **kw)
                        except TypeError:
                            continue

            # final fallback: call with stored args/kwargs only
            return self._try_call(target, *self.args, **call_kwargs)

        # prefer explicit func
        if callable(self.func):
            return _call_with_fallback(self.func)

        # fallback to agent
        if self.agent is not None:
            # try run()
            if hasattr(self.agent, "run") and callable(getattr(self.agent, "run")):
                return _call_with_fallback(self.agent.run)
            # try act()
            if hasattr(self.agent, "act") and callable(getattr(self.agent, "act")):
                return _call_with_fallback(self.agent.act)

        # nothing to execute
        extras = {k: v for k, v in self.__dict__.items() if k not in ("name", "agent", "func", "args", "kwargs", "description")}
        return {"task": self.name or "unnamed", "result": None, "note": "no func or runnable agent provided", "extras": extras}

    def to_dict(self):
        extras = {k: v for k, v in self.__dict__.items() if k not in ("func", "agent")}
        return {
            "name": self.name,
            "agent": repr(self.agent) if self.agent is not None else None,
            "args_len": len(self.args),
            "kwargs_keys": list(self.kwargs.keys()),
            "description": self.description,
            "extras": extras
        }

    def __repr__(self):
        return f"<Task name={self.name!r} agent={repr(self.agent)}>"


class Crew:
    """
    Run tasks sequentially, chaining outputs:
      result_1 = task1()
      result_2 = task2(result_1)
      result_3 = task3(result_2)
    Returns a dict with agent info, per-task outputs, and final_result.
    """
    def __init__(self, agents: List[Any] = None, tasks: List[Any] = None):
        self.agents = agents or []
        self.tasks = tasks or []

    def run(self):
        task_results = []
        prev = None
        for idx, t in enumerate(self.tasks, start=1):
            try:
                # If the task is a Task instance or callable that accepts input, call with prev
                if hasattr(t, "__call__"):
                    res = t(prev)
                elif callable(t):
                    # fallback: call without input
                    res = t()
                else:
                    res = t
                task_results.append(res)
                prev = res  # pass to next task
            except Exception as e:
                task_results.append({
                    "task_index": idx,
                    "error": str(e),
                    "traceback": traceback.format_exc()
                })
                # stop chaining on exception to avoid cascading errors
                prev = None
                break

        # format agent info
        try:
            agent_info = [a.to_dict() if hasattr(a, "to_dict") else repr(a) for a in self.agents]
        except Exception:
            agent_info = [repr(a) for a in self.agents]

        return {
            "agents": agent_info,
            "task_results": task_results,
            "final_result": prev
        }

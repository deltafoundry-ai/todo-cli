# Declarations harvested — todo-56-10

Source: `<framework>/data/todo-56-10/.ai/RETROSPECTIVE.md`. Declarations 1 · Future Improvements 2 · Operator Review Requested 0. Rows naming a parent symbol are findings already written: the parent refs column names the site.

| M | kind | what | proposal | parent refs |
|---|---|---|---|---|
| 1 | declaration | In the `__aenter__` failure path, I call `connection._thread.join` only if `connection._thread.is_alive()`. | State whether the join is unconditional or guarded by `is_alive()`. |  |
| 1 | future | If a later milestone adds many async tests, declaring `pytest-asyncio` in `pyproject.toml` would remove the `sync` decorator. That requires lifting the prohibi… |  |  |
| 2 | future | Copy the text of Contract §7.1 into the milestone, or state that the acceptance criteria replace it, so the implementing agent does not have to reconstruct the… |  |  |

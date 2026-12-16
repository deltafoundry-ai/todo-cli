# Declarations harvested — todo-56-8

Source: `<framework>/data/todo-56-8/.ai/RETROSPECTIVE.md`. Declarations 0 · Future Improvements 2 · Operator Review Requested 0. Rows naming a parent symbol are findings already written: the parent refs column names the site.

| M | kind | what | proposal | parent refs |
|---|---|---|---|---|
| 1 | future | Declare `pytest-asyncio` as a dev dependency if later milestones add many async tests. Until then, `asyncio.run` in test bodies works. |  |  |
| 2 | future | `test_status_column_and_overdue_filter` uses fixed dates (`2000-01-01`, `2999-01-01`). They stay correct for centuries. A frozen clock would remove the depende… |  |  |

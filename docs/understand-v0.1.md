# Understand v0.1 - Learn Python Through This Project

Read the code in this order. Each file teaches specific Python concepts inside a real workflow.

1. `src/triage_agent/models.py`
   - Classes and `@dataclass`
   - Type hints such as `str`, `float`, and `list[str]`
   - Default values and `field(default_factory=...)`
   - Properties with `@property`

2. `src/triage_agent/classifier.py`
   - Dictionaries mapping categories to keyword lists
   - Loops and list comprehensions
   - Conditions for priority rules
   - Functions returning a structured result

3. `src/triage_agent/knowledge_base.py`
   - Reading files with `pathlib`
   - Scoring and sorting search results
   - Sets for unique query words

4. `src/triage_agent/draft.py`
   - String formatting with f-strings
   - Handling the case where no guidance is found

5. `src/triage_agent/service.py`
   - Classes that coordinate other modules
   - Raising `ValueError` for invalid decisions
   - Human-in-the-loop workflow design

6. `tests/test_triage.py`
   - Unit tests with `unittest`
   - Testing behaviour instead of implementation details

## Check your understanding

Answer these without looking, then verify in the code:

1. What happens when no category keywords match?
2. Why does the ticket wait at `awaiting_approval` instead of sending the draft?
3. Which two modules will change when the LLM is integrated, and which stay the same?
4. Where is every human decision recorded?
5. How would you add a new ticket category?

## Your first code change

Add a `refund_status` knowledge-base article and one new sample ticket that should retrieve it. Run the tests and evaluation, and explain what changed.

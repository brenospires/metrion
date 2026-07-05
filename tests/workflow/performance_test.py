
import sys
from pathlib import Path
sys.path.append(str(Path(__file__).resolve().parents[2]))

from workflow.routes import get_route
from workflow.state import AgentState
import time

start = time.perf_counter()
query = "assess risk for apple"

state = AgentState(
    user_query=query,
    status="collecting_inputs",
    intent="chat",
    tickers=[],
    company_names=[],
    start_date=None,
    end_date=None
)

status = state["status"]

i = 0
while status != "done":
    state = get_route(user_query=query, state=state)
    status = state["status"]

    i += 1

    if i == 5:
        break

end = time.perf_counter()
print(f"Elapsed time: {(end - start) / 60:.6f} minutes")
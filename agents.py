from crewai import Agent

# 1. Agent to filter watches
data_agent = Agent(
    role="Filter Agent",
    goal="Filter watches under the user's budget.",
    backstory="Specialist in budget filtering.",
    allow_delegation=False
)

# 2. Agent to choose best watches
recommend_agent = Agent(
    role="Recommendation Agent",
    goal="Pick the best value-for-money watches.",
    backstory="Expert at finding top deals.",
    allow_delegation=False
)

# 3. Agent to prepare final summary
summary_agent = Agent(
    role="Summary Agent",
    goal="Give final clean watch suggestions.",
    backstory="Writes simple and clear summaries.",
    allow_delegation=False
)

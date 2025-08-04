import os
from pathlib import Path
from crewai_tools import FileReadTool
from crewai import Agent, Task, Crew

# Tools
requirement_input_tool = FileReadTool(file_path='./input/business_requirements.md')
org_pref_input_tool = FileReadTool(file_path='./input/org_preferences.yaml')

# Prompts
enterprise_prompt = Path('prompts/enterprise_requirement_analyst.txt').read_text()
org_pref_prompt = Path('prompts/org_preference_interpreter.txt').read_text()

# Agents
enterprise_analyst = Agent(
    role="Enterprise Architect Analyst",
    goal="Extract domain-driven, functional, and technical architecture requirements",
    tools=[requirement_input_tool],
    verbose=True,
    backstory=enterprise_prompt
)

org_constraint_analyzer = Agent(
    role="Org Preference Interpreter",
    goal="Interpret how organization-specific architectural constraints shape design decisions",
    tools=[org_pref_input_tool],
    verbose=True,
    backstory=org_pref_prompt
)

# Tasks
requirement_analysis_task = Task(
    description=(
        "Read the business requirements and extract structured architectural insights "
        "in JSON format with the following keys: functionalRequirements, nonFunctionalRequirements, "
        "domains, crossCuttingConcerns, integrations, compliance, scalabilityConcerns, unclearAreas."
    ),
    expected_output="A well-structured JSON output saved to `architecture_requirements.json`",
    agent=enterprise_analyst,
    output_file="./output/architecture_requirements.json"
)

org_preference_task = Task(
    description=(
        "Based on the organizational preferences (e.g., cloud strategy, SSO, security, compute), "
        "generate a Markdown file summarizing constraints and architectural implications."
    ),
    expected_output="A summary of constraints in Markdown saved as `org_constraints.md`",
    agent=org_constraint_analyzer,
    output_file="./output/org_constraints.md",
    context=[requirement_analysis_task]
)

manual_review_task = Task(
    description="Pause here for a manual review of the extracted architecture requirements and org constraints.",
    expected_output="Manual confirmation before proceeding to diagram generation.",
    agent=enterprise_analyst,
    context=[requirement_analysis_task, org_preference_task]
)

# Crew
architecture_crew = Crew(
    agents=[enterprise_analyst, org_constraint_analyzer],
    tasks=[requirement_analysis_task, org_preference_task, manual_review_task],
    verbose=True
)

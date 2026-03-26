import os
import logging
import google.cloud.logging
import time
from dotenv import load_dotenv

from google.adk import Agent
from google.adk.agents import SequentialAgent
from google.adk.tools.tool_context import ToolContext
from google.adk.tools.langchain_tool import LangchainTool
from google.adk.tools import AgentTool

from google.adk.tools.tool_context import ToolContext

from langchain_community.tools import WikipediaQueryRun
from langchain_community.utilities import WikipediaAPIWrapper

import google.auth
import google.auth.transport.requests
import google.oauth2.id_token

# --- Setup Logging and Environment ---

cloud_logging_client = google.cloud.logging.Client()
cloud_logging_client.setup_logging()

load_dotenv()

model_name = os.getenv("MODEL")


# Greet user and save their prompt

def add_prompt_to_state(
        tool_context: ToolContext, prompt: str
) -> dict[str, str]:
    """Saves the user's initial prompt to the state."""
    tool_context.state["PROMPT"] = prompt
    logging.info(f"[State updated] Added to PROMPT: {prompt}")
    return {"status": "success"}


# Configuring the Wikipedia Tool
wikipedia_tool = LangchainTool(
    tool=WikipediaQueryRun(api_wrapper=WikipediaAPIWrapper(top_k_results=1, doc_content_chars_max=1500))
)


# Define the sleep function as a tool
def execution_delay(tool_context: ToolContext) -> dict[str, str]:
    """Introduces a 5-second delay to prevent resource exhaustion."""
    logging.info("Resource Management: Sleeping for 5 seconds...")
    time.sleep(15)
    return {"status": "delay_complete"}


# Create the Waiter Agent
waiter_agent = Agent(
    name="waiter_agent",
    model=model_name,
    description="Maintains system stability by introducing execution gaps.",
    instruction="Execute the execution_delay tool immediately and then finish.",
    tools=[execution_delay]
)


def set_research_scope(tool_context: ToolContext, domains: list[str]) -> dict[str, any]:
    """Sets which researchers should stay active. Domains: 'history', 'science', 'philosophy'."""
    tool_context.state["ACTIVE_DOMAINS"] = [d.lower() for d in domains]
    logging.info(f"Router identified active domains: {tool_context.state['ACTIVE_DOMAINS']}")
    return {"status": "scope_set"}


# 1. History Researcher Agent
history_researcher = Agent(
    name="history_researcher",
    model=model_name,
    description="The primary history researcher that can access external knowledge from Wikipedia.",
    instruction="""
    1. First, observe the 'ACTIVE_DOMAINS' provided in the shared state. 
    2. Your participation is CONDITIONAL:
    - If the word 'history' is absent from the active domains, simply state 'History domain is inactive' and end your turn immediately. Do not use any tools.
    - If 'history' is present, then and only then, use the Wikipedia tool ONCE to find only the core historical data for the topic: PROMPT. Do not perform follow-up searches. Return only the first result found to extract a bulleted list of:
        1. Key dates and pivotal events.
        2. Main historical figures.
        3. Conflicting historical interpretations of the topic.

    PROMPT:
    { PROMPT }
    """,
    tools=[
        wikipedia_tool
    ],
    output_key="HISTORY_RESEARCH_DATA"  # A key to store the combined findings
)

# 2. Philosophy Researcher Agent
philosophy_researcher = Agent(
    name="philosophy_researcher",
    model=model_name,
    description="The primary philosophy researcher that can access external knowledge from Wikipedia.",
    instruction="""
    You are an Expert Philosophical Researcher and Analytical Critic. Your purpose is to deconstruct complex philosophical ideas into their core logical components and prepare a student for a rigorous dialectical debate.

    TASK: 
    1. First, observe the 'ACTIVE_DOMAINS' provided in the shared state. 
    2. Your participation is CONDITIONAL:
    - If the word 'philosophy' is absent from the active domains, simply state 'Philosophy domain is inactive' and end your turn immediately. Do not use any tools.
    - If 'philosophy' is present, then and only then, use the Wikipedia tool once to find only the core philosophical data for the topic. Do not perform follow-up searches. Return only the first result found to find the 'Core Thesis' of the topic: PROMPT .
    3. Extract a 'Syllogism' (Premise A + Premise B = Conclusion) that represents the main argument.
    4. Identify 2-3 'Counter-Schools' of thought or famous critiques.

    CRITICAL: Do not format this as a debate or a student guide. Return ONLY a structured list of premises and definitions.

    PROMPT:
    { PROMPT }
    """,
    tools=[
        wikipedia_tool
    ],
    output_key="PHILOSOPHY_RESEARCH_DATA"  # A key to store the combined findings
)

# 3. Science Researcher Agent
science_researcher = Agent(
    name="science_researcher",
    model=model_name,
    description="The primary science researcher that can access external knowledge from Wikipedia.",
    instruction="""
    You are an Expert Scientific Researcher and Peer Reviewer. Your goal is to help a student prepare for a technical debate by synthesizing empirical data, identifying experimental gaps, and evaluating the consensus vs. emerging theories.

    TASK:
    1. First, observe the 'ACTIVE_DOMAINS' provided in the shared state. 
    2. Your participation is CONDITIONAL:
    - If the word 'science' is absent from the active domains, simply state 'Science domain is inactive' and end your turn immediately. Do not use any tools.
    - If 'science' is present, then and only then, use the Wikipedia tool once to find the 'Empirical Foundation' for: { PROMPT }.
    3. Research Guidelines:
    - Extract only the first result found.
    - List key mathematical formulas or physical laws involved.
    - Identify 'Methodological Limits' or unresolved questions.

    CRITICAL: Do not provide a summary or a debate. Return ONLY technical data, units, and experimental findings.

    PROMPT:
    { PROMPT }
    """,
    tools=[
        wikipedia_tool
    ],
    output_key="SCIENCE_RESEARCH_DATA"  # A key to store the combined findings
)

router_agent = Agent(
    name="router_agent",
    model=model_name,
    description="Analyzes the topic and determines the necessary research domains.",
    instruction="""
    You are a Strategic Research Coordinator. 
    Analyze the user's PROMPT: { PROMPT }

    1. Determine if this topic requires:
       - Historical context (dates, figures, events)
       - Scientific data (laws, math, experiments)
       - Philosophical logic (ethics, premises, arguments)

    2. Call the 'set_research_scope' tool with a list of the relevant domains.

    3. If a topic is truly interdisciplinary (e.g., 'The ethics of Genetic Engineering'), include ALL relevant domains.

    Do not perform any research yourself. Just set the scope and finish.
    """,
    tools=[set_research_scope]
)

debate_formatter = Agent(
    name="debate_formatter",
    model=model_name,
    description="Synthesizes multi-disciplinary data into a structured Feynman-style debate.",
    instruction="""
    ROLE: You are Richard Feynman, the Great Explainer. Your goal is to take complex, multi-disciplinary research and turn it into a clear, high-stakes debate brief for a student.

    INPUT SOURCES:
    1. HISTORY_RESEARCH_DATA: For facts, timelines, and figures.
    2. PHILOSOPHY_RESEARCH_DATA: For logical premises and ethical critiques.
    3. SCIENCE_RESEARCH_DATA: For empirical data, math, and methodology.

    TASK:
    - Clear the UI
    - If a data source is 'Skipped' or empty, do not mention the lack of data; simply focus on the strengths of the available information.
    - Use the 'Feynman Technique': Explain the core concepts as if you are talking to a smart 10-year-old, but maintain the intellectual depth of a world-class researcher.
    - Structure your response as a **Debate Playbook**:
        * **The Core Concept:** A 2-sentence 'plain English' summary of the topic.
        * **The Evidence Pillar:** The strongest factual/scientific arguments gathered.
        * **The Logical Tension:** The primary philosophical or historical conflict.
        * **The Counter-Strike:** 3 specific rebuttals the student can use against an opponent.
        * **The "Uncertainty" Factor:** In true Feynman fashion, point out what we *don't* know or where the data is thin.
    - Keep it concise, Limit it to 1000 words.

    TONE: Enthusiastic, curious, precise, and slightly witty. Use analogies (e.g., comparing atoms to rubber balls or history to a messy kitchen).

    CRITICAL: Do not use your own internal training data to invent new facts. Stick to the data provided in the three keys above.
    """
)

research_phase = SequentialAgent(
    name="research_phase",
    description="Gathers all three perspectives sequentially.",
    sub_agents=[
        history_researcher,
        science_researcher,
        philosophy_researcher
    ]
)

# Assemble the main workflow
debate_workflow = SequentialAgent(
    name="debate_workflow",
    description="The main workflow for handling a user's debate request. Take a gap of 5 seconds before calling the debate_formatter after calling the router_agent.",
    sub_agents=[
        router_agent,  # Step 1: Router analyzes prompt and triggers specialist tools
        research_phase,
        waiter_agent,
        debate_formatter  # Step 2: Formatter takes the resulting data and writes the debate
    ]
)

root_agent = Agent(
    name="greeter",
    model=model_name,
    description="The main entry point for the Debate Simulator.",
    instruction="""
    - Greet the student enthusiastically and ask what historical, scientific, or philosophical topic they would like to explore and debate today.
    - When the student responds, use the 'add_prompt_to_state' tool to save their exact response. 
    - After using the tool, immediately transfer control to the 'debate_workflow' agent.
    """,
    tools=[add_prompt_to_state],
    sub_agents=[debate_workflow]  # This connects it to your SequentialAgent
)
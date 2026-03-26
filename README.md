# AI Debate Playbook Generator

This project is an AI-powered agent designed to create comprehensive **Debate Playbooks** for students. Harnessing the power of the **Google Agent Development Kit (ADK)** and **LangChain**, it acts as a research assistant and debate coach, synthesizing information from History, Philosophy, and Science to prepare students for rigorous dialectical debates.

## 🚀 Overview

The system employs a multi-agent architecture where specialized researchers gather data, and a "Feynman-style" formatter synthesizes the information into an engaging, clear, and high-stakes debate brief.

### Key Features

*   **Intelligent Domain Routing**: Analyzes user topics to determine if they require Historical, Philosophical, or Scientific research (or a mix).
*   **Specialized Research Agents**:
    *   **History Researcher**: Gathers key dates, events, and conflicting interpretations.
    *   **Philosophy Researcher**: Extracts core theses, syllogisms, and counter-schools of thought.
    *   **Science Researcher**: Finds empirical foundations, formulas, and methodological limits.
*   **External Knowledge Access**: Utilizes **Wikipedia** (via LangChain) for real-time fact-retrieval.
*   **Feynman-Style Synthesis**: The final output is formatted by a "Debate Formatter" agent that explains complex concepts simply (like Richard Feynman) while maintaining intellectual depth.
*   **Google ADK Integration**: Built using the robust Google Agent Development Kit for state management and agent orchestration.

## 🛠️ Architecture

The project is structured around a `SequentialAgent` workflow:

1.  **Greeter Agent**: Welcomes the user and captures the debate topic.
2.  **Router Agent**: Determines the scope of research (History, Science, Philosophy).
3.  **Research Phase**:
    *   Executes relevant specialist agents based on the scope.
    *   Each agent fetches data using the Wikipedia tool.
4.  **Waiter Agent**: Manages resource pacing.
5.  **Debate Formatter**: Compiles gathered data into a structured playbook:
    *   *The Core Concept*
    *   *The Evidence Pillar*
    *   *The Logical Tension*
    *   *The Counter-Strike*
    *   *The "Uncertainty" Factor*

## 📦 Installation

1.  **Clone the repository:**
    ```bash
    git clone <repository-url>
    cd <project-directory>
    ```

2.  **Install dependencies:**
    ```bash
    pip install -r requirements.txt
    ```

3.  **Environment Setup:**
    Create a `.env` file in the root directory and specify your model:
    ```env
    MODEL=gemini-1.5-pro-001  # Or your preferred Google Cloud Vertex AI model
    ```

4.  **Google Cloud Authentication:**
    Ensure you have your Google Cloud credentials set up (`application_default_credentials.json`) or are logged in via the gcloud CLI, as the project uses Google Cloud Logging and Vertex AI.

    ```bash
    gcloud auth application-default login
    ```

## 🚀 Usage

To run the agent, you typically execute the Python script where the `root_agent` is defined. Ensure your Google Cloud project is configured correctly for ADK.

*(Note: Adjust the entry point command based on how you specifically invoke the ADK agent in your environment, e.g., via a specific runner script).*

```bash
python agent.py
```

## 📄 License

GOOGLE ADK is licensed under the Apache License 2.0. This project is for educational and research purposes only.


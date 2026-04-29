#!/usr/bin/env python
import sys
import warnings

from datetime import datetime

from crewtools.crew import Crewtools

warnings.filterwarnings("ignore", category=SyntaxWarning, module="pysbd")


def run():
    """
    Run the frontend documentation crew.

    Pass project_path as the first CLI argument, e.g.:
        crewtools run /path/to/my-nextjs-app
    """
    project_path = sys.argv[1] if len(sys.argv) > 1 else "."

    inputs = {
        "project_path": project_path,
        "current_year": str(datetime.now().year),
    }

    try:
        Crewtools().crew().kickoff(inputs=inputs)
    except Exception as e:
        raise Exception(f"An error occurred while running the crew: {e}")


def train():
    project_path = sys.argv[3] if len(sys.argv) > 3 else "."
    inputs = {
        "project_path": project_path,
        "current_year": str(datetime.now().year),
    }
    try:
        Crewtools().crew().train(
            n_iterations=int(sys.argv[1]), filename=sys.argv[2], inputs=inputs
        )
    except Exception as e:
        raise Exception(f"An error occurred while training the crew: {e}")


def replay():
    try:
        Crewtools().crew().replay(task_id=sys.argv[1])
    except Exception as e:
        raise Exception(f"An error occurred while replaying the crew: {e}")


def test():
    project_path = sys.argv[3] if len(sys.argv) > 3 else "."
    inputs = {
        "project_path": project_path,
        "current_year": str(datetime.now().year),
    }
    try:
        Crewtools().crew().test(
            n_iterations=int(sys.argv[1]), eval_llm=sys.argv[2], inputs=inputs
        )
    except Exception as e:
        raise Exception(f"An error occurred while testing the crew: {e}")


def run_with_trigger():
    """Run the crew with a JSON trigger payload."""
    import json

    if len(sys.argv) < 2:
        raise Exception("No trigger payload provided. Please provide JSON payload as argument.")

    try:
        trigger_payload = json.loads(sys.argv[1])
    except json.JSONDecodeError:
        raise Exception("Invalid JSON payload provided as argument")

    inputs = {
        "crewai_trigger_payload": trigger_payload,
        "project_path": trigger_payload.get("project_path", "."),
        "current_year": str(datetime.now().year),
    }

    try:
        result = Crewtools().crew().kickoff(inputs=inputs)
        return result
    except Exception as e:
        raise Exception(f"An error occurred while running the crew with trigger: {e}")

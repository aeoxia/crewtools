from crewai import Agent, Crew, Process, Task
from crewai.project import CrewBase, agent, crew, task
from crewai.agents.agent_builder.base_agent import BaseAgent
from crewai_tools import DirectoryReadTool, FileReadTool, FileWriterTool

from crewtools.llm import get_llm


@CrewBase
class Crewtools():
    """Crewtools crew — frontend documentation"""

    agents: list[BaseAgent]
    tasks: list[Task]

    @agent
    def frontend_analyst(self) -> Agent:
        return Agent(
            config=self.agents_config['frontend_analyst'],  # type: ignore[index]
            llm=get_llm(),
            tools=[DirectoryReadTool(), FileReadTool()],
            verbose=True,
        )

    @agent
    def frontend_doc_writer(self) -> Agent:
        return Agent(
            config=self.agents_config['frontend_doc_writer'],  # type: ignore[index]
            llm=get_llm(),
            tools=[FileWriterTool()],
            verbose=True,
        )

    @task
    def analyze_frontend_task(self) -> Task:
        return Task(
            config=self.tasks_config['analyze_frontend_task'],  # type: ignore[index]
        )

    @task
    def write_frontend_docs_task(self) -> Task:
        return Task(
            config=self.tasks_config['write_frontend_docs_task'],  # type: ignore[index]
        )

    @crew
    def crew(self) -> Crew:
        """Creates the Crewtools frontend documentation crew"""
        return Crew(
            agents=self.agents,
            tasks=self.tasks,
            process=Process.sequential,
            verbose=True,
        )

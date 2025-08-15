from crewai import Agent, Crew, Process, Task
from crewai.project import CrewBase, agent, crew, task
from crewai.agents.agent_builder.base_agent import BaseAgent
from typing import List
from crewai_tools import SerperDevTool
from market_researcher.tools.custom_scrapper import CustomScrapperTool
from market_researcher.tools.vantage_api_metrics import VantageAPIMetricsTool
from dotenv import load_dotenv
import os


load_dotenv(override=True)
os.makedirs('reports', exist_ok=True) 


WebSearchTool = SerperDevTool()
# ScraperTool now emulates a browser with realistic headers for improved access to sites like SEC EDGAR and others that block bots.
ScraperTool = CustomScrapperTool()
VantageTool = VantageAPIMetricsTool()


@CrewBase
class MarketResearcher():
    """MarketResearcher crew"""

    agents: List[BaseAgent]
    tasks: List[Task]

    ## -------------------------------------AGENTS------------------------------------------------- ##
    @agent
    def data_collector(self) -> Agent:
        return Agent(
            config=self.agents_config['data_collector'], 
            tools=[WebSearchTool, VantageTool],
            verbose=True,
        )

    @agent
    def company_analyst(self) -> Agent:
        return Agent(
            config=self.agents_config['company_analyst'], 
            verbose=True
        )
    @agent
    def market_analyst(self) -> Agent:
        return Agent(
            config = self.agents_config['market_analyst'],
            tools=[WebSearchTool, ScraperTool],
            verbose=True
        )
    @agent
    def financial_analyst(self) -> Agent:
        return Agent(
            config = self.agents_config['financial_analyst'],
            verbose=True
        )
    @agent
    def strategic_analyst(self) -> Agent:
        return Agent(
            config = self.agents_config['strategic_analyst'],
            verbose=True
        )
    @agent
    def quality_coordinator(self) -> Agent:
        return Agent(
            config = self.agents_config['quality_coordinator'],
            verbose=True
        )

    # ## -----------------------------------TASKS------------------------------------------------- ##

    @task
    def data_collection_task(self) -> Task:
        return Task(
            config=self.tasks_config['data_collection_task'], # type: ignore[index]
            output_file='reports/data_collection_task.md'
        )   

    @task
    def company_analysis_task(self) -> Task:
        return Task(
            config=self.tasks_config['company_analysis_task'], # type: ignore[index]
            output_file='reports/company_analysis_task.md'
        )

    @task
    def market_analysis_task(self) -> Task:
        return Task(
            config=self.tasks_config['market_analysis_task'], # type: ignore[index]
            output_file='reports/market_analysis_task.md'

        )
    @task
    def financial_analysis_task(self) -> Task:
        return Task(
            config=self.tasks_config['financial_analysis_task'], # type: ignore[index]
            output_file='reports/financial_analysis_task.md'
        )
    @task
    def strategic_synthesis_task(self) -> Task:
        return Task(
            config=self.tasks_config['strategic_synthesis_task'], # type: ignore[index]
            output_file='reports/strategic_synthesis_task.md'
        )
    @task
    def final_report_task(self) -> Task:
        return Task(
            config=self.tasks_config['final_report_task'], # type: ignore[index]
            output_file='reports/final_report.md'
        )


    @crew
    def crew(self) -> Crew:
        """Creates the MarketResearcher crew"""

        return Crew(
            agents=self.agents, # Automatically created by the @agent decorator
            tasks=self.tasks, # Automatically created by the @task decorator
            process=Process.sequential,
            verbose=True,
        )

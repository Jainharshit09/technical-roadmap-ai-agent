# src/digital_integrity_analyst/crew.py
# (Consider renaming this file and the parent folder if needed)

import os
import logging
from crewai import Agent, Crew, Process, Task
from crewai.project import CrewBase, agent, crew, task

# Import the necessary tools based on task descriptions
from crewai_tools import ScrapeWebsiteTool, SerperDevTool

# Import Pydantic for explicit schema (optional but good practice)
from pydantic import BaseModel, Field
from typing import Type

from dotenv import load_dotenv

logger = logging.getLogger(__name__)
logger.propagate = True # Ensure logs go to the handler set up in main.py

load_dotenv()

# Define the expected input schema for the search tool
class SerperSearchInput(BaseModel):
    query: str = Field(description="The search query string.")

# Define the expected input schema for the scrape tool
class ScrapeToolInput(BaseModel):
    website_url: str = Field(description="The URL of the website to scrape.")


@CrewBase
class TechnicalLearningRoadmapCrew(): # Renamed class
    """TechnicalLearningRoadmapCrew"""
    agents_config = 'config/agents.yaml' # Assumes YAML files are in 'config'
    tasks_config = 'config/tasks.yaml'

    def __init__(self):
        """Initialize the crew and instantiate tools."""
        logger.info("Initializing TechnicalLearningRoadmapCrew and tools...")
        # Topic Deconstructer needs scraping according to task description
        self.scrape_tool = ScrapeWebsiteTool(args_schema=ScrapeToolInput)
        # Researchers/Generators need search
        self.search_tool = SerperDevTool(args_schema=SerperSearchInput)
        logger.info("Tools instantiated.")

    # --- Define Agents ---
    @agent
    def topic_deconstructer(self) -> Agent:
        logger.info("Creating topic_deconstructer agent.")
        return Agent(
            config=self.agents_config['topic_deconstructer'],
            tools=[self.scrape_tool], # Assign scrape tool
            verbose=True
        )

    @agent
    def prerequisite_validator(self) -> Agent:
        logger.info("Creating prerequisite_validator agent.")
        return Agent(
            config=self.agents_config['prerequisite_validator'],
            verbose=True
        )

    @agent
    def concepts_researcher(self) -> Agent:
        logger.info("Creating concepts_researcher agent.")
        return Agent(
            config=self.agents_config['concepts_researcher'],
            tools=[self.search_tool], # Assign search tool
            verbose=True
        )

    @agent
    def project_generator(self) -> Agent:
        logger.info("Creating project_generator agent.")
        return Agent(
            config=self.agents_config['project_generator'],
            tools=[self.search_tool], # Assign search tool
            verbose=True
        )

    @agent
    def resource_curator(self) -> Agent:
        logger.info("Creating resource_curator agent.")
        return Agent(
            config=self.agents_config['resource_curator'],
            tools=[self.search_tool], # Assign search tool
            verbose=True
        )

    @agent
    def roadmap_architect_critic(self) -> Agent:
        logger.info("Creating roadmap_architect_critic agent.")
        return Agent(
            config=self.agents_config['roadmap_architect_critic'],
            verbose=True
        )

    # --- Define Tasks ---
    @task
    def deconstruct_topic_task(self) -> Task:
        logger.info("Defining deconstruct_topic_task.")
        return Task(
            config=self.tasks_config['deconstruct_topic_task'],
            agent=self.topic_deconstructer()
        )

    @task
    def validate_prereqs_task(self) -> Task:
        logger.info("Defining validate_prereqs_task.")
        return Task(
            config=self.tasks_config['validate_prereqs_task'],
            agent=self.prerequisite_validator(),
            context=[self.deconstruct_topic_task()]
        )

    # Parallel Tasks
    @task
    def research_concepts_task(self) -> Task:
        logger.info("Defining research_concepts_task.")
        return Task(
            config=self.tasks_config['research_concepts_task'],
            agent=self.concepts_researcher(),
            context=[self.deconstruct_topic_task()],
            async_execution=True
        )

    @task
    def generate_projects_task(self) -> Task:
        logger.info("Defining generate_projects_task.")
        return Task(
            config=self.tasks_config['generate_projects_task'],
            agent=self.project_generator(),
            context=[self.deconstruct_topic_task()],
            async_execution=True
        )

    @task
    def curate_resources_task(self) -> Task:
        logger.info("Defining curate_resources_task.")
        return Task(
            config=self.tasks_config['curate_resources_task'],
            agent=self.resource_curator(),
            context=[self.deconstruct_topic_task()],
            async_execution=True
        )

    # Final Task
    @task
    def compile_roadmap_task(self) -> Task:
        logger.info("Defining compile_roadmap_task.")
        return Task(
            config=self.tasks_config['compile_roadmap_task'],
            agent=self.roadmap_architect_critic(),
            context=[ # Collect results from parallel tasks + prerequisites
                self.validate_prereqs_task(),
                self.research_concepts_task(),
                self.generate_projects_task(),
                self.curate_resources_task()
            ],
            output_file="learning_roadmap.md" # Matches YAML
        )

    # --- Define Crew ---
    @crew
    def crew(self) -> Crew:
        logger.info("Creating the TechnicalLearningRoadmapCrew...")
        return Crew(
            agents=self.agents,
            tasks=self.tasks,
            process=Process.sequential, # Handles async tasks based on context
            verbose=True
        )
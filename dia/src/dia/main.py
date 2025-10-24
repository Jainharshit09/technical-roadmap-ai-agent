#!/usr/bin/env python
# (Consider renaming this file and the parent folder if needed)

import os
import logging
import warnings
from dotenv import load_dotenv

# Import your NEW CrewBase class name
from dia.crew import TechnicalLearningRoadmapCrew

# Import the tool for direct testing
from crewai_tools import SerperDevTool

# --- 1. Set up Root Logger ---
log_file = 'roadmap_crew_run.log' # Changed log file name
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(log_file),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

warnings.filterwarnings("ignore", category=SyntaxWarning, module="pysbd")
warnings.filterwarnings("ignore", category=DeprecationWarning)

# Load environment variables from .env file
load_dotenv()
logger.info("Environment variables loaded.")

# --- Debugging Check for API Keys ---
google_api_key = os.getenv("GEMINI_API_KEY")
serper_api_key = os.getenv("SERPER_API_KEY")

if not google_api_key:
    logger.error("CRITICAL ERROR: GOOGLE_API_KEY not found.")
    raise ValueError("CRITICAL ERROR: GOOGLE_API_KEY not found. Please check your .env file.")
else:
    logger.info("GOOGLE_API_KEY loaded successfully.")

if not serper_api_key:
    logger.error("CRITICAL ERROR: SERPER_API_KEY not found.")
    raise ValueError("CRITICAL ERROR: SERPER_API_KEY not found. Please check your .env file.")
else:
    logger.info("SERPER_API_KEY loaded successfully.")
# --- End of Debugging Check ---

# --- Direct tool testing ---
logger.info("Attempting to test SerperDevTool directly...")
try:
    test_search_tool = SerperDevTool()
    test_result = test_search_tool.run(query="test search")
    if test_result:
      logger.info("SerperDevTool direct test successful.")
    else:
      logger.warning("SerperDevTool direct test ran but returned empty result. Check API key/limits.")
except Exception as tool_error:
    logger.error(f"FAILED to initialize or run SerperDevTool directly: {tool_error}", exc_info=True)
    exit()
# --- End of direct tool test block ---

def run():
    """
    Run the Technical Learning Roadmap crew.
    """
    logger.info("Starting the run() function.")
    # Changed input prompt and variable name
    skill_topic_input = input("Please enter the technical skill or topic for the learning roadmap: ")
    logger.info(f"Received skill/topic: {skill_topic_input}")

    # Changed the input key to match the task's placeholder
    inputs = {'skill_topic': skill_topic_input}
    logger.info(f"Crew inputs prepared: {inputs}")

    try:
        logger.info("Instantiating TechnicalLearningRoadmapCrew...")
        # Use the new Crew class name
        roadmap_crew = TechnicalLearningRoadmapCrew()

        logger.info("Calling crew().kickoff()...")
        crew_result = roadmap_crew.crew().kickoff(inputs=inputs)
        logger.info("Crew kickoff completed.")

        print("\n\n✅ Roadmap Generation Complete!")
        print("----------------------------------------")
        print("Final Learning Roadmap:")
        print("----------------------------------------")
        # Changed output file name
        print(f"Roadmap saved to: learning_roadmap.md")
        logger.info(f"Roadmap saved to learning_roadmap.md. Raw result: {crew_result}")


    except Exception as e:
        logger.error(f"An error occurred during crew execution: {e}", exc_info=True)
        print(f"\n❌ An error occurred while running the crew: {e}")
        # Changed log file name reference
        print(f"Check the '{log_file}' file for more details.")


if __name__ == "__main__":
    run()
from dotenv import load_dotenv
load_dotenv()

from src.crew_setup import architecture_crew # Importing the crew setup from the architecture module

if __name__ == "__main__":
    print("Starting the Architecture Analysis Crew...")
    architecture_crew.kickoff()

import os
import logging
from pathlib import Path
from typing import Dict, Any
from crewai_tools import FileReadTool
from crewai import Agent, Task, Crew

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class ArchitectureAgentSetup:
    """
    Architecture Agent Setup class to handle the creation and configuration
    of AI agents for architecture analysis.
    """
    
    def __init__(self):
        self.base_path = Path(__file__).parent.parent
        self.input_path = self.base_path / "input"
        self.output_path = self.base_path / "output"
        self.prompts_path = self.base_path / "prompts"
        
        # Ensure output directory exists
        self.output_path.mkdir(exist_ok=True)
        
        # Initialize tools and prompts
        self._setup_tools()
        self._load_prompts()
    
    def _setup_tools(self) -> None:
        """Initialize file reading tools with error handling."""
        try:
            business_req_path = self.input_path / "business_requirements.md"
            org_pref_path = self.input_path / "org_preferences.yaml"
            
            if not business_req_path.exists():
                raise FileNotFoundError(f"Business requirements file not found: {business_req_path}")
            if not org_pref_path.exists():
                raise FileNotFoundError(f"Organization preferences file not found: {org_pref_path}")
                
            self.requirement_input_tool = FileReadTool(file_path=str(business_req_path))
            self.org_pref_input_tool = FileReadTool(file_path=str(org_pref_path))
            
            logger.info("File reading tools initialized successfully")
            
        except Exception as e:
            logger.error(f"Error setting up tools: {e}")
            raise
    
    def _load_prompts(self) -> None:
        """Load prompt files with error handling."""
        try:
            enterprise_prompt_path = self.prompts_path / "enterprise_requirement_analyst.txt"
            org_pref_prompt_path = self.prompts_path / "org_preference_interpreter.txt"
            
            if not enterprise_prompt_path.exists():
                raise FileNotFoundError(f"Enterprise prompt file not found: {enterprise_prompt_path}")
            if not org_pref_prompt_path.exists():
                raise FileNotFoundError(f"Org preference prompt file not found: {org_pref_prompt_path}")
                
            self.enterprise_prompt = enterprise_prompt_path.read_text(encoding='utf-8')
            self.org_pref_prompt = org_pref_prompt_path.read_text(encoding='utf-8')
            
            logger.info("Prompt files loaded successfully")
            
        except Exception as e:
            logger.error(f"Error loading prompts: {e}")
            raise

        except Exception as e:
            logger.error(f"Error loading prompts: {e}")
            raise
    
    def create_agents(self) -> Dict[str, Agent]:
        """Create and configure AI agents."""
        try:
            agents = {
                'enterprise_analyst': Agent(
                    role="Enterprise Architect Analyst",
                    goal="Extract domain-driven, functional, and technical architecture requirements from business documents",
                    tools=[self.requirement_input_tool],
                    verbose=True,
                    backstory=self.enterprise_prompt,
                    max_iter=3,  # Limit iterations to avoid infinite loops
                    memory=True  # Enable memory for better context retention
                ),
                
                'org_constraint_analyzer': Agent(
                    role="Organizational Preference Interpreter",
                    goal="Interpret organization-specific architectural constraints and translate them into actionable design decisions",
                    tools=[self.org_pref_input_tool],
                    verbose=True,
                    backstory=self.org_pref_prompt,
                    max_iter=3,
                    memory=True
                )
            }
            
            logger.info("AI agents created successfully")
            return agents
            
        except Exception as e:
            logger.error(f"Error creating agents: {e}")
            raise
    
    def create_tasks(self, agents: Dict[str, Agent]) -> Dict[str, Task]:
        """Create and configure tasks for the agents."""
        try:
            tasks = {
                'requirement_analysis': Task(
                    description=(
                        "Analyze the business requirements document and extract comprehensive architectural insights. "
                        "Structure the output as JSON with the following keys: "
                        "functionalRequirements, nonFunctionalRequirements, domains, crossCuttingConcerns, "
                        "integrations, compliance, scalabilityConcerns, unclearAreas. "
                        "Ensure each section contains detailed, actionable information suitable for enterprise architecture."
                    ),
                    expected_output=(
                        "A comprehensive JSON file containing structured architectural requirements "
                        "with detailed analysis in each category. The file should be well-formatted "
                        "and ready for consumption by other architecture tools."
                    ),
                    agent=agents['enterprise_analyst'],
                    output_file=str(self.output_path / "architecture_requirements.json")
                ),
                
                'org_preference_analysis': Task(
                    description=(
                        "Analyze the organizational preferences and constraints to understand how they impact "
                        "architectural decisions. Consider cloud strategy, security requirements, compliance needs, "
                        "technology preferences, and operational constraints. Generate insights on technology selection, "
                        "deployment strategies, security implications, and architectural patterns that align with "
                        "organizational standards."
                    ),
                    expected_output=(
                        "A comprehensive Markdown document summarizing organizational constraints, "
                        "their architectural implications, recommended technology stack, deployment strategies, "
                        "and any limitations or enablers for the proposed architecture."
                    ),
                    agent=agents['org_constraint_analyzer'],
                    output_file=str(self.output_path / "org_constraints.md"),
                    context=[tasks['requirement_analysis']] if 'requirement_analysis' in locals() else []
                ),
                
                'architecture_synthesis': Task(
                    description=(
                        "Synthesize the business requirements analysis and organizational constraints to create "
                        "a unified architectural recommendation. Identify potential conflicts between requirements "
                        "and constraints, propose resolution strategies, and create an integrated view of the "
                        "recommended architecture approach."
                    ),
                    expected_output=(
                        "A comprehensive architectural synthesis document in Markdown format that combines "
                        "requirements and constraints into cohesive recommendations, including risk assessment "
                        "and implementation roadmap suggestions."
                    ),
                    agent=agents['enterprise_analyst'],
                    output_file=str(self.output_path / "architecture_synthesis.md"),
                    context=[]  # Will be set after all tasks are created
                ),
                
                'manual_review': Task(
                    description=(
                        "Present a summary of all analysis results for manual review. "
                        "Highlight key findings, potential issues, and areas requiring human validation. "
                        "Provide clear next steps and recommendations for proceeding with the architecture design."
                    ),
                    expected_output=(
                        "A structured review summary with key findings, validation points, "
                        "and recommended next steps for the architecture design process."
                    ),
                    agent=agents['enterprise_analyst'],
                    context=[]  # Will be set after all tasks are created
                )
            }
            
            # Set context dependencies after all tasks are created
            tasks['org_preference_analysis'].context = [tasks['requirement_analysis']]
            tasks['architecture_synthesis'].context = [tasks['requirement_analysis'], tasks['org_preference_analysis']]
            tasks['manual_review'].context = list(tasks.values())[:-1]  # All tasks except manual_review itself
            
            logger.info("Tasks created successfully")
            return tasks
            
        except Exception as e:
            logger.error(f"Error creating tasks: {e}")
            raise
    
    def create_crew(self) -> Crew:
        """Create and configure the architecture analysis crew."""
        try:
            agents = self.create_agents()
            tasks = self.create_tasks(agents)
            
            crew = Crew(
                agents=list(agents.values()),
                tasks=list(tasks.values()),
                verbose=True,
                process=None,  # Use default sequential process
                memory=True,   # Enable crew memory
                max_rpm=10     # Rate limiting for API calls
            )
            
            logger.info("Architecture analysis crew created successfully")
            return crew
            
        except Exception as e:
            logger.error(f"Error creating crew: {e}")
            raise
    
    def validate_setup(self) -> bool:
        """Validate that all required files and configurations are in place."""
        try:
            required_files = [
                self.input_path / "business_requirements.md",
                self.input_path / "org_preferences.yaml",
                self.prompts_path / "enterprise_requirement_analyst.txt",
                self.prompts_path / "org_preference_interpreter.txt"
            ]
            
            missing_files = [f for f in required_files if not f.exists()]
            
            if missing_files:
                logger.error(f"Missing required files: {missing_files}")
                return False
            
            # Check if output directory is writable
            test_file = self.output_path / "test_write.tmp"
            try:
                test_file.write_text("test")
                test_file.unlink()
            except Exception:
                logger.error(f"Output directory is not writable: {self.output_path}")
                return False
            
            logger.info("Setup validation completed successfully")
            return True
            
        except Exception as e:
            logger.error(f"Error during setup validation: {e}")
            return False

# Create global instance for backward compatibility
def get_architecture_crew() -> Crew:
    """Factory function to create the architecture crew."""
    setup = ArchitectureAgentSetup()
    
    if not setup.validate_setup():
        raise RuntimeError("Setup validation failed. Please check the logs for details.")
    
    return setup.create_crew()

# Backward compatibility - create the crew instance
try:
    architecture_crew = get_architecture_crew()
except Exception as e:
    logger.error(f"Failed to initialize architecture crew: {e}")
    raise

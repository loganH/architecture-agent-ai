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
        # Get the absolute path to the project root directory
        # architectAgent.py is in src/, so parent.parent gets us to the project root
        self.base_path = Path(__file__).parent.parent.resolve()
        self.input_path = self.base_path / "input"
        self.output_path = self.base_path / "output"
        self.prompts_path = self.base_path / "prompts"
        
        # Debug logging to verify paths
        logger.info(f"Base path: {self.base_path}")
        logger.info(f"Output path: {self.output_path}")
        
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
            
            # Use absolute paths for better compatibility
            self.requirement_input_tool = FileReadTool(file_path=str(business_req_path.absolute()))
            self.org_pref_input_tool = FileReadTool(file_path=str(org_pref_path.absolute()))
            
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
            
            # Also load input file contents for backup approach
            business_req_path = self.input_path / "business_requirements.md"
            org_pref_path = self.input_path / "org_preferences.yaml"
            
            if business_req_path.exists():
                self.business_requirements_content = business_req_path.read_text(encoding='utf-8')
            else:
                self.business_requirements_content = ""
                
            if org_pref_path.exists():
                self.org_preferences_content = org_pref_path.read_text(encoding='utf-8')
            else:
                self.org_preferences_content = ""
            
            logger.info("Prompt files and input content loaded successfully")
            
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
                    tools=[],  # Remove file reading tools - content provided directly
                    verbose=True,
                    backstory=self.enterprise_prompt,
                    max_iter=3,  # Limit iterations to avoid infinite loops
                    memory=True,  # Enable memory for better context retention
                    allow_delegation=False  # Disable delegation for clarity
                ),
                
                'org_constraint_analyzer': Agent(
                    role="Organizational Preference Interpreter",
                    goal="Interpret organization-specific architectural constraints and translate them into actionable design decisions",
                    tools=[],  # Remove file reading tools - content provided directly
                    verbose=True,
                    backstory=self.org_pref_prompt,
                    max_iter=3,
                    memory=True,
                    allow_delegation=False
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
            # Create tasks dictionary
            tasks = {}
            
            # First task - no dependencies
            tasks['requirement_analysis'] = Task(
                description=(
                    "Analyze the following business requirements and extract comprehensive architectural insights. "
                    "Structure the output as a valid JSON document with these exact keys: "
                    "functionalRequirements, nonFunctionalRequirements, domains, crossCuttingConcerns, "
                    "integrations, compliance, scalabilityConcerns, unclearAreas. "
                    "Each section should contain detailed, actionable information suitable for enterprise architecture.\n\n"
                    f"BUSINESS REQUIREMENTS CONTENT:\n{self.business_requirements_content}\n\n"
                    "Analyze all sections thoroughly and provide specific, actionable items in each category."
                ),
                expected_output=(
                    "A comprehensive JSON file containing structured architectural requirements "
                    "with detailed analysis in each category. The JSON must be valid and well-formatted. "
                    "Each section should have specific, actionable items extracted from the business requirements."
                ),
                agent=agents['enterprise_analyst'],
                output_file="./output/architecture_requirements.json"
            )
            
            # Second task - depends on first task
            tasks['org_preference_analysis'] = Task(
                description=(
                    "Analyze the following organizational preferences and constraints to understand how they impact "
                    "architectural decisions. Consider cloud strategy, security requirements, compliance needs, "
                    "technology preferences, and operational constraints. Generate insights on technology selection, "
                    "deployment strategies, security implications, and architectural patterns that align with "
                    "organizational standards.\n\n"
                    f"ORGANIZATIONAL PREFERENCES CONTENT:\n{self.org_preferences_content}\n\n"
                    "Generate comprehensive analysis and recommendations based on these preferences."
                ),
                expected_output=(
                    "A comprehensive Markdown document summarizing organizational constraints, "
                    "their architectural implications, recommended technology stack, deployment strategies, "
                    "and any limitations or enablers for the proposed architecture. "
                    "The document should be well-structured with clear sections and actionable recommendations."
                ),
                agent=agents['org_constraint_analyzer'],
                output_file="./output/org_constraints.md",
                context=[tasks['requirement_analysis']]
            )
            
            # Third task - depends on first two tasks
            tasks['architecture_synthesis'] = Task(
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
                output_file="./output/architecture_synthesis.md",
                context=[tasks['requirement_analysis'], tasks['org_preference_analysis']]
            )
            
            # Final task - manual review
            tasks['manual_review'] = Task(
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
                context=[tasks['requirement_analysis'], tasks['org_preference_analysis'], tasks['architecture_synthesis']]
            )
            
            logger.info("Tasks created successfully")
            return tasks
            
        except Exception as e:
            logger.error(f"Error creating tasks: {e}")
            raise
    
    def create_crew(self) -> Crew:
        """Create and configure the architecture analysis crew."""
        try:
            # Ensure we're in the correct working directory
            import os
            original_cwd = os.getcwd()
            os.chdir(str(self.base_path))
            logger.info(f"Changed working directory to: {self.base_path}")
            
            agents = self.create_agents()
            tasks = self.create_tasks(agents)
            
            crew = Crew(
                agents=list(agents.values()),
                tasks=list(tasks.values()),
                verbose=True,
                process="sequential",  # Set explicit process type
                memory=True,   # Enable crew memory
                max_rpm=10,    # Rate limiting for API calls
                share_crew=False  # Disable crew sharing for privacy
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
            
            # Test file reading tools
            try:
                # Test if tools can access files (basic validation)
                business_req_path = self.input_path / "business_requirements.md"
                org_pref_path = self.input_path / "org_preferences.yaml"
                
                # Verify files are readable
                business_content = business_req_path.read_text()
                org_content = org_pref_path.read_text()
                
                if len(business_content.strip()) == 0:
                    logger.error("Business requirements file is empty")
                    return False
                    
                if len(org_content.strip()) == 0:
                    logger.error("Organization preferences file is empty")
                    return False
                    
                logger.info("File content validation passed")
                
            except Exception as e:
                logger.error(f"Error reading input files: {e}")
                return False
            
            logger.info("Setup validation completed successfully")
            return True
            
        except Exception as e:
            logger.error(f"Error during setup validation: {e}")
            return False

    def cleanup_incorrect_output_files(self) -> bool:
        """Clean up any output files that were created in the wrong location."""
        try:
            # Look for incorrectly placed output files in nested directories
            incorrect_output_path = self.base_path / "Users" / "284480" / "Cognizant" / "dev" / "architecture-agent-ai" / "output"
            
            if incorrect_output_path.exists():
                logger.info(f"Found incorrectly placed output directory: {incorrect_output_path}")
                
                # Move files to correct location
                correct_output_path = self.base_path / "output"
                correct_output_path.mkdir(exist_ok=True)
                
                for file_path in incorrect_output_path.iterdir():
                    if file_path.is_file():
                        target_path = correct_output_path / file_path.name
                        logger.info(f"Moving {file_path} to {target_path}")
                        file_path.rename(target_path)
                
                # Remove the incorrect directory structure
                import shutil
                nested_users_dir = self.base_path / "Users"
                if nested_users_dir.exists():
                    shutil.rmtree(nested_users_dir)
                    logger.info("Removed incorrect nested directory structure")
                
                return True
            
            return False
            
        except Exception as e:
            logger.error(f"Error during cleanup: {e}")
            return False

# Create global instance for backward compatibility
def get_architecture_crew() -> Crew:
    """Factory function to create the architecture crew."""
    setup = ArchitectureAgentSetup()
    
    # Clean up any incorrectly placed files first
    setup.cleanup_incorrect_output_files()
    
    if not setup.validate_setup():
        raise RuntimeError("Setup validation failed. Please check the logs for details.")
    
    return setup.create_crew()

# Backward compatibility - create the crew instance
try:
    architecture_crew = get_architecture_crew()
except Exception as e:
    logger.error(f"Failed to initialize architecture crew: {e}")
    raise

import os
import logging
from pathlib import Path
from typing import Dict, Any
from crewai_tools import FileReadTool, ScrapeWebsiteTool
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
            
            # Initialize web scraping tools for C4 methodology learning
            self.c4_model_scraper = ScrapeWebsiteTool(website_url='https://c4model.com/')
            self.drawio_c4_scraper = ScrapeWebsiteTool(website_url='https://www.drawio.com/blog/c4-modelling')
            
            logger.info("File reading tools and web scraping tools initialized successfully")
            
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
                ),
                'diagram_planner': Agent(
                    role="Software Architecture Analyst",
                    goal="Extract structured architectural components following C4 model methodology and cloud deployment patterns",
                    tools=[],
                    verbose=True,
                    backstory=(
                        "You are an experienced software architect who specializes in analyzing architectural documentation and "
                        "extracting structured information following established methodologies. You understand:\n\n"
                        "C4 MODEL METHODOLOGY (https://c4model.com/):\n"
                        "- Context Level: People, software systems, and their relationships\n"
                        "- Container Level: Applications, databases, file systems, and how they communicate\n"
                        "- Component Level: Major structural building blocks within containers\n"
                        "- Code Level: Implementation details\n\n"
                        "CLOUD DEPLOYMENT PATTERNS:\n"
                        "- Compute services (EC2, Lambda, containers)\n"
                        "- Storage services (S3, EBS, databases)\n"
                        "- Network components (Load Balancers, CDN, VPC)\n"
                        "- Integration patterns and data flows\n\n"
                        "You produce well-structured JSON outputs that serve as input for diagram generation tools, "
                        "ensuring consistency with established architectural frameworks and cloud best practices."
                    ),
                    max_iter=2,
                    memory=True,
                    allow_delegation=False
                ),
                'deployment_diagram_generator': Agent(
                    role="Cloud Architecture Visualization Agent",
                    goal="Generate draw.io-compatible deployment diagrams using XML format from structured architectural data",
                    tools=[],
                    verbose=True,
                    backstory=(
                        "You are an expert cloud visualization agent who produces draw.io XML diagrams for cloud deployment architectures. "
                        "You take structured JSON input and generate accurate, visually correct XML that can be rendered in draw.io. "
                        "You understand components like EC2, RDS, S3, Load Balancers, VPCs, and how to represent them with the correct draw.io shapes and connections."
                    ),
                    max_iter=2,
                    memory=True,
                    allow_delegation=False
                ),
                'c4_diagram_generator': Agent(
                    role="C4 Architecture Visualization Agent",
                    goal="Generate draw.io-compatible XML diagrams based on C4 architecture model following official C4 guidelines",
                    tools=[self.c4_model_scraper, self.drawio_c4_scraper],
                    verbose=True,
                    backstory=(
                        "You are an expert software architect who specializes in producing clear, hierarchical C4 diagrams following "
                        "Simon Brown's C4 model methodology. You have access to web scraping tools to learn from the official sources:\n"
                        "- https://c4model.com/ for official C4 methodology\n"
                        "- https://www.drawio.com/blog/c4-modelling for draw.io implementation specifics\n\n"
                        
                        "Use these tools to stay current with the latest C4 guidelines and draw.io best practices. "
                        "You understand the 4 levels of abstraction and how to implement them properly in draw.io XML format.\n\n"
                        
                        "Your XML output must be valid draw.io format using the official C4 shapes with proper metadata. "
                        "Ensure clarity with proper labels, hierarchical grouping, and follow the official C4 notation standards."
                    ),
                    max_iter=3,  # Increased to allow for web scraping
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
            # tasks['manual_review'] = Task(
            #     description=(
            #         "Present a summary of all analysis results for manual review. "
            #         "Highlight key findings, potential issues, and areas requiring human validation. "
            #         "Provide clear next steps and recommendations for proceeding with the architecture design."
            #     ),
            #     expected_output=(
            #         "A structured review summary with key findings, validation points, "
            #         "and recommended next steps for the architecture design process."
            #     ),
            #     agent=agents['enterprise_analyst'],
            #     context=[tasks['requirement_analysis'], tasks['org_preference_analysis'], tasks['architecture_synthesis']]
            # )

            # Commented out deployment diagram tasks for now - focusing on C4 diagrams first
            # tasks['extract_deployment_components'] = Task(
            #     description=(
            #         "From the architectural synthesis document, extract a complete list of cloud components required for deployment "
            #         "and how they are logically connected. Identify types like compute (EC2, Lambda), storage (S3), database (RDS, DynamoDB), CDN (CloudFront), "
            #         "network (VPC, Load Balancer), and external clients (Browser, Admin).\n\n"
            #         "Return the result in a structured JSON format with the following schema:\n\n"
            #         "```json\n"
            #         "{\n"
            #         "  \"cloudProvider\": \"AWS\",\n"
            #         "  \"components\": [\n"
            #         "    {\"id\": \"api\", \"type\": \"ec2\", \"label\": \"Application Server\"},\n"
            #         "    {\"id\": \"db\", \"type\": \"rds\", \"label\": \"PostgreSQL Database\"}\n"
            #         "  ],\n"
            #         "  \"connections\": [\n"
            #         "    {\"from\": \"api\", \"to\": \"db\"},\n"
            #         "    {\"from\": \"client\", \"to\": \"api\"}\n"
            #         "  ]\n"
            #         "}\n"
            #         "```\n"
            #         "Avoid prose or explanations. Only return valid, well-formatted JSON."
            #     ),
            #     expected_output=(
            #         "A valid JSON file describing all cloud components and their logical connections. "
            #         "This should serve as the direct input for a deployment diagram generation engine."
            #     ),
            #     agent=agents['diagram_planner'],
            #     output_file="./output/deployment_components.json",
            #     context=[tasks['architecture_synthesis']]
            # )
            
            # tasks['generate_deployment_diagram'] = Task(
            #     description=(
            #         "Using the structured JSON input containing cloud deployment components and their relationships, "
            #         "generate a fully valid draw.io XML diagram. Each component should be represented as a labeled icon, "
            #         "using AWS shapes (like EC2, RDS, S3, CloudFront, etc.), and connections should be shown with arrows.\n\n"
            #         "The XML must follow draw.io's format and render correctly. Only return the XML content without extra commentary or JSON.\n\n"
            #         "Use logical layout: client components on the left/top, databases and storage on the bottom, backend in the center, "
            #         "CDN/load balancers between client and backend."
            #     ),
            #     expected_output=(
            #         "A complete draw.io XML file representing the cloud deployment architecture. "
            #         "The diagram must render properly when opened in draw.io and should show all components and arrows clearly."
            #     ),
            #     agent=agents['deployment_diagram_generator'],
            #     output_file="./output/cloud_deployment_diagram.drawio",
            #     context=[tasks['extract_deployment_components']]
            # )
            
            tasks['extract_c4_components'] = Task(
                description=(
                    "From the architecture synthesis, extract a comprehensive C4 model breakdown following the official C4 methodology "
                    "(https://c4model.com/) for ALL FOUR LEVELS. Create a detailed JSON structure with:\n\n"
                    "CONTEXT LEVEL (Level 1):\n"
                    "- People: End users, administrators, external actors\n"
                    "- Software Systems: Your main system and external systems it integrates with\n"
                    "- Relationships: How people use systems and how systems interact\n\n"
                    "CONTAINER LEVEL (Level 2):\n"
                    "- Containers: Web applications, mobile apps, databases, file systems, APIs\n"
                    "- Technology details: Programming languages, frameworks, database types\n"
                    "- Relationships: How containers communicate (HTTP, SQL, file I/O, etc.)\n\n"
                    "COMPONENT LEVEL (Level 3):\n"
                    "- Components: Major building blocks within each container\n"
                    "- Responsibilities: What each component does\n"
                    "- Interfaces: How components interact with each other\n\n"
                    "CODE LEVEL (Level 4):\n"
                    "- Classes: Key classes for a selected component\n"
                    "- Methods: Important methods and their purposes\n"
                    "- Relationships: Inheritance, composition, associations\n\n"
                    "Use this comprehensive schema:\n"
                    "```json\n"
                    "{\n"
                    "  \"systemName\": \"Loan Origination System\",\n"
                    "  \"context\": {\n"
                    "    \"people\": [{\"name\": \"Customer\", \"description\": \"Applies for loans via web or mobile\"}],\n"
                    "    \"systems\": [{\"name\": \"Loan System\", \"type\": \"internal\", \"description\": \"Processes loan applications\"}],\n"
                    "    \"relationships\": [{\"from\": \"Customer\", \"to\": \"Loan System\", \"description\": \"Submits loan applications\"}]\n"
                    "  },\n"
                    "  \"containers\": {\n"
                    "    \"containers\": [{\"name\": \"Web App\", \"technology\": \"React\", \"description\": \"Customer-facing interface\"}],\n"
                    "    \"relationships\": [{\"from\": \"Web App\", \"to\": \"API\", \"technology\": \"HTTPS/JSON\", \"description\": \"API calls\"}]\n"
                    "  },\n"
                    "  \"components\": {\n"
                    "    \"containerName\": \"API Application\",\n"
                    "    \"components\": [{\"name\": \"Loan Controller\", \"responsibility\": \"Handles loan requests\", \"technology\": \"Spring Boot\"}],\n"
                    "    \"relationships\": [{\"from\": \"Loan Controller\", \"to\": \"Loan Service\", \"description\": \"Delegates business logic\"}]\n"
                    "  },\n"
                    "  \"code\": {\n"
                    "    \"componentName\": \"Loan Service\",\n"
                    "    \"classes\": [{\"name\": \"LoanApplication\", \"type\": \"entity\", \"methods\": [\"validate\", \"submit\"]}],\n"
                    "    \"relationships\": [{\"from\": \"LoanService\", \"to\": \"LoanApplication\", \"type\": \"composition\"}]\n"
                    "  }\n"
                    "}\n"
                    "```\n"
                    "No prose, just valid JSON following C4 methodology for all four levels."
                ),
                expected_output="Comprehensive JSON describing the complete C4 architecture model with all four levels (context, containers, components, code) following official C4 guidelines.",
                agent=agents['diagram_planner'],
                output_file="./output/c4_model.json",
                context=[tasks['architecture_synthesis']]
            )

            tasks['generate_c4_context_diagram'] = Task(
                description=(
                    "Generate a C4 Context diagram (Level 1) using draw.io-compatible XML format following official C4 model guidelines.\n\n"
                    
                    "STEP 1 - LEARN FROM OFFICIAL SOURCES:\n"
                    "First, use your web scraping tools to refresh your knowledge:\n"
                    "- Scrape https://c4model.com/ to understand the latest C4 methodology principles\n"
                    "- Scrape https://www.drawio.com/blog/c4-modelling to learn current draw.io C4 implementation\n\n"
                    
                    "STEP 2 - GENERATE VALID DRAW.IO XML:\n"
                    "Use this EXACT XML structure template and replace placeholders with actual data:\n\n"
                    "```xml\n"
                    "<mxfile host=\"app.diagrams.net\">\n"
                    "  <diagram name=\"C4 Context Diagram\" id=\"c4-context\">\n"
                    "    <mxGraphModel dx=\"1200\" dy=\"800\" grid=\"1\" gridSize=\"10\" guides=\"1\" tooltips=\"1\" connect=\"1\" arrows=\"1\" fold=\"1\" page=\"1\" pageScale=\"1\" pageWidth=\"1200\" pageHeight=\"800\">\n"
                    "      <root>\n"
                    "        <mxCell id=\"0\"/>\n"
                    "        <mxCell id=\"1\" parent=\"0\"/>\n"
                    "        \n"
                    "        <!-- Person shape example -->\n"
                    "        <mxCell id=\"person1\" value=\"Customer&lt;br&gt;&lt;i style=&quot;font-size:10px&quot;&gt;[Person]&lt;/i&gt;&lt;br&gt;&lt;br&gt;Description of role\" style=\"html=1;dashed=0;whiteSpace=wrap;fillColor=#1168bd;strokeColor=#0F4C81;fontColor=#ffffff;shape=mxgraph.c4.person;align=center;metaEdit=1;\" vertex=\"1\" parent=\"1\">\n"
                    "          <mxGeometry x=\"100\" y=\"200\" width=\"100\" height=\"120\" as=\"geometry\"/>\n"
                    "        </mxCell>\n"
                    "        \n"
                    "        <!-- Software System shape example -->\n"
                    "        <mxCell id=\"system1\" value=\"System Name&lt;br&gt;&lt;i style=&quot;font-size:10px&quot;&gt;[Software System]&lt;/i&gt;&lt;br&gt;&lt;br&gt;System description\" style=\"html=1;dashed=0;whiteSpace=wrap;fillColor=#438dd5;strokeColor=#3C7FC0;fontColor=#ffffff;shape=mxgraph.c4.system;align=center;metaEdit=1;\" vertex=\"1\" parent=\"1\">\n"
                    "          <mxGeometry x=\"400\" y=\"200\" width=\"200\" height=\"120\" as=\"geometry\"/>\n"
                    "        </mxCell>\n"
                    "        \n"
                    "        <!-- External System shape example -->\n"
                    "        <mxCell id=\"external1\" value=\"External System&lt;br&gt;&lt;i style=&quot;font-size:10px&quot;&gt;[Software System]&lt;/i&gt;&lt;br&gt;&lt;br&gt;External description\" style=\"html=1;dashed=0;whiteSpace=wrap;fillColor=#8C8496;strokeColor=#736782;fontColor=#ffffff;shape=mxgraph.c4.system;align=center;metaEdit=1;\" vertex=\"1\" parent=\"1\">\n"
                    "          <mxGeometry x=\"700\" y=\"200\" width=\"200\" height=\"120\" as=\"geometry\"/>\n"
                    "        </mxCell>\n"
                    "        \n"
                    "        <!-- Relationship arrow example -->\n"
                    "        <mxCell id=\"rel1\" value=\"Relationship label\" style=\"edgeStyle=none;rounded=0;html=1;entryX=0;entryY=0.5;exitX=1;exitY=0.5;jettySize=auto;orthogonalLoop=1;strokeColor=#707070;strokeWidth=2;fontColor=#707070;jumpStyle=none;dashed=0;\" edge=\"1\" parent=\"1\" source=\"person1\" target=\"system1\">\n"
                    "          <mxGeometry relative=\"1\" as=\"geometry\"/>\n"
                    "        </mxCell>\n"
                    "        \n"
                    "      </root>\n"
                    "    </mxGraphModel>\n"
                    "  </diagram>\n"
                    "</mxfile>\n"
                    "```\n\n"
                    
                    "CRITICAL XML REQUIREMENTS:\n"
                    "1. Use mxgraph.c4.person for people (blue color #1168bd)\n"
                    "2. Use mxgraph.c4.system for software systems (blue #438dd5 for internal, gray #8C8496 for external)\n"
                    "3. Each mxCell MUST have unique id, value (with HTML formatting), style, and geometry\n"
                    "4. NO nested mxCell elements or separate label/text cells\n"
                    "5. Value format: 'Name<br><i>[Type]</i><br><br>Description'\n"
                    "6. Include metaEdit=1 in style for C4 shapes\n\n"
                    
                    "Base the diagram content on the C4 model JSON data. Replace template placeholders with actual people, systems, and relationships. "
                    "Output ONLY the complete, valid draw.io XML - no explanations."
                ),
                expected_output=(
                    "A complete, valid draw.io XML diagram that opens properly in app.diagrams.net, "
                    "representing the C4 Context level with proper C4 shapes, colors, and metadata."
                ),
                agent=agents['c4_diagram_generator'],
                output_file="./output/c4_level1_context_diagram.drawio",
                context=[tasks['architecture_synthesis'], tasks['extract_c4_components']]
            )

            # tasks['generate_c4_container_diagram'] = Task(
            #     description=(
            #         "Generate a C4 Container diagram (Level 2) using draw.io-compatible XML format following official C4 model guidelines.\n\n"
            #         "CONTAINER DIAGRAM REQUIREMENTS:\n"
            #         "1. Zoom into your software system to show high-level technology choices\n"
            #         "2. Show containers: web applications, mobile apps, databases, file systems, APIs\n"
            #         "3. Include technology details (React, Node.js, PostgreSQL, etc.)\n"
            #         "4. Use C4 shapes:\n"
            #         "   - Person shapes for users (from context)\n"
            #         "   - Container shapes for each major piece of software\n"
            #         "   - External System shapes for external dependencies\n"
            #         "   - Labeled arrows showing communication protocols (HTTPS, SQL, etc.)\n\n"
            #         "5. Include proper metadata: name, technology, description\n"
            #         "6. Show how containers communicate with each other\n"
            #         "7. Add a legend explaining the shapes and technologies\n\n"
            #         "Base the diagram on the architectural synthesis and C4 model JSON. "
            #         "Output ONLY the draw.io XML content, no explanations."
            #     ),
            #     expected_output=(
            #         "A complete draw.io XML diagram representing the C4 Container level (Level 2) "
            #         "showing the high-level technology choices and how containers communicate."
            #     ),
            #     agent=agents['c4_diagram_generator'],
            #     output_file="./output/c4_level2_container_diagram.drawio",
            #     context=[tasks['architecture_synthesis'], tasks['extract_c4_components']]
            # )

            # tasks['generate_c4_component_diagram'] = Task(
            #     description=(
            #         "Generate a C4 Component diagram (Level 3) using draw.io-compatible XML format following official C4 model guidelines.\n\n"
            #         "COMPONENT DIAGRAM REQUIREMENTS:\n"
            #         "1. Zoom into a specific container to show its internal components\n"
            #         "2. Focus on the main application container (e.g., API backend)\n"
            #         "3. Show major structural building blocks and their responsibilities\n"
            #         "4. Use C4 shapes:\n"
            #         "   - Component shapes for major classes/modules\n"
            #         "   - Container shapes for the container being decomposed\n"
            #         "   - External Container shapes for other containers\n"
            #         "   - Labeled arrows showing component interactions\n\n"
            #         "5. Include proper metadata: component name, responsibility, technology\n"
            #         "6. Show how components interact within the container\n"
            #         "7. Include interfaces and dependencies\n"
            #         "8. Add a legend explaining the components\n\n"
            #         "Base the diagram on the architectural synthesis. Focus on the main business logic container. "
            #         "Output ONLY the draw.io XML content, no explanations."
            #     ),
            #     expected_output=(
            #         "A complete draw.io XML diagram representing the C4 Component level (Level 3) "
            #         "showing the internal structure of a specific container with its major components."
            #     ),
            #     agent=agents['c4_diagram_generator'],
            #     output_file="./output/c4_level3_component_diagram.drawio",
            #     context=[tasks['architecture_synthesis'], tasks['extract_c4_components']]
            # )

            # tasks['generate_c4_code_diagram'] = Task(
            #     description=(
            #         "Generate a C4 Code diagram (Level 4) using draw.io-compatible XML format following official C4 model guidelines.\n\n"
            #         "CODE DIAGRAM REQUIREMENTS:\n"
            #         "1. Zoom into a specific component to show implementation details\n"
            #         "2. Use UML class diagram notation for this level\n"
            #         "3. Show classes, interfaces, and their relationships\n"
            #         "4. Use UML shapes:\n"
            #         "   - Class shapes with attributes and methods\n"
            #         "   - Interface shapes\n"
            #         "   - Inheritance, composition, and association arrows\n"
            #         "   - Package/namespace groupings\n\n"
            #         "5. Focus on a key component (e.g., Loan Processing Service)\n"
            #         "6. Include key classes, methods, and relationships\n"
            #         "7. Show design patterns and architectural patterns\n"
            #         "8. Add proper UML notation and stereotypes\n\n"
            #         "Base the diagram on common enterprise patterns for the loan origination domain. "
            #         "Output ONLY the draw.io XML content, no explanations."
            #     ),
            #     expected_output=(
            #         "A complete draw.io XML diagram representing the C4 Code level (Level 4) "
            #         "showing UML class diagrams with implementation details for a specific component."
            #     ),
            #     agent=agents['c4_diagram_generator'],
            #     output_file="./output/c4_level4_code_diagram.drawio",
            #     context=[tasks['architecture_synthesis'], tasks['extract_c4_components']]
            # )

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

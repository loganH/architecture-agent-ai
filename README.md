# Architecture Agent AI

An AI-powered architecture analysis tool that uses CrewAI to analyze business requirements and organizational preferences to generate comprehensive architectural insights and recommendations.

## Overview

This application leverages a crew of AI agents to:

- Analyze business requirements and extract structured architectural insights
- Interpret organizational preferences and constraints
- Generate architectural requirements in JSON format
- Produce organizational constraints documentation
- Provide a foundation for enterprise architecture decisions

The system uses two specialized AI agents:

1. **Enterprise Architect Analyst** - Extracts domain-driven, functional, and technical architecture requirements
2. **Org Preference Interpreter** - Interprets how organization-specific architectural constraints shape design decisions

## Features

- **Business Requirements Analysis**: Extracts functional requirements, non-functional requirements, domains, cross-cutting concerns, integrations, compliance needs, and scalability concerns
- **Organizational Constraints Interpretation**: Analyzes organizational preferences like cloud strategy, SSO, security standards, and compute preferences
- **Structured Output**: Generates JSON and Markdown outputs for easy integration with other tools
- **Manual Review Process**: Includes a manual review step for validation before proceeding
- **Interactive CLI**: User-friendly command-line interface with progress tracking and validation
- **Environment Validation**: Pre-flight checks to ensure all requirements are met
- **Enhanced Error Handling**: Comprehensive error reporting with troubleshooting guidance
- **Memory-Enabled Agents**: AI agents retain context for better analysis quality
- **Configurable Settings**: Centralized configuration for customizing behavior

## Project Structure

```
architecture-agent-ai/
├── main.py                          # Enhanced main entry point with CLI
├── requirements.txt                 # Python dependencies
├── README.md                       # This file
├── IMPROVEMENTS.md                 # Detailed improvement documentation
├── input/                          # Input files
│   ├── business_requirements.md    # Business requirements document
│   └── org_preferences.yaml       # Organizational preferences configuration
├── prompts/                        # AI agent prompts
│   ├── enterprise_requirement_analyst.txt
│   └── org_preference_interpreter.txt
├── src/                           # Source code
│   ├── architectAgent.py         # Enhanced agent and crew definitions
│   ├── config.py                 # Configuration settings
│   └── utils.py                  # Utility functions
└── output/                        # Generated outputs (created at runtime)
    ├── architecture_requirements.json
    ├── org_constraints.md
    ├── architecture_synthesis.md
    ├── deployment_components.json
    ├── cloud_deployment_diagram.drawio
    ├── c4_model.json
    ├── c4_level1_context_diagram.drawio
    ├── c4_level2_container_diagram.drawio
    ├── c4_level3_component_diagram.drawio
    └── c4_level4_code_diagram.drawio
```

## Prerequisites

- Python 3.8 or higher
- pip (Python package installer)
- An OpenAI API key (or other compatible LLM API)

## Setup Instructions

### 1. Clone the Repository

```bash
git clone <repository-url>
cd architecture-agent-ai
```

### 2. Create Virtual Environment (Recommended)

```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
# On macOS/Linux:
source venv/bin/activate
# On Windows:
# venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Environment Configuration

Create a `.env` file in the root directory and add your API keys:

```bash
# Create .env file
touch .env
```

Add the following to your `.env` file:

```
OPENAI_API_KEY=your_openai_api_key_here
# Add other environment variables as needed
```

### 5. Prepare Input Files

The application requires two input files:

1. **Business Requirements** (`input/business_requirements.md`):

   - Update this file with your specific business requirements
   - Follow the existing format with sections for functional and non-functional requirements

2. **Organizational Preferences** (`input/org_preferences.yaml`):
   - Configure your organization's technology preferences
   - Update cloud provider, security standards, compute preferences, etc.

### 6. Create Output Directory

```bash
mkdir -p output
```

## Running the Application

### Basic Usage

```bash
python main.py
```

The application now includes an interactive CLI that will:

1. Validate your environment setup
2. Show input file summaries
3. Prompt for confirmation before starting
4. Display progress during analysis
5. Show output file summaries upon completion

### Expected Output

The application will:

1. Start the Architecture Analysis Crew
2. Process the business requirements using the Enterprise Architect Analyst
3. Analyze organizational preferences using the Org Preference Interpreter
4. Generate output files in the `output/` directory:
   - `architecture_requirements.json`: Structured architectural requirements
   - `org_constraints.md`: Organizational constraints and implications
   - `architecture_synthesis.md`: Unified architectural recommendations
   - `deployment_components.json`: Cloud deployment structure
   - `cloud_deployment_diagram.drawio`: AWS deployment diagram
   - `c4_model.json`: Complete C4 model data
   - `c4_level1_context_diagram.drawio`: C4 Context diagram (people and systems)
   - `c4_level2_container_diagram.drawio`: C4 Container diagram (applications and databases)
   - `c4_level3_component_diagram.drawio`: C4 Component diagram (internal structure)
   - `c4_level4_code_diagram.drawio`: C4 Code diagram (UML class details)
5. Provide comprehensive architectural documentation and visual diagrams

### Sample Output Files

#### `output/architecture_requirements.json`

```json
{
  "functionalRequirements": [...],
  "nonFunctionalRequirements": [...],
  "domains": [...],
  "crossCuttingConcerns": [...],
  "integrations": [...],
  "compliance": [...],
  "scalabilityConcerns": [...],
  "unclearAreas": [...]
}
```

#### `output/org_constraints.md`

A Markdown document summarizing organizational constraints and their architectural implications.

#### `output/architecture_synthesis.md`

A comprehensive synthesis document combining requirements and constraints into unified recommendations.

## Customization

### Modifying AI Agent Prompts

Update the prompt files in the `prompts/` directory to customize agent behavior:

- `enterprise_requirement_analyst.txt`: Customize the enterprise analyst's approach
- `org_preference_interpreter.txt`: Modify the organizational preference analysis

### Adding New Agents or Tasks

Modify `src/architectAgent.py` to:

- Add new agents with specific roles
- Create additional tasks for more detailed analysis
- Extend the crew workflow

### Configuration Options

Edit `src/config.py` to customize:

- AI model settings (temperature, max tokens)
- Agent behavior (memory, iterations)
- Output formatting preferences
- Logging levels and formats

### Input File Formats

- **Business Requirements**: Use Markdown format with clear sections
- **Organizational Preferences**: Use YAML format for structured configuration

## Troubleshooting

### Common Issues

1. **Import Error**: If you see `ModuleNotFoundError: No module named 'src.crew_setup'`

   - The import in `main.py` should reference `src.architectAgent` instead
   - Update the import statement accordingly

2. **Process Parameter Error**: If you see `Input should be 'sequential' or 'hierarchical'`

   - This is fixed in the latest version
   - Ensure you're using the updated `architectAgent.py`

3. **File Reading Issues**: If agents have trouble reading input files

   - The system now includes file content directly in task descriptions
   - Ensure input files exist and are readable
   - Check file permissions

4. **API Key Issues**:

   - Ensure your `.env` file is properly configured
   - Verify your API key is valid and has sufficient credits

5. **Missing Output Directory**:

   - Create the output directory manually: `mkdir -p output`

6. **File Not Found Errors**:

   - Ensure input files exist in the `input/` directory
   - Check file paths in the agent configuration

7. **CrewAI Version Compatibility**:
   - Use the exact versions specified in `requirements.txt`
   - Run `pip install -r requirements.txt --force-reinstall` if needed

### Debugging

Run with verbose output to see detailed agent interactions:

- The agents are already configured with `verbose=True`
- Check the console output for detailed execution logs

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## License

[Add your license information here]

## Support

For issues and questions:

- Check the troubleshooting section above
- Review CrewAI documentation: https://docs.crewai.com/
- Open an issue in the repository

---

**Note**: This application is designed for enterprise architecture analysis and requires careful configuration of input files and organizational preferences to generate meaningful results.

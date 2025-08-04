# Architecture Agent Configuration

# AI Model Configuration
MODEL_NAME = "gpt-3.5-turbo"  # Can be changed to gpt-4 for better results
MAX_TOKENS = 2000
TEMPERATURE = 0.7

# Agent Configuration
MAX_ITERATIONS = 3
ENABLE_MEMORY = True
VERBOSE_OUTPUT = True

# Rate Limiting
MAX_RPM = 10  # Requests per minute

# File Paths
INPUT_DIR = "input"
OUTPUT_DIR = "output"
PROMPTS_DIR = "prompts"

# Output Format Settings
JSON_INDENT = 2
MARKDOWN_LINE_WIDTH = 80

# Validation Settings
VALIDATE_JSON_OUTPUT = True
REQUIRE_ALL_SECTIONS = True

# Logging Configuration
LOG_LEVEL = "INFO"
LOG_FORMAT = "%(asctime)s - %(levelname)s - %(message)s"

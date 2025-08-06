#!/usr/bin/env python3
"""
Architecture Agent AI - Main Entry Point

This application analyzes business requirements and organizational preferences
to generate comprehensive architectural insights and recommendations.
"""

import sys
import logging
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Add src to path for imports
src_path = Path(__file__).parent / "src"
sys.path.insert(0, str(src_path))

# Import our modules
from architectAgent import get_architecture_crew
from utils import validate_environment, get_file_summary
from config import LOG_LEVEL, LOG_FORMAT

# Configure logging
logging.basicConfig(level=getattr(logging, LOG_LEVEL), format=LOG_FORMAT)
logger = logging.getLogger(__name__)


def print_banner():
    """Print application banner."""
    banner = """
    ╔════════════════════════════════════════════════════════════════╗
    ║                    Architecture Agent AI                       ║
    ║                                                                ║
    ║  AI-powered architecture analysis using CrewAI framework       ║
    ║  Analyzing business requirements & organizational constraints  ║
    ╚════════════════════════════════════════════════════════════════╝
    """
    print(banner)


def validate_setup():
    """Validate the environment setup before running."""
    logger.info("Validating environment setup...")
    
    validation_results = validate_environment()
    
    print("\n📋 Environment Validation Results:")
    print("=" * 50)
    
    status_symbols = {True: "✅", False: "❌"}
    
    for component, status in validation_results.items():
        symbol = status_symbols[status]
        component_name = component.replace("_", " ").title()
        print(f"{symbol} {component_name}")
    
    failed_components = [k for k, v in validation_results.items() if not v]
    
    if failed_components:
        print(f"\n⚠️  Warning: Some components failed validation:")
        for component in failed_components:
            print(f"   - {component.replace('_', ' ').title()}")
        
        if "api_key" in failed_components:
            print("\n💡 To fix API key issue:")
            print("   1. Create a .env file in the project root")
            print("   2. Add: OPENAI_API_KEY=your_api_key_here")
        
        if "required_packages" in failed_components:
            print("\n💡 To fix package issues:")
            print("   Run: pip install -r requirements.txt")
        
        print("\nContinuing anyway... (some features may not work)")
    else:
        print("\n✅ All validations passed! Ready to run.")
    
    return len(failed_components) == 0


def show_input_summary():
    """Show summary of input files."""
    print("\n📁 Input Files Summary:")
    print("=" * 50)
    
    base_path = Path(__file__).parent
    input_files = [
        ("Business Requirements", base_path / "input" / "business_requirements.md"),
        ("Org Preferences", base_path / "input" / "org_preferences.yaml")
    ]
    
    for name, file_path in input_files:
        summary = get_file_summary(file_path)
        if summary["exists"]:
            size_kb = summary["size_bytes"] / 1024
            print(f"✅ {name}: {size_kb:.1f}KB")
            if "line_count" in summary:
                print(f"   └─ {summary['line_count']} lines")
        else:
            print(f"❌ {name}: File not found")


def run_architecture_analysis():
    """Run the main architecture analysis."""
    try:
        logger.info("Starting Architecture Analysis Crew...")
        print("\n🚀 Starting Architecture Analysis...")
        print("=" * 50)
        
        # Get the crew instance
        crew = get_architecture_crew()
        
        print("🔄 Running analysis tasks...")
        print("   This may take several minutes depending on the complexity")
        print("   of your requirements and organizational preferences.\n")
        
        # Execute the crew
        result = crew.kickoff()
        
        print("\n✅ Analysis completed successfully!")
        
        # Show output summary
        show_output_summary()
        
        return result
        
    except Exception as e:
        logger.error(f"Error during analysis: {e}")
        print(f"\n❌ Analysis failed: {e}")
        print("\n💡 Troubleshooting tips:")
        print("   1. Check your API key in .env file")
        print("   2. Ensure input files are properly formatted")
        print("   3. Check the logs for detailed error information")
        return None


def show_output_summary():
    """Show summary of generated output files."""
    print("\n📄 Generated Output Files:")
    print("=" * 50)
    
    base_path = Path(__file__).parent
    output_files = [
        ("Architecture Requirements", base_path / "output" / "architecture_requirements.json"),
        ("Organizational Constraints", base_path / "output" / "org_constraints.md"),
        ("Architecture Synthesis", base_path / "output" / "architecture_synthesis.md")
    ]
    
    for name, file_path in output_files:
        summary = get_file_summary(file_path)
        if summary["exists"]:
            size_kb = summary["size_bytes"] / 1024
            print(f"✅ {name}: {size_kb:.1f}KB")
            if file_path.suffix == ".json" and summary.get("valid_json"):
                keys = summary.get("json_keys", [])
                print(f"   └─ JSON sections: {', '.join(keys[:3])}{'...' if len(keys) > 3 else ''}")
            elif "line_count" in summary:
                print(f"   └─ {summary['line_count']} lines")
        else:
            print(f"⚠️  {name}: Not generated (check logs for errors)")


def main():
    """Main application entry point."""
    try:
        print_banner()
        
        # Validate setup
        setup_valid = validate_setup()
        
        # Show input summary
        show_input_summary()
        
        # Ask for confirmation if setup issues exist
        if not setup_valid:
            response = input("\nDo you want to continue anyway? (y/N): ").lower()
            if response not in ['y', 'yes']:
                print("Exiting. Please fix the setup issues and try again.")
                sys.exit(1)
        else:
            print("\nPress Enter to start analysis, or Ctrl+C to cancel...")
            input()
        
        # Run the analysis
        result = run_architecture_analysis()
        
        if result:
            print("\n🎉 Architecture analysis completed successfully!")
            print("\nNext steps:")
            print("1. Review the generated files in the 'output' directory")
            print("2. Validate the extracted requirements and constraints")
            print("3. Use the outputs as input for your architecture design process")
        else:
            print("\n❌ Architecture analysis failed. Check the logs for details.")
            sys.exit(1)
        
    except KeyboardInterrupt:
        print("\n\n⚠️  Analysis cancelled by user.")
        sys.exit(0)
    except Exception as e:
        logger.error(f"Unexpected error in main: {e}")
        print(f"\n❌ Unexpected error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()

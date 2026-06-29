import warnings
# Silence all deprecation, future, and other library warnings
warnings.filterwarnings("ignore")

import sys
import argparse
import config
from config import validate_config
from agent import run_research_agent

def main():
    parser = argparse.ArgumentParser(description="YouTube AI Research Agent")
    parser.add_argument("topic", nargs="?", help="AI topic to research")
    parser.add_argument("-q", "--quiet", action="store_true", help="Only output the final research brief")
    args = parser.parse_args()

    if args.quiet:
        config.VERBOSE = False

    if config.VERBOSE:
        print("==================================================")
        print("      Welcome to YouTube AI Research Agent        ")
        print("==================================================")
    
    try:
        # Step 1: Guarantee environment keys are properly loaded
        validate_config()
    except ValueError as err:
        print(err)
        sys.exit(1)
        
    # Step 2: Accept interactive terminal prompt inputs from user if not provided in args
    if args.topic:
        topic = args.topic.strip()
    else:
        topic = input("\nEnter an AI topic to research (e.g., 'American Revolution'): ").strip()
    
    if not topic:
        print("Topic cannot be empty. Exiting application.")
        sys.exit(0)
        
    # Step 3: Spin up the ReAct executor process
    run_research_agent(topic)

if __name__ == "__main__":
    main()


import argparse
import logging
from .setup import main as setup_main
from .config import get_settings
from .bot import run_bot

def main():
    parser = argparse.ArgumentParser(description="NEXUS personal AI assistant")
    parser.add_argument("command", nargs="?", choices=["setup"], help="Run interactive first-run setup")
    args = parser.parse_args()
    if args.command == "setup":
        setup_main()
        return
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
    settings = get_settings()
    run_bot(settings)

if __name__ == "__main__":
    main()

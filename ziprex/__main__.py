import sys
from .constants import VERSION, TOOL_NAME, AUTHOR
from .utils.config import check_disclaimer
from .utils.update import check_for_updates
from .ui.menu import main_menu
from .ui.colors import warning

def main():
	if len(sys.argv) > 1 and sys.argv[1] in ("-v", "--version"):
		print(f"{TOOL_NAME} v{VERSION} by {AUTHOR}")
		sys.exit(0)
	check_disclaimer()
	check_for_updates(silent=True)
	try:
		main_menu()
	except KeyboardInterrupt:
		print()
		warning("Interrupted. Exiting.")
		sys.exit(0)

if __name__ == "__main__":
	main()

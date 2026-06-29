import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from utils import setup_logging, banner, divider
from analytics import (
    list_kpi_names,
    list_technologies,
    list_circles,
    suggest_kpi_names,
    query_kpi,
)

logger = setup_logging()

def _input(prompt: str) -> str:
    """Wrapper around input() that logs what the user typed."""
    try:
        val = input(prompt).strip()
    except (EOFError, KeyboardInterrupt):
        print("\n\n[INFO] Session interrupted. Goodbye!")
        logger.info("Session interrupted by user.")
        sys.exit(0)
    logger.debug("User input: '%s'", val)
    return val


def show_main_menu() -> None:
    print(banner())
    print("  1. List Available KPI Names")
    print("  2. Query KPI Value")
    print("  3. KPI Autocomplete / Search")
    print("  4. Exit")
    print(divider())


def handle_list_kpis() -> None:
    """Feature 1 — display all unique KPI names."""
    logger.info("User selected: List Available KPI Names")
    names = list_kpi_names()
    print(f"\n{'─'*68}")
    print(f"  Available KPI Names  ({len(names)} total)")
    print(f"{'─'*68}")
    for i, name in enumerate(names, 1):
        print(f"  {i:>3}. {name}")
    print(f"{'─'*68}\n")


def handle_query_kpi() -> None:
    """Feature 2 — interactive KPI / Technology / Circle query."""
    logger.info("User selected: Query KPI Value")

    print(f"\n{divider()}")
    print("  KPI Query")
    print(f"{divider()}")
    print("  Tip: type a partial name and press Enter to see autocomplete\n")

    # KPI name with inline autocomplete
    while True:
        kpi_input = _input("  Enter KPI Name (or partial): ")
        if not kpi_input:
            print("  [!] KPI name cannot be empty.\n")
            continue

        suggestions = suggest_kpi_names(kpi_input)

        # Exact match?
        exact = next(
            (s for s in list_kpi_names() if s.lower() == kpi_input.lower()),
            None,
        )
        if exact:
            chosen_kpi = exact
            break

        if not suggestions:
            print("  [!] No matching KPI found. Try a different term.\n")
            continue

        if len(suggestions) == 1:
            chosen_kpi = suggestions[0]
            print(f"  ✔ Using: {chosen_kpi}\n")
            break

        print("\n  Suggestions:")
        for idx, s in enumerate(suggestions, 1):
            print(f"    {idx}. {s}")
        choice = _input("\n  Enter number to select, or type more of the KPI name: ")
        if choice.isdigit() and 1 <= int(choice) <= len(suggestions):
            chosen_kpi = suggestions[int(choice) - 1]
            print(f"  ✔ Using: {chosen_kpi}\n")
            break
        kpi_input = choice

    # Technology
    techs = list_technologies()
    print(f"\n  Available Technologies: {', '.join(techs)}")
    technology = _input("  Enter Technology: ")

    # Circle
    circles = list_circles()
    print(f"\n  Available Circles: {', '.join(circles)}")
    circle = _input("  Enter Circle: ")

    # Execute query
    print()
    result = query_kpi(chosen_kpi, technology, circle)

    if result["status"] == "error":
        print(f"  ✘ {result['message']}\n")
        logger.warning("Query error: %s", result["message"])
        return

    print(f"{'─'*68}")
    print(f"  KPI Name   : {result['kpi_name']}")
    print(f"  Technology : {result['technology']}")
    print(f"  Circle     : {result['circle']}")
    print(f"  Date       : {result['date']}")
    print(f"  Unit       : {result['unit']}")
    print(f"{'─'*40}")
    value_display = result["value"] if result["value"] is not None else "N/A"
    print(f"  Value      : {value_display}")
    print(f"{'─'*68}\n")


def handle_autocomplete() -> None:
    """Feature / Bonus 1 — standalone autocomplete explorer."""
    logger.info("User selected: KPI Autocomplete")
    print(f"\n{divider()}")
    print("  KPI Autocomplete Search")
    print(f"{divider()}")
    partial = _input("  Enter partial KPI name: ")
    if not partial:
        print("  [!] Please enter at least one character.\n")
        return

    suggestions = suggest_kpi_names(partial, max_suggestions=10)
    if not suggestions:
        print(f"\n  No KPI names match '{partial}'.\n")
        return

    print(f"\n  Matches for '{partial}':")
    for s in suggestions:
        print(f"    • {s}")
    print()

# Main loop
def main() -> None:
    logger.info("KPI Analytics Application started.")
    while True:
        show_main_menu()
        choice = _input("  Enter Choice: ")

        if choice == "1":
            handle_list_kpis()
        elif choice == "2":
            handle_query_kpi()
        elif choice == "3":
            handle_autocomplete()
        elif choice == "4":
            print("\n Application exited. Thank You!\n")
            logger.info("Application exited normally.")
            break
        else:
            print(f"\n  [!] Invalid choice '{choice}'. Please enter 1–4.\n")
            logger.warning("Invalid menu choice: '%s'", choice)


if __name__ == "__main__":
    main()

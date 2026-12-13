"""Example: fetch a team page and print the first lines of its wikitext.

Run:  python main.py "Team Vitality"
"""

import sys

sys.path.insert(0, "src")

from cs2history import LiquipediaClient  # noqa: E402

# Replace with your real contact details (required by Liquipedia's terms).
USER_AGENT = (
    "CS2TeamPlayerHistory/0.1 "
    "(https://github.com/Ryoo02/cs2-team-player-history; your-email@example.com)"
)


def main() -> None:
    team = sys.argv[1] if len(sys.argv) > 1 else "Team Vitality"
    client = LiquipediaClient(USER_AGENT)
    text = client.get_wikitext(team)
    print("\n".join(text.splitlines()[:30]))
    print("\nData: Liquipedia (CC-BY-SA 3.0) - https://liquipedia.net/counterstrike")


if __name__ == "__main__":
    main()

"""Run: python -m mario_game.main"""

from .game import Game


def main() -> None:
    Game().run()


if __name__ == "__main__":
    main()

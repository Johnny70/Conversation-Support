"""
MODULE: main
RESPONSIBILITY: Entry point. Loads settings, creates the pipeline and opens the window.
DEPENDS ON: main_window, pipeline, settings_store, profile_store
EXPOSES: main()
"""

import logging
import queue

from main_window import MainWindow
from pipeline import Pipeline
from profile_store import PROFILE_PATH, load_profile
from settings_store import SETTINGS_PATH, load_settings


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(name)s %(levelname)s %(message)s")
    settings = load_settings(SETTINGS_PATH)
    events: "queue.Queue[tuple[str, object]]" = queue.Queue()
    pipeline = Pipeline(events, lambda: load_profile(PROFILE_PATH))
    MainWindow(pipeline, events, settings).run()


if __name__ == "__main__":
    main()

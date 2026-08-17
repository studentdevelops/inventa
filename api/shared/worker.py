"""ARQ worker entry point.

ARCHITECTURE NOTE: This is the worker process bootstrap. It imports
handlers from `api/jobs/handlers/` and registers them with the queue
broker. The web process exposes the FastAPI app; the worker process
runs this module.

TODO(implementation): pick settings, configure signal handlers,
write a Dockerfile for the worker.
"""

from .queue import get_queue


def main() -> None:
    """Run the worker loop.

    TODO(implementation): start the chosen queue backend's worker.
    """
    raise NotImplementedError


if __name__ == "__main__":
    main()

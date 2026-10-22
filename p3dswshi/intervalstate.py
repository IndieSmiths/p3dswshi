
### local import
from .config import REFS



class IntervalState:
    """State that waits for a given interval to finish playing."""

    def prepare(self, interval, fallback_state):

        self.interval = interval
        self.fallback_state = fallback_state

    def enter(self):
        self.interval.start()

    def update(self):

        if not self.interval.isPlaying():
            REFS.next_state = self.fallback_state

    def exit(self):
        pass

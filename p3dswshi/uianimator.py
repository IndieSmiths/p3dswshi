

### third-party import
from itertools import zip_longest


### local import
from .config import REFS



class UIAnimator:

    def set_animation(self, animation_iterator, fallback_state):

        self.iterator = animation_iterator
        self.fallback_state = fallback_state

    def enter(self):
        pass

    def update(self):

        try:
            next(self.iterator)

        except StopIteration:
            REFS.state = self.fallback_state

    def exit(self):
        pass

"""Facility with special dict subclass.

Code taken from https://github.com/IndieSmiths/nodezator
within the terms of its license (Unlicense/public domain).
"""



class FactoryDict(dict):
    """Like collections.defaultdict, but uses missing key to produce value."""

    def __init__(self, callable_obj):
        """Store callable used to create missing values.

        Whenever someone tries to access a missing key, this dict instance
        executes the given callable with the missing key and uses the
        return value as the new value, which is stored in the dict and
        returned.
        """
        self.callable_obj = callable_obj

    def __missing__(self, key):
        """Produces new value using given key, stores and return it."""
        value = self[key] = self.callable_obj(key)
        return value

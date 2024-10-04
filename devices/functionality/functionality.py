from abc import ABC, abstractmethod


class FunctionalityBase(ABC):
    def __init__(self, widget):
        self.widget = widget
        self.setup_connections()

    @abstractmethod
    def setup_connections(self):
        """Override this method in subclasses to set up specific connections."""
        pass
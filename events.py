
import heapq
import itertools


class Event:
    """Represents an event in the simulation."""

    def __init__(self, event_time, event_type, node_id=None, data=None):

        self.event_time = event_time
        self.event_type = event_type
        self.node_id = node_id
        self.data = data

    def __repr__(self):
        return (
            f"Event(time={self.event_time}, "
            f"type={self.event_type}, "
            f"node={self.node_id})"
        )


class EventSimulator:
    """Manages simulation time and event execution."""

    def __init__(self, simulation_time):

        self.current_time = 0.0
        self.simulation_time = simulation_time

        self.event_queue = []

        # Unique counter for events with equal timestamps
        self.counter = itertools.count()

        self.total_events_processed = 0

    def schedule_event(self, event):
        """Add an event to the priority queue."""

        if event.event_time < self.current_time:
            raise ValueError("Cannot schedule an event in the past.")

        if event.event_time > self.simulation_time:
            return

        heapq.heappush(
            self.event_queue,
            (event.event_time, next(self.counter), event)
        )

    def get_next_event(self):
        """Return the next event in chronological order."""

        if not self.event_queue:
            return None

        return heapq.heappop(self.event_queue)[2]

    def run(self, event_handler):
        """Execute scheduled events in chronological order."""

        while self.event_queue:

            event = self.get_next_event()

            if event.event_time > self.simulation_time:
                break

            self.current_time = event.event_time

            event_handler(event)

            self.total_events_processed += 1

        self.current_time = self.simulation_time

    def display_status(self):
        """Display simulation statistics."""

        print("\n================================")
        print(" SIMULATION ENGINE STATUS")
        print("================================")

        print("Simulation Time:", self.simulation_time)
        print("Current Time:", self.current_time)
        print("Events Processed:", self.total_events_processed)

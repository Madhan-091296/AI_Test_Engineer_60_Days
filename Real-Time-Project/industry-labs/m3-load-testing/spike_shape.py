"""A spike test: normal traffic, a sudden rush (a sale starts), then back to normal.

    locust -f locustfile.py,spike_shape.py --host http://127.0.0.1:8000 --headless --csv results/spike

With a shape class, Locust ignores -u, -r and -t: the shape decides the users at each moment.
"""
from locust import LoadTestShape


class SpikeShape(LoadTestShape):
    # (until second, users, spawn rate per second)
    stages = [(20, 5, 5), (40, 40, 20), (60, 5, 20)]

    def tick(self):
        run_time = self.get_run_time()
        for until, users, rate in self.stages:
            if run_time < until:
                return users, rate
        return None                      # None = stop the test

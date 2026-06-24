import time
class ObservabilityService:

    def __init__(self):
        self.metrics = {}
    def start(self,name:str):
        self.metrics[name]={
            "start": time.time()
        }
    def end(self,name:str):
        self.metrics[name]["end"]=time.time()
        self.metrics[name]["latency_ms"] = round(
            (
                self.metrics[name]["end"]
                -
                self.metrics[name]["start"]
            )
            * 1000,
            2
        )
    def report(self):
        return self.metrics
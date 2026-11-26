class ResultsManager:

    def __init__(self):

        self.results = {}

    def add_result(
        self,
        model_name,
        metrics,
    ):

        self.results[model_name] = metrics

    def get_results(self):

        return self.results

    def get_best_model(
        self,
        metric="f1",
    ):

        return max(
            self.results.items(),
            key=lambda item: item[1][metric],
        )
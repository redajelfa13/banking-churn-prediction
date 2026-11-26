class ModelSelector:

    def __init__(self, results):

        self.results = results

    def select_best_model(
        self,
        metric="f1",
    ):

        return max(
            self.results.items(),
            key=lambda item: item[1][metric],
        )
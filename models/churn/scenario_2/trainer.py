class Scenario2Trainer:

    def train(
        self,
        trainer,
        x_train,
        y_train,
    ):

        trainer.fit(
            x_train,
            y_train,
        )

        return trainer

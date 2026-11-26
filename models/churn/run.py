from models.churn.training.trainer import ChurnTrainingPipeline


def main():
    pipeline = ChurnTrainingPipeline()

    return pipeline.train()


if __name__ == "__main__":
    main()

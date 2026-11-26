from .benchmark import Scenario1Benchmark


def main():

    benchmark = Scenario1Benchmark()

    return benchmark.run()


if __name__ == "__main__":
    main()
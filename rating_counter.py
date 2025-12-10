from mrjob.job import MRJob
from mrjob.step import MRStep

class RatingCounter(MRJob):
    def mapper(self, _, line):
        rating = line.strip()
        if rating:
            yield rating, 1

    def combiner(self, rating, counts):
        yield rating, sum(counts)

    def reducer(self, rating, counts):
        yield rating, sum(counts)

    def steps(self):
        return [
            MRStep(
                mapper=self.mapper,
                combiner=self.combiner,
                reducer=self.reducer,
            )
        ]

if __name__ == "__main__":
    RatingCounter.run()
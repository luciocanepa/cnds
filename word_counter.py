from mrjob.job import MRJob
import string

class WordCounter(MRJob):

    def mapper(self, _, line):
        for word in line.lower().split():
            word = word.strip(string.punctuation)
            if word:
                yield word, 1

    def reducer(self, word, counts):
        yield word, sum(counts)


if __name__ == "__main__":
    WordCounter.run()
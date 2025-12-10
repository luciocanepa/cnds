# 11. Practical Exercise: MapReduce

## (a) **Understanding MapReduce**

In MapReduce, the computation is divided into two main phases:

**Map phase:** Each mapper reads a subset of the dataset and outputs intermediate key–value pairs where the key is the rating and the value is 1 (e.g., (8, 1)).

**Shuffle phase:** The framework groups all pairs with the same rating together, ensuring that all (8, 1) pairs go to the same reducer.

**Reduce phase:** Each reducer sums the values for its rating key to obtain the total frequency of that rating (e.g., (8, 103736)).

## Code output

```
> uv run main.py
No configs specified for inline runner
-------------------------
Word Counter Output
-------------------------
the:    2
go:     1
on:     1
round:  6
bus:    1
wheels: 1
and:    3

-------------------------
ℹ️ Ratings Series saved to ratings.txt

-------------------------
No configs specified for inline runner

-------------------------
Rating Counter Output
-------------------------
9:      60780
4:      7617
10:     71227
2:      2375
3:      5118
7:      66404
1:      1481
5:      45355
6:      31689
0:      647323
8:      91806
```

## Code

### `main.py`

Main entry point that orchestrates the MapReduce jobs. Downloads a book dataset, extracts ratings, and runs both word counting and rating counting MapReduce jobs.

```python
import kagglehub
import pandas as pd
from pathlib import Path

from word_counter import WordCounter
from rating_counter import RatingCounter

def main():
    # (b) Run the word counter on bus.txt:
    # The wheels on the bus go round and round, round and round, round and round.
    mr_job = WordCounter(args=['bus.txt'])
    with mr_job.make_runner() as runner:
        runner.run()
        
        # Print the output
        print(f"{'-'*25}\nWord Counter Output\n{'-'*25}")
        for key, value in mr_job.parse_output(runner.cat_output()):
            print(f"{key}:\t{value}")

    # (c) Download book dataset and save ratings to ratings.txt
    path = kagglehub.dataset_download("ruchi798/bookcrossing-dataset")

    data = load_data(path)
    ratings_series = data["rating"]

    ratings_series.to_csv("ratings.txt", header=False, index=False)
    print(f"\n{'-'*25}\nℹ️ Ratings Series saved to ratings.txt\n\n{'-'*25}")

    # (d) Run the rating counter on ratings.txt
    mr_job = RatingCounter(args=['ratings.txt'])
    with mr_job.make_runner() as runner:
        runner.run()
        
        # Print the output
        print(f"\n{'-'*25}\nRating Counter Output\n{'-'*25}")
        for key, value in mr_job.parse_output(runner.cat_output()):
            print(f"{key}:\t{value}")

def load_data(path):
    """Load the first CSV file found in the directory using auto-detection."""
    path = Path(path)
    
    if path.is_dir():
        csv_files = list(path.rglob("*.csv"))
        if not csv_files:
            raise FileNotFoundError(f"No CSV files found in {path}")
        
        target_path = csv_files[0]
    else:
        target_path = path
    
    return pd.read_csv(target_path, sep=None, engine='python')

if __name__ == "__main__":
    main()
```

### `word_counter.py`

MapReduce job that counts word frequencies in text files. Splits text into words, strips punctuation, and aggregates counts.

```python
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
```

### `rating_counter.py`

MapReduce job that counts rating frequencies from a file. Includes a combiner for optimization to reduce network traffic during the shuffle phase.

```python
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
```


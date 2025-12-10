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

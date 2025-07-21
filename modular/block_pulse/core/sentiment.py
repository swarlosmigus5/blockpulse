# block_pulse/scheduler/jobs.py
from nltk.sentiment.vader import SentimentIntensityAnalyzer
import nltk

nltk.download('vader_lexicon', quiet=True)
sia = SentimentIntensityAnalyzer()

def analyze_text(text: str):
    score = sia.polarity_scores(text)
    return {
        'text': text,
        'neg': score['neg'],
        'neu': score['neu'],
        'pos': score['pos'],
        'compound': score['compound'],
        'sentiment': sentiment_label(score)
    }

def sentiment_label(score):
    if score['compound'] >= 0.05:
        return "Positive"
    elif score['compound'] <= -0.05:
        return "Negative"
    return "Neutral"

if __name__ == '__main__':
    print(analyze_text("Bitcoin surges as ETF approval expected"))
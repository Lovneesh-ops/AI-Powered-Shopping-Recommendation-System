# AI-Powered Shopping Recommendation System

A menu-driven Python application that recommends products using content-based
similarity. It uses TF-IDF-style term weighting and cosine similarity, with
category preference boosting and optional budget filtering.

## Requirements
Python 3.12 or later
No third-party packages are required; the application uses the Python standard library.

## Project structure
app.py
recommendation.py
data_processing.py
evaluation.py
data/products.csv
tests/test_recommendation.py
README.md
DATASET_SOURCE.md

## Run the application
bash
py -3.12 app.py

## Run automated tests
bash
python -m unittest discover -s tests -v
The test suite uses Python's built-in `unittest` framework; no installation is needed.

## Dataset
The application loads `data/products.csv`, containing 15 illustrative product
records across Electronics, Books, Fitness, and Home. See `DATASET_SOURCE.md`
for the dataset description and provenance.

## Modules
`app.py` — command-line interface and application flow.
`data_processing.py` — CSV loading, validation, category filtering, and formatting.
`recommendation.py` — tokenisation, TF-IDF-style vectors, cosine similarity,
category preference boost, budget filtering, and ranking.
`evaluation.py` — Precision@5 and Recall@5 using illustrative relevance labels.
`tests/test_recommendation.py` — runnable automated tests.

## Limitations
The catalogue is a small demonstration dataset, not a live retailer catalogue.
Evaluation relevance labels are illustrative rather than user-study results.
Recommendations use product text and entered preferences, not customer purchase
history. The shopping cart is stored in memory and is cleared when the program exits.

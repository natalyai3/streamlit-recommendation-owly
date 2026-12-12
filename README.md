# Owly: Streamlit Book Recommender

**Owly** is an interactive Streamlit application designed to help users discover their next great read. Built on the extended GoodBooks dataset, it offers personalized book lists, filter-based recommendations, and a fun quiz to test your knowledge of famous book plots.

## Features

The application features three distinct modes:
* **Make Personal Booklist:** Generates a checklist of the most popular books so you can mark which ones you've already read.
* **Get Recommendation:** A filter-based recommender system. Choose your minimum average rating, number of reviews, and up to three favorite genres to get a curated top-10 list.
* **Quiz:** A 5-question trivia game. Owly shows you a hidden book description, and you have to guess the correct title from four options (distractors are generated using a text similarity matrix).

## Tech Stack & Data

* **Framework:** Streamlit
* **Data Processing:** pandas
* **Data:** Extended version of the [GoodBooks dataset](https://github.com/malcolmosh/goodbooks-10k-extended/tree/master) (includes titles, authors, genres, ratings, and book descriptions).
* **NLP/Similarity:** Pre-calculated similarity matrix of book descriptions used for quiz distractors.
* **Other:** `ast` for parsing string representations of lists.

## How to Run Locally

To run this project on your machine, follow these steps:

1. **Clone the repository:**
   ```bash
   git clone https://github.com/natalyai3/streamlit-recommendation-owly.git
   cd streamlit-recommendation-owly

2. **Create and activate a virtual environment:**
   ```bash
   python -m venv venv
   # Windows:
   venv\Scripts\activate
   # Mac/Linux:
   source venv/bin/activate
  
3. **Install the dependencies:**
   ```bash
   pip install -r requirements.txt
  
4. **Run the app:**
   ```bash
   streamlit run app.py

## Repository Structure
    ```text
    streamlit-recommendation-owly/
    ├── app.py                  # Main Streamlit application (UI and logic)
    ├── requirements.txt        # Python dependencies
    ├── df.csv                  # Filtered main dataset
    ├── df_short.csv            # Shortened dataset for the Quiz mode
    ├── similarities.csv        # Pre-computed similarity matrix for quiz distractors
    └── README.md               # Project documentation


> **Note:** All files must be placed in the same folder (the root directory) for the application to run correctly.

## Learning Notes

This project was built as part of my academic practice at HSE.

Key takeaways:
* Mastering **Streamlit** UI elements: forms, columns, sliders, multiselects, and state management using `st.session_state`.
* Handling complex app flows (multiple modes, quizzes, reruns) without losing user data.
* Working with real-world messy data: cleaning the dataset and extracting genres from string representations using `ast.literal_eval`.
* Implementing filtering logic for a basic recommendation system.

---
**Author:** Natalia Ilina, HSE Master's student

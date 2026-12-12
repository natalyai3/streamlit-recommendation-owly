'''To run correctly, the following files must be placed in the same folder:
* app.py - application file
* df.csv - filtered dataset
* df_short.csv - short version of the dataset for the quiz
* similarities.csv - similarity matrix of descriptions
To interact with the application correctly, you must use English.
Unfortunately, I couldn't find a suitable dataset with books in Russian.
Therefore, I decided that since the data is in English, all interaction should also be in English.
At the same time, I tried to make the interface intuitive.
'''

################ Importing libraries ################
import streamlit as st
import pandas as pd
import random
import ast # Python module, from which I took a function to convert a string to a list in one of the variables

################ Background ################
# Path to the image on the website
image_url = "https://i.pinimg.com/originals/5f/1c/d4/5f1cd4a5771207f00919c7388e4d5c63.jpg"

# Inserting the image into the background
st.markdown(f"""
<style>
.stApp {{
    background-image: url("{image_url}");
    background-size: 85%; /* The image will fill the entire background */
    background-position: center; /* Center alignment */
    background-repeat: no-repeat; /* Does not repeat */
}}
</style>
""", unsafe_allow_html=True)

################ Importing data ################

# For the preprocessing process, see hw_2_analysis
df = pd.read_csv("df.csv")
df = df.sort_values(by='average_rating', ascending=False)

################ Defining functions ################
def filter_10_books(av_rat, num_rev, chosen_genres, df):
    '''Function for processing filters and outputting the recommendation result.
    Filtering order: rating and number of reviews -- matching the genre.
    Within the genre: first, filtering only by the occurrence of at least one genre from the entered ones.
    The number of genre matches is recorded in a separate variable.
    Then, filtering is applied using sort_values by three columns.
    The user receives the first 10 books in the sorted dataset.'''
    df_filtered = df[
        (df['average_rating'] >= av_rat) &
        (df['ratings_count'] >= num_rev)
    ].copy()

    df_filtered = df_filtered[
        df_filtered['genres'].apply(
            lambda g: bool(set(ast.literal_eval(g)) & set(chosen_genres))
        )
    ].copy()

    df_filtered['genre_matches'] = df_filtered['genres'].apply(
        lambda g: len(set(ast.literal_eval(g)) & set(chosen_genres))
    )

    df_filtered = df_filtered.sort_values(
        by=['genre_matches', 'average_rating', 'ratings_count'],
        ascending=[False, False, False]
    ).reset_index(drop=True)

    return df_filtered[['title', 'authors', 'genres', 'average_rating', 'ratings_count']]


################ Greeting ################
st.title("Owly: book recommendation")

# Two columns: text and image
col1, col2 = st.columns(2)
with col1:
    st.write(f"Hi! My name is Owly. I will help you to choose what to read. There are {len(df)} most popular books in my collection")
with col2:
    st.image("https://i.pinimg.com/originals/92/14/8d/92148d4a60ea3cccad19c29930e41e99.jpg")

# Getting to know the user
name = st.text_input("What is your name?")
st.session_state['name'] = name

# Name validation: it must consist only of Latin letters
if st.session_state.get('name').isalpha():
    st.write(f"Nice to meet you, {name}! Choose what you want:")
else:
    st.error("Name field cannot be empty or contain unknown symbols! Please use only Latin symbols.")

################ Mode selection ################

# Saving the selected mode into the 'mode' variable
if st.button("Make personal booklist"):
    st.session_state["mode"] = "booklist"
elif st.button("Quiz"):
    st.session_state["mode"] = "quiz"
elif st.button("Get recommendation"):
    st.session_state["mode"] = "recommendation"

################ Scenario 1. Check-list ################

if st.session_state.get("mode") == "booklist":

    # User instructions
    st.write("Great! I will show you a list of the most read books, so you can check, whether you know them or not.")
    
    # Here, instead of a button, the "form" type is used to make it easier to remember the choice
    with st.form("booklist_form"):
        n_user = st.number_input("How many top-books do you want to check?", min_value=1, max_value=100)
        n_submitted = st.form_submit_button("Check!")
        if n_submitted:
            # Here it is remembered whether the user selected the number of books
            st.session_state["show_books"] = True
            # Here, the selected number is saved to the session variable so that the script doesn't restart when the next button is pressed
            st.session_state["n_user"] = n_user

    if st.session_state.get("show_books"):

        # The loop counts the slice for the required number of books
        n = st.session_state["n_user"]
        books = df['title'][:n].tolist()
        unread = []
        for i, b in enumerate(books):
            if not st.checkbox(b, key=f"chk_{i}"):
                unread.append(b)

        # Outputting the result
        st.write("Your booklist is ready:")
        for i, b in enumerate(unread, 1):
            st.write(f"{i}. {b}.")

        # Return to mode selection
        if st.button("Back to menu", key="back1"):
            st.session_state.mode = "menu"
            st.session_state.quiz_started = False
            st.session_state.quiz_step = 0
            st.session_state.score = 0
            st.session_state.quiz_indices = []
            st.rerun()

################ Scenario 2. Recommendation ################

if st.session_state.get("mode") == "recommendation":

    # User instructions
    st.write("I have read lots of books. I will help you to find a book that you will definitely read from cover to cover. ")
    st.write(f"{name}, choose the criteria below and I will show you the most appropriate books.")

    # Extracting the list of unique genres
    unique_genres = list({x.strip(" '") for book in df['genres'] for x in book.strip("[]").split(",")})
    unique_len = len(unique_genres)

    # Form for the user - selecting parameters for the recommendation
    with st.form("choose_rating"):
        # Average rating
        av_min = df['average_rating'].min()
        av_max = df['average_rating'].max()
        av_rat = st.slider("Choose the minimum average rating of the book:", 
                           min_value=av_min, max_value=av_max, value=av_min, step=0.01)
        # Number of reviews
        rev_min = df['ratings_count'].min()
        rev_max = df['ratings_count'].max()
        num_rev = st.slider("Choose the minimum number of reviews of the book:",
                            min_value=rev_min, max_value=rev_max, value=rev_min, step=1000)
        
        # Genres
        chosen_genres = st.multiselect("Choose maximum three genres:", unique_genres)
        st.warning("Attention! The accuracy of the recommendation can be low. I will try to analyze all possible options for you.")

        # Remembering user information
        submitted = st.form_submit_button("Recommend")

    if submitted:
        # Checking the number of selected genres
        if len(chosen_genres) > 3:
            st.error("Please choose no more than 3 genres.")
        else:
            result = filter_10_books(av_rat, num_rev, chosen_genres, df)
            st.write(f"Found {len(result)} books:")
            st.dataframe(result)

            # Messages for the user
            st.success("The recommendation process is finished")
            st.info("If you want to try another mode please press the button below")

    # Return to mode selection
    if st.button("Back to menu", key="back2"):
        st.session_state.mode = "menu"
        st.session_state.quiz_started = False
        st.session_state.quiz_step = 0
        st.session_state.score = 0
        st.session_state.quiz_indices = []
        st.rerun()

    
################ Scenario 3. Quiz ################

if st.session_state.get("mode") == "quiz":

    # User instructions
    st.write("That would be a challenge for you!")
    st.write("I will show you five book descriptions. Your task is to choose the correct title.")
    st.warning("Attention! Names and places in the descriptions are mostly hidden.")

    # Readiness check
    if st.text_input("Are you ready? (Say yes or no)").lower() == "yes":
        similarities = pd.read_csv("similarities.csv")
        df_short = pd.read_csv("df_short.csv")

        # Quiz state initialization - so that questions are output one by one
        if "quiz_started" not in st.session_state:
            st.session_state.quiz_started = False
            st.session_state.quiz_step = 0
            st.session_state.score = 0
            st.session_state.quiz_indices = []

        if not st.session_state.quiz_started:
            if st.button("Let's go!"):
                st.session_state.quiz_indices = random.sample(range(len(df_short)), 5)
                st.session_state.quiz_started = True
                st.session_state.quiz_step = 0
                st.session_state.score = 0
                st.rerun()
        else:
            n = st.session_state.quiz_step

            # The quiz should output exactly 5 questions            
            if n < 5:
                idx = st.session_state.quiz_indices[n]

                # Fixing the options for the current question once
                if f"options_{n}" not in st.session_state:
                    answer_title = df_short['title'].iloc[idx]
                    scores = list(enumerate(similarities.iloc[idx]))
                    ranked = sorted(scores, key=lambda x: x[1], reverse=True)
                    ranked = [(i, s) for i, s in ranked if i != idx]
                    distractors = [df_short['title'].iloc[i] for i, _ in ranked[:3]]
                    options = [answer_title] + distractors
                    # Shuffling the answer options
                    random.shuffle(options)
                    # Remembering the new order and fixing it
                    st.session_state[f"options_{n}"] = options
                    st.session_state[f"answer_{n}"] = answer_title

                options = st.session_state[f"options_{n}"]
                answer_title = st.session_state[f"answer_{n}"]

                # Interface for questions
                st.write(f"Question {n+1}.")
                st.write(df_short['hidden_desc'].iloc[idx])

                user_answer = st.radio("What is the title of this book?", options, key=f"q_{n}")

                if st.button("Check", key=f"check_{n}"):
                    if user_answer == answer_title:
                        st.session_state.score += 1
                        st.success("Good! Your answer is absolutely correct.")
                    else:
                        st.error(f"Unfortunately, you made a mistake. The right answer is {answer_title}")

                if st.button("To the next question", key=f"next_{n}"):
                    st.session_state.quiz_step += 1
                    st.rerun()
            else:
                # Messages for the user
                st.success("Quiz is finished") 
                st.write(f"Your score is {st.session_state.score}/5.")
                st.info("If you want to try another mode please press 'Back to menu'. If you want to restart the quiz please press 'Play again'.")
                if st.button("Play again"):
                    for k in list(st.session_state.keys()):
                        if k.startswith("options_") or k.startswith("answer_"):
                            del st.session_state[k]
                    st.session_state.quiz_started = False
                    st.session_state.quiz_step = 0
                    st.session_state.score = 0
                    st.rerun()

    # Return to mode selection
    if st.button("Back to menu", key="back3"):
        for k in list(st.session_state.keys()):
            if k.startswith("options_") or k.startswith("answer_"):
                del st.session_state[k]
        st.session_state.mode = "menu"
        st.session_state.quiz_started = False
        st.session_state.quiz_step = 0
        st.session_state.score = 0
        st.session_state.quiz_indices = []
        st.rerun()
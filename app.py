
import streamlit as st

from coach import evaluate_answer, generate_next_question


from rag.generate import generate_answer

st.subheader("Ask Your Knowledge Base")

question = st.text_input(
    "Ask a communication or interview question"
)

if st.button("Ask AI") and question:

    with st.spinner("Searching knowledge base..."):

        result = generate_answer(question)

    st.write("### AI Answer")
    st.write(result["answer"])

    with st.expander("View Retrieved Knowledge"):
        for doc in result["context"]:
            st.write(doc)

from database import (
    create_table,
    save_session,
    get_sessions,
    get_average_scores,
    get_weakest_skill
)


# ----------------------------------
# 1. APPLICATION CONFIGURATION
# ----------------------------------

st.set_page_config(
    page_title="AI Communication Coach",
    page_icon="🎯",
    layout="wide"
)

# Create database table
create_table()


# ----------------------------------
# 2. SESSION STATE INITIALIZATION
# ----------------------------------

if "question_input" not in st.session_state:
    st.session_state.question_input = "Tell me about yourself."

if "answer_input" not in st.session_state:
    st.session_state.answer_input = ""

if "evaluation" not in st.session_state:
    st.session_state.evaluation = None

# Apply a newly generated question before creating widgets
if "pending_question" in st.session_state:
    st.session_state.question_input = st.session_state.pop(
        "pending_question"
    )


# ----------------------------------
# 3. SIDEBAR NAVIGATION
# ----------------------------------

st.sidebar.title("AI Communication Coach")

page = st.sidebar.radio(
    "Navigation",
    ["HOME", "PRACTICE", "HISTORY", "PROGRESS"]
)


# ----------------------------------
# 4. HOME PAGE
# ----------------------------------

if page == "HOME":

    st.title("🎯 AI Communication Coach")

    st.write(
        "Your personal AI coach to improve "
        "interview communication and confidence."
    )

    df = get_sessions()

    col1, col2, col3 = st.columns(3)

    col1.metric("Total Sessions", len(df))

    if not df.empty:

        averages = get_average_scores()

        overall_score = sum(
            averages.values()
        ) / len(averages)

        col2.metric(
            "Average Score",
            f"{overall_score:.1f}/10"
        )

        weakest = get_weakest_skill()

        col3.metric(
            "Focus Area",
            weakest.replace("_", " ").title()
        )

    else:

        col2.metric("Average Score", "N/A")
        col3.metric("Focus Area", "N/A")

    st.divider()

    st.subheader("What can you practice?")

    st.write("- Interview questions")
    st.write("- Self-introduction")
    st.write("- Technical explanations")
    st.write("- Clear and structured answers")

    st.info("Go to PRACTICE to start a new session.")


# ----------------------------------
# 5. PRACTICE PAGE
# ----------------------------------

elif page == "PRACTICE":

    st.title("Practice Session")

    mode = st.selectbox(
        "Practice Mode",
        ["Interview", "Technical Explanation", "General Communication"]
    )

    st.title("Voice Recording Test")

    st.write("Record a short answer using your microphone.")

    audio = st.audio_input("Record your answer")

    if audio is not None:
      st.success("Audio recorded successfully!")

      st.audio(audio)

      st.write("Audio file size:", len(audio.getvalue()), "bytes")

      st.write("Audio format:", audio.type)


    question = st.text_input(
        "Question",
        key="question_input"
    )

    answer = st.text_area(
        "Your Answer",
        height=200,
        key="answer_input"
    )

    if st.button("Evaluate Answer", type="primary"):

        if not question.strip():

            st.warning("Please enter a question.")

        elif not answer.strip():

            st.warning("Please enter your answer.")

        else:

            try:

                with st.spinner(
                    "Evaluating your answer with Ollama..."
                ):

                    # Call AI evaluation
                    feedback = evaluate_answer(
                        question,
                        answer
                    )

                # Save result in SQLite
                save_session(
                    mode=mode,
                    question=question,
                    answer=answer,
                    evaluation=feedback
                )

                # Keep result available after Streamlit reruns
                st.session_state.evaluation = feedback

                st.success(
                    "Your practice session has been saved!"
                )

            except Exception as error:

                st.error(
                    f"Could not evaluate your answer: {error}"
                )

                st.info(
                    "Check that Ollama is running and "
                    "qwen3:1.7b is available."
                )

    # Display evaluation
    if st.session_state.evaluation is not None:

        feedback = st.session_state.evaluation

        st.divider()

        st.subheader("Your Feedback")

        score_columns = st.columns(5)

        score_names = [
            "clarity",
            "structure",
            "grammar",
            "conciseness",
            "answer_quality"
        ]

        for column, name in zip(
            score_columns,
            score_names
        ):

            column.metric(
                name.replace("_", " ").title(),
                f"{feedback[name]}/10"
            )

        st.subheader("Detailed Feedback")

        st.write(feedback["feedback"])

    st.divider()

    st.subheader("Practice Your Weakest Area")

    if st.button("Generate My Next Exercise"):

        try:

            df = get_sessions()

            if len(df) < 3:

                st.info(
                    "Complete at least 3 practice sessions "
                    "before generating adaptive exercises."
                )

            else:

                weakest = get_weakest_skill()

                with st.spinner(
                    "Generating your personalized exercise..."
                ):

                    next_question = generate_next_question(
                        weakest
                    )

                st.session_state.pending_question = next_question
                st.session_state.answer_input = ""
                st.session_state.evaluation = None

                st.rerun()

        except Exception as error:

            st.error(
                f"Could not generate an exercise: {error}"
            )


# ----------------------------------
# 6. HISTORY PAGE
# ----------------------------------

elif page == "HISTORY":

    st.title("Practice History")

    df = get_sessions()

    if df.empty:

        st.info(
            "No practice sessions yet. "
            "Complete your first practice session!"
        )

    else:

        st.write(
            f"Total completed sessions: {len(df)}"
        )

        st.dataframe(
            df,
            use_container_width=True,
            hide_index=True
        )


# ----------------------------------
# 7. PROGRESS PAGE
# ----------------------------------

elif page == "PROGRESS":

    st.title("Communication Progress")

    df = get_sessions()

    if df.empty:

        st.info(
            "Complete some practice sessions "
            "to see your progress."
        )

    else:

        averages = get_average_scores()

        st.subheader("Average Scores — Latest 5 Sessions")

        columns = st.columns(5)

        for column, (skill, score) in zip(
            columns,
            averages.items()
        ):

            if score is not None:

                column.metric(
                    skill.replace("_", " ").title(),
                    f"{score:.1f}/10"
                )

        st.divider()

        st.subheader("Score Trends")

        chart_data = df.sort_values("id")

        score_columns = [
            "clarity",
            "structure",
            "grammar",
            "conciseness",
            "answer_quality"
        ]

        st.line_chart(
            chart_data.set_index("id")[score_columns]
        )

        st.divider()

        weakest = get_weakest_skill()

        if weakest:

            st.subheader("Your Improvement Area")

            st.warning(
                f"Your current weakest area is: "
                f"{weakest.replace('_', ' ').title()}"
            )

            st.write(
                "Your next practice exercises should "
                "focus on improving this skill."
            )


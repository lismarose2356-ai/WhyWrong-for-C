import os
import re
import subprocess
import tempfile
import streamlit as st
import ollama

st.set_page_config(
    page_title="WhyWrong for C",
    page_icon="🧠",
    layout="wide"
)

st.title("WhyWrong for C")
st.caption("Understand why your C answer went wrong — not just whether it is wrong.")

s = st.session_state

defaults = {
    "used_retry_questions":set(),
    "retry_difficulty":1,
    "map": {},
    "text": "",
    "tries": 0,
    "case": "",
    "result": "",
    "out": "",
    "topic": "",
    "fingerprint": "",
    "report": "",
    "retry_level": {},
    "retry_code": "",
    "retry_feedback": "",
    "retry_topic": "",
    "history": [],
}

for key, value in defaults.items():
    if key not in s:
        s[key] = value

RULE = (
    " Use very simple English. For division, first check whether both "
    "numbers are integers. Never say printf can only show whole numbers."
)

TOPICS = ["Division", "Data types", "Operators", "Loops", "Arrays"]


def ask(prompt):
    with st.spinner("Thinking..."):
        response = ollama.chat(
            model="qwen3:4b",
            think=False,
            keep_alive="30m",
            messages=[{"role": "user", "content": prompt + " /no_think"}],
        )
    return response["message"]["content"].split("</think>")[-1].strip()


def run_c(code):
    if "main" not in code:
        code = (
            "#include <stdio.h>\n"
            "int main(){\n"
            + code
            + "\nreturn 0;\n}"
        )

    with tempfile.TemporaryDirectory() as folder:
        source = os.path.join(folder, "program.c")
        executable = os.path.join(folder, "program.exe")

        with open(source, "w", encoding="utf-8") as file:
            file.write(code)

        try:
            compilation = subprocess.run(
                ["gcc", source, "-o", executable],
                capture_output=True,
                text=True,
                timeout=10,
            )

            if compilation.returncode != 0:
                return None

            result = subprocess.run(
                [executable],
                input="",
                capture_output=True,
                text=True,
                errors="replace",
                timeout=3,
            )

        except (subprocess.TimeoutExpired, OSError):
            return None

    if result.returncode != 0:
        return None

    return result.stdout.strip()


# FEATURE 1: MISTAKE FINGERPRINT
def find_fingerprint(topic, code, answer, reason, actual):
    text = (code + " " + answer + " " + reason).lower()

    if answer.strip() == actual.strip():
        return "No mistake detected"

    if topic == "Division":
        has_integer = bool(re.search(r"\bint\b", code))
        has_decimal_type = bool(re.search(r"\b(float|double)\b", code))

        if "/" in code and has_integer and not has_decimal_type:
            return "Possible Integer Division Misconception"

    if topic == "Data types":
        if "float" in code or "double" in code:
            return "Data Type Understanding"
        if "int" in code:
            return "Integer Data Type Understanding"

    if topic == "Operators":
        if "==" in code or "!=" in code:
            return "Comparison Operator Confusion"
        if "++" in code or "--" in code:
            return "Increment / Decrement Confusion"

    if topic == "Loops":
        if "for" in code or "while" in code:
            return "Loop Execution Understanding"

    if topic == "Arrays" and "[" in code:
        return "Array Indexing Understanding"

    return "General Output Prediction Mistake"


# FEATURE 5: SMART ADAPTIVE QUESTION GENERATOR

SMART_QUESTION_BANK = {
    "Division": [
        (1, '#include <stdio.h>\nint main(){ int a=12,b=3; printf("%d",a/b); return 0; }'),
        (1, '#include <stdio.h>\nint main(){ int a=15,b=4; printf("%d",a/b); return 0; }'),
        (2, '#include <stdio.h>\nint main(){ float a=12.0; int b=5; printf("%.1f",a/b); return 0; }'),
        (2, '#include <stdio.h>\nint main(){ int a=20,b=6; printf("%d",a/b); return 0; }'),
        (3, '#include <stdio.h>\nint main(){ float a=7.5; int b=2; printf("%.2f",a/b); return 0; }'),
    ],

    "Data types": [
        (1, '#include <stdio.h>\nint main(){ int x=25; printf("%d",x); return 0; }'),
        (1, '#include <stdio.h>\nint main(){ float x=3.5; printf("%.1f",x); return 0; }'),
        (2, '#include <stdio.h>\nint main(){ int x=8; float y=2.5; printf("%.1f",x+y); return 0; }'),
        (2, '#include <stdio.h>\nint main(){ double x=4.25; printf("%.2f",x); return 0; }'),
        (3, '#include <stdio.h>\nint main(){ int x=5; float y=2.5; printf("%.1f",x*y); return 0; }'),
    ],

    "Operators": [
        (1, '#include <stdio.h>\nint main(){ int x=7; printf("%d",x+4); return 0; }'),
        (1, '#include <stdio.h>\nint main(){ int x=9; printf("%d",x*2); return 0; }'),
        (2, '#include <stdio.h>\nint main(){ int x=10; printf("%d",x++); return 0; }'),
        (2, '#include <stdio.h>\nint main(){ int x=8; printf("%d",++x); return 0; }'),
        (3, '#include <stdio.h>\nint main(){ int x=5; x+=3; printf("%d",x); return 0; }'),
    ],

    "Loops": [
        (1, '#include <stdio.h>\nint main(){ for(int i=1;i<=4;i++) printf("%d ",i); return 0; }'),
        (1, '#include <stdio.h>\nint main(){ for(int i=2;i<=6;i+=2) printf("%d ",i); return 0; }'),
        (2, '#include <stdio.h>\nint main(){ int i=1; while(i<=3){ printf("%d ",i); i++; } return 0; }'),
        (2, '#include <stdio.h>\nint main(){ for(int i=5;i>=1;i--) printf("%d ",i); return 0; }'),
        (3, '#include <stdio.h>\nint main(){ int sum=0; for(int i=1;i<=4;i++) sum+=i; printf("%d",sum); return 0; }'),
    ],

    "Arrays": [
        (1, '#include <stdio.h>\nint main(){ int a[3]={7,8,9}; printf("%d",a[0]); return 0; }'),
        (1, '#include <stdio.h>\nint main(){ int a[3]={7,8,9}; printf("%d",a[1]); return 0; }'),
        (2, '#include <stdio.h>\nint main(){ int a[4]={2,4,6,8}; printf("%d",a[3]); return 0; }'),
        (2, '#include <stdio.h>\nint main(){ int a[3]={3,5,7}; printf("%d",a[0]+a[2]); return 0; }'),
        (3, '#include <stdio.h>\nint main(){ int a[4]={1,2,3,4}; int sum=0; for(int i=0;i<4;i++) sum+=a[i]; printf("%d",sum); return 0; }'),
    ],
}


def get_next_smart_question(topic):
    used = s.used_retry_questions
    level = s.retry_level.get(topic, 0) + 1

    questions = SMART_QUESTION_BANK.get(topic, [])

    # Prefer questions at the current difficulty level.
    candidates = [
        (difficulty, code)
        for difficulty, code in questions
        if difficulty == level and code not in used
    ]

    # If none remain at this level, use any unused question.
    if not candidates:
        candidates = [
            (difficulty, code)
            for difficulty, code in questions
            if code not in used
        ]

    if not candidates:
        return None

    difficulty, selected_code = candidates[0]

    s.used_retry_questions.add(selected_code)
    s.retry_difficulty = difficulty

    return selected_code

def record_attempt(topic, correct, kind="Main question"):
    s.history.append({
        "topic": topic,
        "correct": correct,
        "kind": kind,
    })


# MAIN QUESTION AREA
st.header("Practice Area")

topic = st.selectbox("Choose a C topic", TOPICS)

code = st.text_area(
    "C program / question",
    height=180,
    placeholder="Enter your C program here...",
)

answer = st.text_input("Your predicted output")
reason = st.text_area("Why do you think so?")

confidence = st.radio(
    "How sure are you?",
    ["Sure", "Not sure"],
    horizontal=True,
)

if st.button("Check", type="primary"):
    actual = run_c(code)

    s.retry_code = ""
    s.retry_feedback = ""
    s.tries = 0

    if actual is None:
        s.text = ""
        st.error("The code could not run. Check the C program and try again.")

    else:
        s.out = actual
        s.topic = topic
        s.result = "Correct" if answer.strip() == actual else "Wrong"
        s.deep = s.result == "Wrong" and confidence == "Sure"

        s.map[topic] = s.result == "Correct"

        record_attempt(topic, s.result == "Correct")

        s.case = (
            f"Topic: {topic}\n"
            f"Question: {code}\n"
            f"Student answer: {answer}\n"
            f"Student reason: {reason}\n"
            f"Actual compiler output: {actual}\n"
            f"Student result: {s.result}"
        )

        s.fingerprint = find_fingerprint(
            topic, code, answer, reason, actual
        )

        if s.result == "Wrong":
            try:
                s.text = ask(
                    s.case
                    + "\nExplain the mistake in 4 short steps. "
                    "Use one everyday example."
                    + RULE
                )
            except Exception:
                s.text = (
                    "Your answer does not match the compiler output. "
                    "Check the data types and order of operations."
                )
        else:
            s.text = "Good work! Your answer matches the compiler output."

        s.report = (
            f"**Your answer:** {answer}\n\n"
            f"**Actual output:** {actual}\n\n"
            f"**Result:** {s.result}\n\n"
            f"**Mistake fingerprint:** {s.fingerprint}\n\n"
            f"**Confidence:** {confidence}\n\n"
            f"**Next step:** "
            + (
                "Review the explanation and try the adaptive practice question."
                if s.result == "Wrong"
                else "Try a slightly harder practice question."
            )
        )


# DISPLAY RESULTS
if s.text:
    st.divider()
    st.subheader("Your Result")

    if s.result == "Correct":
        st.success(f"Correct! Compiler output: {s.out}")
    else:
        st.error(f"Wrong. Compiler output: {s.out}")

    if s.deep:
        st.warning(
            "Confidence gap: you were sure, but your answer was incorrect."
        )

    st.subheader("🧠 Mistake Fingerprint")
    st.info(s.fingerprint)

    st.subheader("📋 Learning Autopsy Report")
    st.markdown(s.report)

    st.subheader("Explanation")
    st.markdown(s.text)

    left, right = st.columns(2)

    with left:
        if st.button("Understood"):
            s.retry_topic = s.topic
            s.retry_code = get_next_smart_question(s.topic) or ""
            s.retry_feedback = ""

            if not s.retry_code:
                s.retry_feedback = (
                    "All available practice questions "
                    "for this topic are completed!"
                )

            st.rerun()


    with right:
        if st.button("Not understood"):
            s.tries += 1

            how = (
                "Use a different everyday example."
                if s.tries < 3
                else "Start from the basics and explain each step."
            )

            try:
                s.text = ask(
                    s.case
                    + "\nThe student did not understand this explanation:\n"
                    + s.text
                    + "\n"
                    + how
                    + RULE
                )
            except Exception:
                s.text = (
                    "Let's start from the basics. Check the variable types, "
                    "then calculate the expression step by step."
                )

            s.retry_code = ""
            st.rerun()


# FEATURE 3: ADAPTIVE RETRY
if s.retry_code:
    st.divider()
    st.subheader("🎯 Adaptive Retry")
    st.write("Try this new question on the same topic.")
    st.code(s.retry_code, language="c")

    retry_level = s.retry_level.get(s.retry_topic, 0)

    retry_answer = st.text_input(
        "Your answer to the practice question",
        key=f"adaptive_answer_{s.retry_topic}_{retry_level}",
    )

    if st.button("Submit practice answer"):
        real_output = run_c(s.retry_code)

        if real_output is None:
            s.retry_feedback = "The practice program could not run."

        else:
            is_correct = retry_answer.strip() == real_output
            record_attempt(s.retry_topic, is_correct, "Adaptive retry")

            if is_correct:
                s.retry_feedback = (
                    "Correct! You understood this practice question. "
                    "Try the next level."
                )
                current = s.retry_level.get(s.retry_topic, 0)
                s.retry_level[s.retry_topic] = min(current + 1, 2)
                s.map[s.retry_topic] = True

            else:
                s.retry_feedback = (
                    f"Not quite. The actual output is {real_output}. "
                    "Review the explanation and try again."
                )
                s.map[s.retry_topic] = False

    if s.retry_feedback:
        if s.retry_feedback.startswith("Correct"):
            st.success(s.retry_feedback)
        elif s.retry_feedback.startswith("Not quite"):
            st.error(s.retry_feedback)
        else:
            st.warning(s.retry_feedback)

    if st.button("Try next adaptive question"):
        s.retry_code = get_next_smart_question(s.retry_topic) or ""
        s.retry_feedback = ""

        if not s.retry_code:
            s.retry_feedback = (
                "All available practice questions "
                "for this topic are completed!"
            )

        st.rerun()


# EXISTING MISTAKE MAP
st.divider()
st.header("📊 Mistake Map")

if s.map:
    for name, understood in s.map.items():
        if understood:
            st.success(f"{name}: understood")
        else:
            st.error(f"{name}: needs practice")
else:
    st.info("Your topic results will appear here after your first question.")


# FEATURE 4: LEARNING INTELLIGENCE DASHBOARD
st.divider()
st.header("🧠 Learning Intelligence Dashboard")
st.caption("A session-level view of your learning progress.")

total = len(s.history)
correct_total = sum(item["correct"] for item in s.history)
wrong_total = total - correct_total

accuracy = (correct_total / total * 100) if total else 0

# TOP STATISTICS
c1, c2, c3, c4 = st.columns(4)

c1.metric("Questions attempted", total)
c2.metric("Correct answers", correct_total)
c3.metric("Wrong answers", wrong_total)
c4.metric("Accuracy", f"{accuracy:.1f}%")

# CONCEPT MASTERY
st.subheader("📚 Concept Mastery Tracker")

topic_stats = {}

for name in TOPICS:
    attempts = [
        item for item in s.history
        if item["topic"] == name
    ]

    count = len(attempts)
    correct = sum(item["correct"] for item in attempts)
    score = (correct / count * 100) if count else 0

    topic_stats[name] = {
        "attempts": count,
        "correct": correct,
        "wrong": count - correct,
        "score": score,
    }

    st.write(f"**{name}**")

    if count == 0:
        st.progress(0)
        st.caption("Not attempted yet")
    else:
        st.progress(int(score))
        st.caption(
            f"{correct}/{count} correct — {score:.0f}% accuracy"
        )

# WEAKNESS DETECTION
st.subheader("🔍 Weakness Detection")

weak_topics = [
    name for name, data in topic_stats.items()
    if data["attempts"] >= 2 and data["score"] < 60
]

if weak_topics:
    st.warning(
        "Topics that may need more practice: "
        + ", ".join(weak_topics)
    )
else:
    st.info(
        "No repeated weak topic detected yet. "
        "Attempt more questions to improve this analysis."
    )

# PERSONALIZED LEARNING PATH
st.subheader("🎯 Your Recommended Learning Path")

attempted_topics = [
    (name, data)
    for name, data in topic_stats.items()
    if data["attempts"] > 0
]

if not attempted_topics:
    st.info(
        "Start by attempting a question. "
        "Your learning recommendations will appear here."
    )

else:
    weakest_topic, weakest_data = min(
        attempted_topics,
        key=lambda item: item[1]["score"]
    )

    if weakest_data["score"] < 60:
        st.warning(
            f"Recommended next topic: **{weakest_topic}**. "
            "Review its explanation and practise another question."
        )
    elif weakest_data["score"] < 80:
        st.info(
            f"Keep practising **{weakest_topic}** to strengthen your understanding."
        )
    else:
        unattempted = [
            name for name in TOPICS
            if topic_stats[name]["attempts"] == 0
        ]

        if unattempted:
            st.success(
                f"Good progress! Your next topic could be **{unattempted[0]}**."
            )
        else:
            st.success(
                "Good progress across all five topics. "
                "Try more challenging C questions."
            )

# SESSION HISTORY
with st.expander("View Learning History"):
    if s.history:
        for number, item in enumerate(reversed(s.history), start=1):
            result_text = "Correct" if item["correct"] else "Wrong"
            st.write(
                f"{number}. {item['topic']} — {result_text} "
                f"({item['kind']})"
            )
    else:
        st.write("No questions attempted in this session yet.")


st.divider()
st.caption(
    "WhyWrong for C | Local learning prototype. "
    "Progress shown here is for the current session only. "
    "Run only trusted C programs on your own computer."
)

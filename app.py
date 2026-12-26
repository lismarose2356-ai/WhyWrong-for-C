import os
import subprocess
import tempfile
import streamlit as st
import ollama

st.title("WhyWrong for C")
s = st.session_state
if "map" not in s:
    s.map = {}

RULE = " Use very simple English. For division, first check whether both numbers are integers. Never say printf can only show whole numbers."

def ask(prompt):
    with st.spinner("Thinking..."):
        r = ollama.chat(model="qwen3:4b", think=False, keep_alive="30m",
                        messages=[{"role": "user", "content": prompt + " /no_think"}])
    return r["message"]["content"].split("</think>")[-1].strip()

def run_c(code):
    if "main" not in code:
        code = "#include <stdio.h>\nint main(){\n" + code + "\nreturn 0;\n}"
    with tempfile.TemporaryDirectory() as d:
        src, exe = os.path.join(d, "a.c"), os.path.join(d, "a.exe")
        with open(src, "w") as f:
            f.write(code)
        try:
            c = subprocess.run(["gcc", src, "-o", exe], capture_output=True, timeout=20)
            if c.returncode != 0:
                return None
            r = subprocess.run([exe], input="", capture_output=True, text=True,
                               errors="replace", timeout=5)
        except subprocess.TimeoutExpired:
            return None
    return r.stdout.strip()

topic = st.selectbox("Topic", ["Division", "Data types", "Operators", "Loops", "Arrays"])
q = st.text_area("C program / question")
a = st.text_input("Your answer")
why = st.text_area("Why do you think so?")
sure = st.radio("How sure are you?", ["Sure", "Not sure"], horizontal=True)

if st.button("Check"):
    out = run_c(q)
    s.new_q = ""
    s.tries = 0
    if out is None:
        s.pop("text", None)
        st.error("This code did not run. Please check it.")
    else:
        s.out = out
        s.topic = topic
        s.result = "Correct" if a.strip() == out else "Wrong"
        s.deep = s.result == "Wrong" and sure == "Sure"
        s.map[topic] = s.result == "Correct"
        s.case = f"Question: {q}\nStudent answer: {a}\nReason: {why}\nReal output from compiler: {out}\nThe student is {s.result}."
        s.text = ask(s.case + "\nExplain in 4 short steps with one everyday example." + RULE)

if "text" in s:
    st.info(f"{s.result}. Compiler output: {s.out}")
    if s.deep:
        st.warning("Deep misunderstanding: you were sure, but the answer was wrong.")
    st.markdown(s.text)
    left, right = st.columns(2)
    if left.button("Understood"):
        reply = ask(s.case + "\nWrite one new short C output question on the same concept. Reply with only the C statements. No answer.")
        s.new_q = reply.replace("```c", "").replace("```", "").strip()
    if right.button("Not understood"):
        s.tries += 1
        how = "Use a different everyday example." if s.tries < 3 else "Start from the basics."
        s.text = ask(s.case + "\nThe student did not understand this:\n" + s.text + "\n" + how + " Explain step by step." + RULE)
        s.new_q = ""
        st.rerun()

    if s.new_q:
        st.code(s.new_q, language="c")
        new_a = st.text_input("Answer to the new question", key=s.new_q)
        if st.button("Submit") and new_a:
            real = run_c(s.new_q)
            if real is None:
                st.warning("That question did not run. Click Understood again.")
            else:
                s.map[s.topic] = new_a.strip() == real
                if s.map[s.topic]:
                    st.success("Correct!")
                else:
                    st.error(f"Wrong. The output is {real}")
                    st.markdown(ask(f"Question: {s.new_q}\nStudent answer: {new_a}\nReal output: {real}\nExplain the mistake." + RULE))

if s.map:
    st.subheader("Mistake Map")
    for name, ok in s.map.items():
        if ok:
            st.success(f"{name}: understood")
        else:
            st.error(f"{name}: needs practice")
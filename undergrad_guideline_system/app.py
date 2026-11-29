"""
Undergraduate Guideline System (user interface)

Run with:  streamlit run app.py
"""

import streamlit as st

from backend import (
    COULD_APPLY, COULD_APPLY_MARGIN, ELIGIBLE, FORMULAS, FSC_GROUPS,
    UNIVERSITIES, Student, calculate_aggregates, evaluate,
    list_departments, load_merit_lists, recommend,
)

st.set_page_config(page_title="Undergraduate Guideline System", page_icon="🎓")


@st.cache_data
def get_data():
    return load_merit_lists()


merit_df = get_data()
departments = list_departments(merit_df)

st.title("🎓 Undergraduate Guideline System")
st.caption("Find out where you can apply at PU, GCU Lahore and QAU, "
           "based on 2023 closing merits.")

with st.form("student_form"):
    st.subheader("Your details")
    c1, c2 = st.columns([3, 1])
    name = c1.text_input("Name")
    age = c2.number_input("Age", min_value=10, max_value=60, value=18, step=1)
    fsc_group = st.radio("FSc group", FSC_GROUPS, horizontal=True)

    st.subheader("Your marks (%)")
    m1, m2 = st.columns(2)
    matric = m1.number_input("Matric", 0.0, 100.0, 85.0, step=0.01, format="%.2f")
    part1 = m2.number_input("FSc Part I", 0.0, 100.0, 80.0, step=0.01, format="%.2f")

    st.subheader("Your top three departments")
    d1, d2, d3 = st.columns(3)
    choice1 = d1.selectbox("1st choice", departments, index=None, placeholder="Select…")
    choice2 = d2.selectbox("2nd choice", departments, index=None, placeholder="Select…")
    choice3 = d3.selectbox("3rd choice", departments, index=None, placeholder="Select…")

    submitted = st.form_submit_button("Check my eligibility", type="primary")

if submitted:
    student = Student(name, int(age), fsc_group, matric, part1)
    try:
        results = evaluate(student, [choice1, choice2, choice3], merit_df)
    except ValueError as err:
        st.error(str(err))
        st.stop()

    st.divider()
    st.header(f"Results for {student.name}")
    st.caption(f"FSc group: {student.fsc_group} · Age: {student.age}")

    aggs = calculate_aggregates(student)
    cols = st.columns(3)
    for col, (uni, agg) in zip(cols, aggs.items()):
        weights = " + ".join(f"{w}% {p.replace('_', ' ').replace('fsc', 'FSc').title()}"
                             for p, w in FORMULAS[uni].items())
        col.metric(f"{uni} aggregate", f"{agg:.2f}%", help=weights)

    st.subheader("Where you can apply")
    summary = recommend(results)
    for uni, s in summary.items():
        with st.container(border=True):
            st.markdown(f"**{UNIVERSITIES[uni]}**")
            if s[ELIGIBLE]:
                st.success(f"Eligible: {', '.join(s[ELIGIBLE])}")
            if s[COULD_APPLY]:
                st.warning(f"Could apply (within {COULD_APPLY_MARGIN:g} points "
                           f"of last year's closing merit): {', '.join(s[COULD_APPLY])}")
            offered = set(results.loc[results["university"] == uni, "department"])
            if not s[ELIGIBLE] and not s[COULD_APPLY]:
                if offered:
                    st.error("Below last year's closing merit for your choices.")
                else:
                    st.info("None of your choices are in this university's list.")

    st.subheader("Program-by-program detail")
    st.dataframe(
        results.drop(columns=["choice", "source", "note"]),
        hide_index=True,
        use_container_width=True,
        column_config={
            "your_aggregate": st.column_config.NumberColumn("Your aggregate", format="%.2f"),
            "closing_merit": st.column_config.NumberColumn("Closing merit 2023", format="%.2f"),
            "gap": st.column_config.NumberColumn("Gap", format="%+.2f"),
        },
    )

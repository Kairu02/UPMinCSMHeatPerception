"""Streamlit site for the CSM classroom thermal comfort citizen science project."""
import streamlit as st

import charts as c

st.set_page_config(page_title="CSM Classroom Heat and Comfort", layout="wide")


def show(fig):
    st.plotly_chart(fig, width="stretch")


def table(data, **kwargs):
    st.dataframe(data, width="stretch", **kwargs)


def floor_filter():
    return st.radio("Floor", ["All", "Ground", "Second"], horizontal=True)


def overview():
    st.title("Classroom Heat and Student Comfort")
    st.write("A citizen science project in the College of Science and Mathematics, UP Mindanao.")
    a, b, d = st.columns(3)
    a.metric("Survey respondents", c.total_respondents())
    b.metric("Rooms in the survey", len(c.load("room_summary")))
    d.metric("Rooms measured", len(c.load("room_measurements")))
    st.subheader("Main findings")
    st.markdown(
        "- Room 227 has the highest mean comfort among rooms with at least 5 ratings.\n"
        "- Room 222 has the lowest mean comfort among those rooms.\n"
        "- Room 126, the chemistry lab, has the highest recorded heat index.\n"
        "- The data do not show a clear relationship between heat index and comfort."
    )
    st.info("Use the sidebar to open each section. The results describe a small sample.")


def respondents():
    st.title("1. Respondent Demographics")
    st.metric("Respondents", c.total_respondents())
    left, right = st.columns(2)
    with left:
        show(c.year_chart())
    with right:
        show(c.program_chart())
    st.write("4th year students form the largest group. No 1st year students responded. "
             "Only BS Data Science reached the target of five respondents.")
    st.caption("Respondents joined through non-probability sampling. They may not represent all CSM students.")


def utilization():
    st.title("2. Classroom Utilization and Student Preferences")
    left, right = st.columns(2)
    with left:
        show(c.vacant_chart())
        st.caption("Respondents could choose more than one place, so percentages exceed 100% in total.")
    with right:
        show(c.mention_chart())
        st.caption("Taken from a free text question. Not all respondents gave a room number.")
    floor = floor_filter()
    show(c.usage_chart(floor))
    st.caption("A user is a respondent who answered Rarely, Sometimes, Often, or Always.")
    show(c.frequency_heatmap(floor))
    st.caption("The frequency question was worded differently for the two floors. Compare floors with caution.")
    with st.expander("Room use table"):
        table(c.usage(floor), hide_index=True)


def comfort():
    st.title("3. Perceived Thermal Comfort")
    st.write("Only ratings from respondents who reported staying in the room are included.")
    floor = floor_filter()
    minimum = st.slider("Minimum ratings per room", 1, 10, 5)
    summary = c.comfort_summary(minimum, floor)
    if summary.empty:
        st.warning("No rooms meet this minimum.")
    else:
        show(c.comfort_interval_chart(minimum, floor))
        st.caption("Overlapping intervals mean the exact order is uncertain. Small samples give unreliable intervals.")
        show(c.comfort_distribution(summary["room"].tolist()))
    st.subheader("Compare two rooms")
    rooms = c.load("room_summary").query("comfort_n > 0")["room"].tolist()
    left, right = st.columns(2)
    first = left.selectbox("First room", rooms, index=rooms.index(227), format_func=c.label)
    second = right.selectbox("Second room", rooms, index=rooms.index(222), format_func=c.label)
    if first == second:
        st.warning("Select two different rooms.")
        return
    show(c.comfort_distribution([first, second], f"{c.label(first)} and {c.label(second)}"))
    table(c.room_profile([first, second]))
    st.write("Same respondent comparison:")
    table([c.paired_comparison(first, second)], hide_index=True)
    with st.expander("How the comfort score works"):
        st.write("Very uncomfortable is -2, Somewhat uncomfortable is -1, Neutral is 0, Somewhat comfortable "
                 "is +1, and Very comfortable is +2. The room score is the mean. This assumes equal spacing "
                 "between answers.")


def conditions():
    st.title("4. Temperature, Relative Humidity, and Heat Index")
    floor = floor_filter()
    m = c.measurements(floor)
    top = m.loc[m["reported_heat_index_c"].idxmax()]
    a, b, d = st.columns(3)
    a.metric("Highest heat index", f"{top['reported_heat_index_c']} °C", top["name"], delta_color="off")
    b.metric("Temperature range", f"{m['temperature_c'].min()} to {m['temperature_c'].max()} °C")
    d.metric("Humidity range", f"{m['relative_humidity'].min()} to {m['relative_humidity'].max()}%")
    show(c.heat_index_chart(floor))
    st.markdown("**PAGASA categories:** Caution 27 to 32 °C, Extreme Caution 33 to 41 °C, "
                "Danger 42 to 51 °C, Extreme Danger 52 °C and above. Values are rounded to whole degrees "
                "before classification.")
    left, right = st.columns(2)
    with left:
        show(c.measurement_chart("temperature_c", "Temperature", "Temperature (°C)", floor))
    with right:
        show(c.measurement_chart("relative_humidity", "Relative humidity", "Relative humidity (%)", floor))
    show(c.temperature_humidity_chart(floor))
    table(m.drop(columns=["name"]), hide_index=True)
    st.caption("Measurement dates, times, and repeat readings are not recorded in this dataset. "
               "Differences between rooms may reflect when they were measured.")


def relationship():
    st.title("5. Thermal Conditions and Student Comfort")
    minimum = st.slider("Minimum ratings per room", 1, 10, 5)
    t = c.combined(minimum)
    if len(t) < 3:
        st.warning("At least 3 rooms are needed.")
        return
    a, b, d = st.columns(3)
    a.metric("Rooms compared", len(t))
    b.metric("Heat index and comfort", f"{c.rank_correlation(t, 'comfort_mean'):.2f}")
    d.metric("Heat index and willingness", f"{c.rank_correlation(t, 'willingness_mean'):.2f}")
    st.caption("Spearman rank correlation ranges from -1 to +1. Values near 0 indicate a weak pattern.")
    left, right = st.columns(2)
    with left:
        show(c.relationship_chart("comfort_mean", "Heat index and comfort", "Mean comfort", minimum))
    with right:
        show(c.relationship_chart("willingness_mean", "Heat index and willingness", "Mean willingness", minimum))
    st.subheader("Is there a similar pattern?")
    st.write("At the default minimum of 5 ratings, hotter rooms tend to have slightly lower comfort and "
             "willingness. The pattern is weak and could arise by chance. Changing the minimum changes the "
             "result because rooms with very few ratings are added or removed.")
    st.write("Room 222 has a high heat index and low comfort. Room 204 has a higher heat index and high comfort. "
             "Heat index alone does not explain the ratings.")
    table(c.room_profile([227, 222, 204]))
    st.subheader("Implications")
    st.markdown(
        "- Inspect Room 222 first, including airflow and cooling equipment.\n"
        "- Use both measurements and student feedback when choosing rooms to improve.\n"
        "- Repeat measurements at fixed times and collect comfort ratings at the same moment.\n"
        "- Record fan and air-conditioner status and occupancy."
    )


def data_methods():
    st.title("Data and Methods")
    st.markdown(
        "- **Survey:** voluntary and convenience sampling of students.\n"
        "- **Measurements:** temperature and relative humidity using a digital thermo-hygrometer.\n"
        "- **Heat index:** values recorded by the group, checked against the US National Weather Service equation. "
        "Section 5 uses the recalculated values.\n"
        "- **Limitation:** the heat index assumes shade and a walking person in light wind. "
        "Interpret indoor health categories with caution.\n"
        "- **Privacy:** timestamps and free text are removed. Demographics are not linked to ratings."
    )
    st.subheader("Download the cleaned data")
    for name in ["room_summary", "room_ratings", "room_measurements", "year_level_counts",
                 "program_counts", "vacant_place_counts", "room_mention_counts"]:
        st.download_button(f"{name}.csv", (c.DATA_DIR / f"{name}.csv").read_bytes(), f"{name}.csv", "text/csv")


PAGES = {
    "Overview": overview,
    "1. Respondents": respondents,
    "2. Classroom use": utilization,
    "3. Perceived comfort": comfort,
    "4. Measured conditions": conditions,
    "5. Heat and comfort": relationship,
    "Data and methods": data_methods,
}
PAGES[st.sidebar.radio("Sections", list(PAGES))]()

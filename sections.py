"""Overview, cooling facilities, contribution, and conclusion content for the Streamlit app."""
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

import charts as c


def overview():
    st.header("Overview")
    a, b, d = st.columns(3)
    a.metric("Survey respondents", c.total_respondents())
    b.metric("Rooms in the survey", len(c.load("room_summary")))
    d.metric("Rooms measured", len(c.load("room_measurements")))

    st.subheader("Rationale")
    st.write("Thermal comfort is part of a suitable learning environment. Research has linked indoor thermal "
             "conditions with students' comfort and with responses related to learning (Wang et al., 2018; "
             "Kim et al., 2020). Studies in tropical university settings also show the value of reading "
             "temperature and humidity together with student feedback (Balbis-Morejón et al., 2020; "
             "Guevara et al., 2021).")
    st.write("There is still a need to document conditions in the classrooms of the College of Science and "
             "Mathematics (CSM) at UP Mindanao, including how students perceive and use these rooms outside "
             "scheduled classes. This matters because designated student spaces on campus are limited. "
             "Comfortable vacant classrooms can serve as places to study and rest.")

    st.subheader("Why citizen science")
    st.write("Students are the daily users of these rooms. Citizen science lets them contribute observations "
             "about spaces that affect them, and gives them access to the results. This site shares the "
             "findings, methods, limitations, and cleaned data.")

    st.subheader("Research questions")
    st.markdown(
        "1. Which CSM classrooms do respondents use during vacant periods?\n"
        "2. How comfortable do respondents find these rooms?\n"
        "3. What temperature, relative humidity, and heat index were recorded?\n"
        "4. Do heat index values relate to comfort and willingness to stay?"
    )

    st.subheader("How the study was done")
    left, middle, right = st.columns(3)
    left.markdown("**Survey**\n\nStudents reported their room use, perceived comfort, and willingness to stay.")
    middle.markdown("**Room measurements**\n\nTemperature and relative humidity were recorded, and heat index "
                    "was calculated.")
    right.markdown("**Comparison**\n\nRoom measurements were compared with survey ratings.")

    st.subheader("Main findings")
    st.markdown(
        "- Room 227 has the highest mean comfort among rooms with at least 5 ratings.\n"
        "- Room 222 has the lowest mean comfort among those rooms.\n"
        "- Room 126, the chemistry lab, has the highest recorded heat index.\n"
        "- The data do not show a clear relationship between heat index and comfort."
    )
    with st.expander("References"):
        st.markdown(
            "- Balbis-Morejón et al. (2020). https://doi.org/10.3390/su12218886\n"
            "- Guevara et al. (2021). https://doi.org/10.1016/j.buildenv.2020.107430\n"
            "- Kim et al. (2020). https://doi.org/10.1016/j.buildenv.2020.107223\n"
            "- Wang et al. (2018). https://doi.org/10.1016/j.buildenv.2018.05.022"
        )
    st.info("Use the tabs above to open each section. The results describe a small sample.")


def cooling_data(floor="All"):
    t = c.by_floor(c.load("room_cooling"), floor).copy()
    t["name"] = t["room"].map(c.label)
    return t


def size_chart(floor="All"):
    t = cooling_data(floor)
    fig = px.bar(t, x="name", y="size_sqm", text="size_sqm", title="Approximate room size",
                 labels={"name": "", "size_sqm": "Floor area (sqm)"}, color_discrete_sequence=[c.COLOR])
    fig.update_traces(textposition="outside", cliponaxis=False)
    fig.update_yaxes(range=[0, t["size_sqm"].max() * 1.2])
    fig.update_layout(height=420, margin={"t": 70})
    return fig


def capacity_chart(floor="All"):
    t = cooling_data(floor)
    fig = go.Figure([
        go.Bar(name="Installed", x=t["name"], y=t["installed_aircon_hp"], marker_color=c.COLOR,
               text=t["installed_aircon_hp"], textposition="outside"),
        go.Bar(name="Suggested by chart", x=t["name"], y=t["suggested_aircon_hp"], marker_color="#B8B8B8",
               text=t["suggested_aircon_hp"], textposition="outside"),
    ])
    fig.update_layout(title="Installed and suggested air-conditioner capacity", barmode="group",
                      yaxis_title="Capacity (HP)", height=460, margin={"t": 70, "b": 110},
                      legend={"orientation": "h", "yref": "container", "y": 0, "yanchor": "bottom"})
    fig.update_yaxes(range=[0, 7])
    return fig


def cooling(floor="All"):
    st.divider()
    st.subheader("Room size and air-conditioning")
    st.write("A participant suggested including this information to show how large the rooms are and how "
             "they are cooled. It is descriptive context and is not part of the correlation analysis.")
    t = cooling_data(floor)
    counts = t["compared_with_suggestion"].value_counts()
    for column, name in zip(st.columns(3), ["Below suggested", "Matches suggested", "Above suggested"]):
        column.metric(name, f"{counts.get(name, 0)} rooms")
    show = lambda fig: st.plotly_chart(fig, width="stretch")
    show(capacity_chart(floor))
    show(size_chart(floor))
    view = t[["room", "size_sqm", "installed_aircon_hp", "suggested_aircon_hp", "difference_hp",
              "compared_with_suggestion", "sqm_per_installed_hp"]]
    view.columns = ["Room", "Size (sqm)", "Installed (HP)", "Suggested (HP)", "Difference (HP)",
                    "Comparison", "sqm per installed HP"]
    st.dataframe(view, width="stretch", hide_index=True)
    st.caption("Room sizes are approximate. Suggested capacity follows the sizing chart used by the group. "
               "Floor area alone does not determine cooling needs. Unit condition, operation during "
               "measurement, occupancy, windows, and sunlight are not recorded here. Room 126 has no "
               "size or air-conditioner data.")


def contribution():
    st.header("Scientific Contribution")
    st.subheader("1. Baseline data on classroom thermal conditions")
    st.write("The project provides preliminary records of temperature, relative humidity, and heat index for "
             "16 CSM rooms, with room size and air-conditioner capacity for 15 of them. Later studies can "
             "compare new measurements against these records, keeping in mind that dates and times are not "
             "included in this dataset.")
    st.subheader("2. Citizen science in environmental monitoring")
    st.write("The project combines student experience with physical measurements. It shows how members of a "
             "campus community can help describe the spaces they use, and how results can be returned to "
             "them in an open and readable form.")
    st.subheader("3. Support for future research")
    st.write("The survey structure, cleaning steps, and data give a starting point for studying thermal "
             "comfort and classroom utilization. The limitations found here show what a follow-up study "
             "should improve.")
    st.subheader("Value to the community")
    st.markdown(
        "- **Students:** information about how others experience vacant classrooms.\n"
        "- **Faculty and administrators:** a starting list of rooms to inspect.\n"
        "- **Future researchers:** cleaned data and a documented method."
    )


def conclusions():
    st.header("Conclusions and Recommendations")
    st.subheader("Conclusions")
    st.markdown(
        "- CSM classrooms were the most selected place for vacant periods among respondents.\n"
        "- Perceived comfort differed between rooms. Room 227 rated highest and Room 222 lowest among rooms "
        "with at least 5 ratings.\n"
        "- Of 16 measured rooms, 14 fell under PAGASA Caution, 1 under Extreme Caution, and 1 below Caution.\n"
        "- Higher comfort ratings generally went with greater willingness to stay.\n"
        "- Heat index showed only weak negative correlations with comfort and willingness. The evidence does "
        "not show a clear relationship."
    )
    st.subheader("Recommendations")
    st.markdown("**For college administrators and maintenance staff**")
    st.markdown(
        "- Inspect Room 222 first. Check air-conditioner function and airflow.\n"
        "- Check ventilation and working conditions in Room 126, which had the highest heat index.\n"
        "- Ask a qualified technician to assess cooling needs, starting with rooms below the suggested "
        "capacity."
    )
    st.markdown("**For students**")
    st.markdown(
        "- Stay hydrated and take breaks from warm rooms when needed.\n"
        "- Report broken fans or air-conditioners to the responsible office."
    )
    st.markdown("**For future studies**")
    st.markdown(
        "- Record comfort ratings at the same time as room measurements.\n"
        "- Measure each room several times, at fixed times, on different days.\n"
        "- Record air-conditioner and fan status, occupancy, and windows.\n"
        "- Recruit more respondents, including 1st year students and underrepresented programs.\n"
        "- Involve volunteers in measurement, data checking, and interpretation."
    )
    st.subheader("Limitations")
    st.write("The sample is small and uses non-probability sampling. Survey ratings and measurements were not "
             "paired in time. Not all surveyed rooms were measured. These results are preliminary.")

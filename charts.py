"""Shared data and chart functions for the results notebook and the Streamlit app."""
from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

DATA_DIR = Path(__file__).parent / "data" / "clean"
COLOR = "#e3614a"
TARGET = 5
FOCUS_ROOMS = [227, 222]
FREQUENCY = {0: "Never", 1: "Rarely", 2: "Sometimes", 3: "Often", 4: "Always"}
COMFORT = {-2: "Very uncomfortable", -1: "Somewhat uncomfortable", 0: "Neutral",
           1: "Somewhat comfortable", 2: "Very comfortable"}
COMFORT_COLORS = {"Very uncomfortable": "#B2182B", "Somewhat uncomfortable": "#EF8A62",
                  "Neutral": "#D9D9D9", "Somewhat comfortable": "#67A9CF",
                  "Very comfortable": "#2166AC"}
PAGASA_COLORS = {"Below Caution": "#4C9F70", "Caution": "#F2C14E", "Extreme Caution": "#F08A24",
                 "Danger": "#D1495B", "Extreme Danger": "#7A1F3D"}


def load(name):
    return pd.read_csv(DATA_DIR / f"{name}.csv")


def label(room):
    return f"Room {int(room)}"


def by_floor(table, floor="All"):
    if floor == "All":
        return table
    ground = table["room"] < 200
    return table[ground if floor == "Ground" else ~ground]


def bar(table, category, value, title, horizontal=True, text=None, axis="Respondents"):
    t = table.copy()
    x, y = (value, category) if horizontal else (category, value)
    fig = px.bar(t, x=x, y=y, text=text or value, title=title,
                 orientation="h" if horizontal else "v",
                 labels={value: axis, category: ""}, color_discrete_sequence=[COLOR])
    fig.update_traces(textposition="outside", cliponaxis=False)
    limit = t[value].max() * 1.5
    if horizontal:
        fig.update_xaxes(range=[0, limit])
        fig.update_yaxes(type="category", categoryorder="total ascending")
        fig.update_layout(height=max(320, 28 * len(t) + 120))
    else:
        fig.update_yaxes(range=[0, limit])
        fig.update_xaxes(type="category")
    return fig


# 1. Demographics
def demographics(name):
    t = load(name)
    t["percent"] = (t["respondents"] / t["respondents"].sum() * 100).round(1)
    t["label"] = [f"{n} ({p}%)" for n, p in zip(t["respondents"], t["percent"])]
    return t


def total_respondents():
    return int(load("year_level_counts")["respondents"].sum())


def year_chart():
    return bar(demographics("year_level_counts"), "year_level", "respondents",
               "Respondents by year level", horizontal=False, text="label")


def program_chart():
    fig = bar(demographics("program_counts"), "program", "respondents",
              "Respondents by degree program", text="label")
    fig.add_vline(x=TARGET, line_dash="dash", line_color="gray", annotation_text="Target: 5", annotation_position="bottom right")
    return fig


# 2. Utilization
def vacant_places():
    t = load("vacant_place_counts")
    t["percent_of_respondents"] = (t["respondents"] / total_respondents() * 100).round(1)
    t["label"] = [f"{n} ({p}%)" for n, p in zip(t["respondents"], t["percent_of_respondents"])]
    return t


def vacant_chart():
    return bar(vacant_places(), "place", "respondents",
               "Where respondents spend vacant periods", text="label")


def mention_chart():
    t = load("room_mention_counts")
    t["name"] = t["room"].map(label)
    return bar(t, "name", "respondents", "Rooms named as usual tambay rooms")


def usage(floor="All"):
    r = by_floor(load("room_ratings"), floor)
    return (r.groupby("room")
             .agg(users=("frequency", lambda s: int((s > 0).sum())),
                  often_or_always=("frequency", lambda s: int((s >= 3).sum())),
                  mean_frequency=("frequency", "mean"))
             .reset_index()
             .sort_values(["users", "mean_frequency"], ascending=False)
             .round(2))


def usage_chart(floor="All", top=10):
    t = usage(floor).head(top).copy()
    t["name"] = t["room"].map(label)
    return bar(t, "name", "users", "Rooms used by the most respondents")


def frequency_heatmap(floor="All"):
    r = by_floor(load("room_ratings"), floor).copy()
    r["answer"] = r["frequency"].map(FREQUENCY).fillna("No answer")
    columns = list(FREQUENCY.values()) + ["No answer"]
    grid = pd.crosstab(r["room"], r["answer"]).reindex(columns=columns, fill_value=0)
    grid.index = [label(i) for i in grid.index]
    fig = px.imshow(grid, text_auto=True, aspect="auto", color_continuous_scale="OrRd",
                    labels={"x": "Frequency answer", "y": "", "color": "Respondents"},
                    title="Frequency of staying in each room")
    fig.update_layout(height=max(420, 24 * len(grid) + 140))
    return fig


# 3. Comfort
def comfort_summary(min_ratings=5, floor="All"):
    s = by_floor(load("room_summary"), floor)
    return s[s["comfort_n"] >= min_ratings].sort_values("comfort_mean", ascending=False)


def experienced():
    r = load("room_ratings")
    return r[r["frequency"] > 0]


def comfort_distribution(rooms, title="Comfort ratings from respondents who stayed in the room"):
    r = experienced()
    r = r[r["room"].isin(rooms)].dropna(subset=["comfort"]).copy()
    r["rating"] = r["comfort"].map(COMFORT)
    t = r.groupby(["room", "rating"]).size().rename("ratings").reset_index()
    t["percent"] = (t["ratings"] / t.groupby("room")["ratings"].transform("sum") * 100).round(1)
    t["name"] = t["room"].map(label)
    fig = px.bar(t, x="percent", y="name", color="rating", orientation="h", title=title,
                 color_discrete_map=COMFORT_COLORS, category_orders={"rating": list(COMFORT.values())},
                 hover_data={"ratings": True}, labels={"percent": "Percent of ratings", "name": "", "rating": ""})
    fig.update_yaxes(categoryorder="array", categoryarray=[label(x) for x in rooms][::-1])
    fig.update_layout(
    height=max(420, 30 * len(rooms) + 230),
    margin={"t": 70, "b": 130},
    title={"y": 0.98, "yanchor": "top"},
    legend={"orientation": "h", "yref": "container", "y": 0, "yanchor": "bottom",
            "x": 0, "title": {"text": ""}},
    )
    return fig


def comfort_interval_chart(min_ratings=5, floor="All"):
    s = comfort_summary(min_ratings, floor).sort_values("comfort_mean")
    names = [f"{label(r)} (n={int(n)})" for r, n in zip(s["room"], s["comfort_n"])]
    fig = go.Figure(go.Scatter(
        x=s["comfort_mean"], y=names, mode="markers", marker={"size": 10, "color": COLOR},
        error_x={"type": "data", "symmetric": False,
                 "array": s["ci_high"] - s["comfort_mean"], "arrayminus": s["comfort_mean"] - s["ci_low"]}))
    fig.add_vline(x=0, line_dash="dash", line_color="gray")
    fig.update_layout(title="Mean comfort with 95% bootstrap intervals",
                      xaxis_title="Mean comfort (-2 to +2)", height=max(320, 28 * len(s) + 140))
    return fig


def room_profile(rooms=FOCUS_ROOMS):
    s = load("room_summary").set_index("room")
    m = load("room_measurements").set_index("room")
    rows = {}
    for room in rooms:
        a = s.loc[room]
        row = {"Respondents who stayed": int(a["users"]), "Comfort ratings": int(a["comfort_n"]),
               "Mean comfort": round(a["comfort_mean"], 2),
               "Comfortable (%)": round(a["percent_comfortable"], 1),
               "Uncomfortable (%)": round(a["percent_uncomfortable"], 1),
               "Mean willingness": round(a["willingness_mean"], 2)}
        measured = room in m.index
        row["Temperature (°C)"] = m.loc[room, "temperature_c"] if measured else None
        row["Relative humidity (%)"] = m.loc[room, "relative_humidity"] if measured else None
        row["Heat index (°C)"] = m.loc[room, "reported_heat_index_c"] if measured else None
        rows[label(room)] = row
    return pd.DataFrame(rows)


def paired_comparison(first=227, second=222):
    r = experienced()
    w = r[r["room"].isin([first, second])].pivot(index="respondent", columns="room", values="comfort").dropna()
    return {"respondents who rated both": len(w),
            f"rated {label(first)} higher": int((w[first] > w[second]).sum()),
            "rated both the same": int((w[first] == w[second]).sum()),
            f"rated {label(second)} higher": int((w[first] < w[second]).sum())}


# 4. Measurements
def measurements(floor="All"):
    m = by_floor(load("room_measurements"), floor).copy()
    m["name"] = m["room"].map(label)
    return m


def measurement_chart(column, title, axis, floor="All"):
    m = measurements(floor)
    return bar(m, "name", column, title, axis=axis)


def heat_index_chart(floor="All"):
    m = measurements(floor).sort_values("reported_heat_index_c")
    fig = px.bar(m, x="reported_heat_index_c", y="name", color="pagasa_category", orientation="h",
                 text="reported_heat_index_c", color_discrete_map=PAGASA_COLORS,
                 title="Heat index by room and PAGASA category",
                 hover_data=["temperature_c", "relative_humidity", "room_note"],
                 labels={"reported_heat_index_c": "Heat index (°C)", "name": "", "pagasa_category": ""})
    fig.update_traces(textposition="outside", cliponaxis=False)
    fig.update_yaxes(categoryorder="array", categoryarray=m["name"].tolist())
    fig.update_xaxes(range=[0, 40])
    fig.update_layout(height=max(340, 28 * len(m) + 160), legend={"orientation": "h", "y": -0.2})
    return fig


def temperature_humidity_chart(floor="All"):
    m = measurements(floor)
    fig = px.scatter(m, x="temperature_c", y="relative_humidity", color="reported_heat_index_c",
                     text="room", color_continuous_scale="YlOrRd", title="Temperature and relative humidity",
                     labels={"temperature_c": "Temperature (°C)", "relative_humidity": "Relative humidity (%)",
                             "reported_heat_index_c": "Heat index (°C)"})
    fig.update_traces(marker={"size": 13, "line": {"width": 1, "color": "gray"}}, textposition="top center")
    fig.update_layout(height=500)
    return fig


# 5. Relationship
def combined(min_ratings=5):
    t = comfort_summary(min_ratings).merge(load("room_measurements"), on="room")
    t["name"] = t["room"].map(label)
    return t


def rank_correlation(table, y, x="heat_index_c"):
    if len(table) < 3:
        return float("nan")
    return table[x].rank().corr(table[y].rank())


def relationship_chart(y, title, axis, min_ratings=5):
    t = combined(min_ratings)
    fig = px.scatter(t, x="heat_index_c", y=y, text="room", size="comfort_n", size_max=18, title=title,
                     hover_data=["name", "comfort_n", "reported_heat_index_c"],
                     labels={"heat_index_c": "Recalculated heat index (°C)", y: axis, "comfort_n": "Ratings"},
                     color_discrete_sequence=[COLOR])
    fig.update_traces(textposition="top center")
    fig.add_hline(y=0, line_dash="dash", line_color="gray")
    fig.update_layout(height=500)
    return fig

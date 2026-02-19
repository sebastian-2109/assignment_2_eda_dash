import pandas as pd
import numpy as np
import plotly.express as px
from dash import Dash, dcc, html

df = pd.read_csv("player_stats.csv", encoding='latin1')
print(df.shape)
print(df.info())
print(df.isna().sum())


# This function cleans the raw value column in the dataset so that it's easier to read
def clean_mktvalue(value):
    if pd.isna(value):
        return np.nan
    value = str(value)
    value = value.replace("€", "").replace("$", "")

    if value.endswith("M"):
        return float(value.replace("M", "")) * 1_000_000

    elif value.endswith("K"):
        return float(value.replace("K", "")) * 1_000

    else:
        value = value.replace(".", "")
        return float(value)

# This one formats the newly cleaned market value so that it's more easily visual, like seeing millions and thousands
def format_mktvalue(value):
    if value >= 1_000_000:
        return f"${value/1_000_000:.1f}M"
    elif value >= 1_000:
        return f"${value/1_000:.0f}K"
    else:
        return f"${int(value)}"

# This section regroups gk attributes as to make an average and determine which players are more likely goalkeepers; with the goal of
# excluding them for the purpose of the assignment
gk_attributes = [
    "gk_diving",
    "gk_handling",
    "gk_kicking",
    "gk_positioning",
    "gk_reflexes"
]

df["GK_Avg"] = df[gk_attributes].mean(axis=1)
df["GK_Avg"].describe()

# I assume players with a lower average of 20 are nongk
df_nongk = df[df["GK_Avg"] <= 20].copy()

# These lists regroup some raw attributes to create new skill based attributes so we can create new avgs
pace_att = [
    "acceleration",
    "sprint_speed",
    "reactions"
]

shooting_att = [
    "finishing",
    "shot_power",
    "long_shots",
    "fk_acc",
    "penalties",
    "volleys",
    "curve"
]

passing_att = [
    "short_pass",
    "long_pass",
    "vision",
    "crossing"
]

dribbling_att = [
    "dribbling",
    "ball_control",
    "balance"
]

defending_att = [
    "interceptions",
    "stand_tackle",
    "slide_tackle"

]

physical_att = [
    "strength",
    "stamina",
    "aggression",
    "jumping",
    "agility",
    "heading"
]

# new skill based attributes and calculated avg based on the newly created above lists
# Purpose for this is to create new columns with regrouped attributes
df_nongk["pace"] = df_nongk[pace_att].mean(axis=1)
df_nongk["shooting"] = df_nongk[shooting_att].mean(axis=1)
df_nongk["passing"] = df_nongk[passing_att].mean(axis=1)
df_nongk["dribbling"] = df_nongk[dribbling_att].mean(axis=1)
df_nongk["defending"] = df_nongk[defending_att].mean(axis=1)
df_nongk["physical"] = df_nongk[physical_att].mean(axis=1)

df_nongk = df_nongk.copy()

df_nongk["market_value"] = df_nongk["value"].apply(clean_mktvalue)
df_players = df_nongk.dropna(subset=["market_value"])
df_players["market_value"].describe()


skill_col = [
    "pace",
    "shooting",
    "passing",
    "dribbling",
    "defending",
    "physical"
]

# This line regroups the new skill atts and creates a new overall skill att so we can better compare players
df_nongk["overall_skill"] = df_nongk[skill_col].mean(axis=1)
df_nongk.describe()
print(df_nongk.describe())
print(np.mean(df_nongk["overall_skill"]))
print(np.median(df_nongk["overall_skill"]))
print(np.std(df_nongk["overall_skill"]))
print(np.mean(df_nongk["market_value"]))
print(np.median(df_nongk["market_value"]))
print(np.std(df_nongk["market_value"]))
print(df_nongk.isna().sum())


# Sorting out the list by most to least expensive
df_sorted = df_nongk.sort_values(
    by="market_value",
    ascending=False
)

cols_display = [
    "player",
    "age",
    "country",
    "club",
    "overall_skill",
    "pace",
    "shooting",
    "dribbling",
    "passing",
    "defending",
    "physical",
    "market_value_disp"
]


# initial functions to better display the price
df_sorted["market_value_disp"] = df_sorted["market_value"].apply(format_mktvalue)
df_sorted["overall_skill"] = np.floor(df_sorted["overall_skill"])

df_sorted[skill_col] = df_sorted[skill_col].apply(
    lambda x: np.floor(x)
)


skill_cols_plus = skill_col + ["overall_skill"]
df_sorted[skill_cols_plus] = np.floor(df_sorted[skill_cols_plus])

# Displays the new table based on the above columns in line 129
df_sorted[cols_display].head(12)


# For the first chart, I chose a scatter chart to display and compare players and to have them all visually laid out
scatter_ch = px.scatter(
    df_sorted,
    x="overall_skill",
    y="market_value",
    hover_name="player",
    hover_data=["market_value_disp"],
    title="Overall skill vs Market value"
)

# For the second chart, I chose a box chart. For this specific one,
# I created a new att (cost_per_skill) so I could visualize what the cost would be per each point
# of att skill, however I did it for only those with a skill equal or greater to 70 as to not condense the chart
df_sorted["cost_per_skill"] = df_sorted["market_value"] / df_sorted["overall_skill"]
df_sorted = df_sorted[df_sorted["overall_skill"] > 0]
df_targets = df_sorted[df_sorted["overall_skill"] >= 70].copy()



# This is so we can see the chart displaying from a left to right order with the chart essentially starting with an above 50
# skill bin all the way to 100
df_sorted["skill_tier"] = pd.cut(
    df_sorted["overall_skill"],
    bins=[0, 50, 60, 70, 80, 90, 100],
    labels=["<50", "50-59", "60-69", "70-79", "80-89", "90+"],
)


box_ch = px.box(
    df_sorted,
    x="skill_tier",
    y="market_value",
    points="outliers",
    category_orders={"skill_tier": ["<50", "50-59", "60-69", "70-79", "80-89", "90+"]},
    title="Market value by overall skill tier"
)

# For the third and last chart, I decided to list an ideal players' list, not to give a recommendation, but to highlight that
# the purpose of the assignment (especially problem statement for assignment 1) could be answered
ideal_players = df_targets.nsmallest(15, "cost_per_skill").copy()


bar_ch = px.bar(
    ideal_players,
    x="player",
    y="cost_per_skill",
    hover_data=["club", "age", "country", "overall_skill", "market_value_disp"],
    title="Ideal Players List"
)


app = Dash(__name__)

app.layout = html.Div([
        html.H1("Affordable Skill scouting"),
        html.P(
            "The goal is to help low-to-mid budget clubs identify players with strong attribute-based skill "
            "without paying excessive amounts and staying within their means."
        ),
        html.H3("Overall skill vs Market value"),
        html.P("Players towards the right and bottom indicate good potentials."),
        dcc.Graph(figure=scatter_ch),
        html.H3("Market value by Skill tier"),
        html.P(
            "This chart helps us compares market values across different overall skill levels. "
            "It helps us understand what a reasonable price looks like as the overall skills increases."
        ),
        dcc.Graph(figure=box_ch),
        html.H3("Potential Candidates List"),
        html.P("This chart ranks players by cost per skill point, therefore indicating the lower, the better. "
               "This can help clubs by producing a small but ideal scouting list."),
        dcc.Graph(figure=bar_ch),
])


if __name__ == "__main__":
    app.run(debug=True)


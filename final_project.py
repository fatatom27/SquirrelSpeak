"""
CS 230 Final Project

Name: Melina Fatato
Section: 6
Dataset: central_park_squirrels_2018.csv
Application URL: https://squirrelspeak.streamlit.app/

Project Description:
An interactive Streamlit application that explores squirrel
communication through physical and vocal signals, human
interactions, and observation locations in Central Park.

LLM Used: ChatGPT
Other References: 2018 Central Park Squirrel Census
"""

#[DEPLOY] IDENTIFY & EXPLAIN
#Used GitHub to store the project files and Streamlit Community Cloud to host the app.
#Created requirements.txt so the Python libraries were installed.

import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import pydeck as pdk

#configure the browser tab and give the dashboard a wide layout
st.set_page_config(
    page_title="Squirrel Speak",
    page_icon="🐿️",
    layout="wide"
)

# Original AI-generated function
# def get_recorded_signals(row):
#     signals = []

#     if row["tail_twitches"]:
#         signals.append("Tail Twitches")

#     if row["tail_flags"]:
#         signals.append("Tail Flags")

#     if row["kuks"]:
#         signals.append("Kuks")

#     if row["quaas"]:
#         signals.append("Quaas")

#     if row["moans"]:
#         signals.append("Moans")

#     if len(signals) == 0:
#         return "None"

#     return ", ".join(signals)

#[AI_REWRITE] REVISE / REWRITE
#The original AI function wrote 5 different if statements.
#This version uses a dictionary to store the signal names. 
#The loop checks each signal rather than repeating an if statement.

#convert the signal fields into readable text for the map tooltip
def get_recorded_signals(row):
    signal_names = {
        "tail_twitches": "Tail Twitches",
        "tail_flags": "Tail Flags",
        "kuks": "Kuks",
        "quaas": "Quaas",
        "moans": "Moans"
    }

    signals = []

    for column, name in signal_names.items():
        if row[column]:
            signals.append(name)

    if len(signals) == 0:
        return "None"

    return ", ".join(signals)

#build the Frequency of Communication Signals chart
def signal_chart(data, display_type):
    signal_columns = ["tail_twitches", "tail_flags",
                      "kuks", "quaas", "moans"]

    labels = ["Tail Twitches", "Tail Flags",
              "Kuks", "Quaas", "Moans"]

    colors = ["seagreen", "seagreen", "goldenrod",
              "goldenrod", "goldenrod"]

    values = data[signal_columns].sum()

    #[LIST_COMP] IDENTIFY & EXPLAIN
    #AI used list comprehensions to create formatted labels for the horizontal bar chart.
    #The comprehension iterates through each value in values.
    #When "Percentage" is selected, each value is formatted to two decimal places and a % sign.
    #When "Count" is selected, each value is converted into a string.
    #This allows the chart to display the values near the bars.
    #Example: values = [14.3566, 5.1274, 3.3741] becomes ["14.36%", "5.13%", "3.37%"]
    if display_type == "Percentage":
        values = (values / len(data)) * 100
        xlabel = "Percentage of Observations"
        value_labels = [f"{v:.2f}%" for v in values]
    else:
        xlabel = "Number of Observations"
        value_labels = [str(v) for v in values]

    #create a Matplotlib figure and axes
    fig, ax = plt.subplots(figsize=(8, 4))

    #draw horizontal bars using corresponding signals and colors
    bars = ax.barh(labels, values, color=colors)

    ax.bar_label(bars, labels=value_labels, padding=4)

    ax.set_xlabel(xlabel)
    ax.set_title("Frequency of Communication Signals")

    #put the first signal at the top 
    ax.invert_yaxis()

    #Leave extra space for labels; a minimum axis limit of 1 avoids a zero-width axis.
    ax.set_xlim(0, max(values.max() * 1.25, 1))

    #add gridlines behind the bars
    ax.grid(axis="x", alpha=0.2)
    ax.set_axisbelow(True)

    #adjust spacing so labels and titles fit 
    fig.tight_layout()

    return fig

#build the Human Interactions chart
#compare communication rates with human interactions
def interaction_chart(data, interaction, interaction_label):
    signal_columns = ["tail_twitches", "tail_flags",
                      "kuks", "quaas", "moans"]

    labels = ["Tail Twitches", "Tail Flags",
              "Kuks", "Quaas", "Moans"]

    #Separate records into two groups based on whether the interaction was recorded
    recorded = data[data[interaction] == True]
    not_recorded = data[data[interaction] == False]

    recorded_rates = recorded[signal_columns].mean() * 100

    not_recorded_rates = (
        not_recorded[signal_columns].mean() * 100)

    x = range(len(labels))
    width = 0.35

    fig, ax = plt.subplots(figsize=(10, 5))

    #draw the recorded-interaction group at the original positions
    bars1 = ax.bar(
        x, recorded_rates, width,
        label=interaction_label,
        color="goldenrod")

    #shift the second group to the right so the bars are side by side
    bars2 = ax.bar(
        [i + width for i in x],
        not_recorded_rates, width,
        label="Interaction Not Recorded",
        color="seagreen")

    #format bar labels as percentages to two decimal places
    ax.bar_label(bars1, fmt="%.2f%%", padding=3, fontsize=8)
    ax.bar_label(bars2, fmt="%.2f%%", padding=3, fontsize=8)

    #place each tick halfway between the paired bars and rotate labels slightly
    ax.set_xticks([i + width / 2 for i in x])
    ax.set_xticklabels(labels, rotation=15)

    ax.set_ylabel("Percentage of Observations")
    ax.set_xlabel("Communication Signal")

    ax.set_title("Communication and Human Interactions")

    #find the largest percentage across both groups and leave extra vertical room for bar labels
    highest_rate = max(recorded_rates.max(), not_recorded_rates.max())

    ax.set_ylim(0, max(highest_rate * 1.3, 1))

    #add gridlines behind bars
    ax.grid(axis="y", alpha=0.2)
    ax.set_axisbelow(True)

    #create legend
    ax.legend()

    fig.tight_layout()

    return fig

#create the PyDeck map for the selected signal; the default marker radius is 12 meters
def signal_map(data, color, radius=12):
    #use longitude and latitude to position circles, with a selected RGB color and hover support
    layer = pdk.Layer(
        "ScatterplotLayer",
        data=data,
        get_position="[lon, lat]",
        get_fill_color=color,
        get_radius=radius,
        pickable=True,
        opacity=0.8
    )

    #center the initial view near Central Park
    view = pdk.ViewState(
        latitude=40.7812,
        longitude=-73.9665,
        zoom=12.5,
        pitch=0
    )

    #use fields from each observation to populate the hover tooltip
    tooltip = {
        "html": "<b>Age:</b> {age}<br>"
                "<b>Fur Color:</b> {primary_fur_color}<br>"
                "<b>Shift:</b> {shift}<br>"
                "<b>Location:</b> {location}<br>"
                "<b>Communication:</b> {signal_category}<br>"
                "<b>Recorded Signals:</b> {recorded_signals}",
        "style": {
            "backgroundColor": "darkgreen",
            "color": "white"
        }
    }

    squirrel_map = pdk.Deck(
        layers=[layer],
        initial_view_state=view,
        tooltip=tooltip,
        map_style="light"
    )

    return squirrel_map

#read the CSV from the project directory into a Pandas DataFrame
df = pd.read_csv("central_park_squirrels_2018.csv")

#replaces missing values with "Unknown" (cleaning up data)
df["age"] = df["age"].fillna("Unknown")
df["age"] = df["age"].replace("?", "Unknown")
df["location"] = df["location"].fillna("Unknown")
df["primary_fur_color"] = df["primary_fur_color"].fillna("Unknown")

#combine communication signals
df["physical_signal"] = (df["tail_twitches"] | df["tail_flags"])
df["vocal_signal"] = (df["kuks"] | df["quaas"] | df["moans"])
df["any_signal"] = (df["physical_signal"] | df["vocal_signal"])

#create 4 communication categories
df["signal_category"] = "No recorded signal"
df.loc[df["physical_signal"], "signal_category"] = "Physical only"
df.loc[df["vocal_signal"], "signal_category"] = "Vocal only"
df.loc[df["physical_signal"] & df["vocal_signal"], "signal_category"] = "Both"

df["recorded_signals"] = df.apply(get_recorded_signals, axis=1)

left, right = st.columns([3, 1])

with left:
    st.title("Squirrel Speak")
    st.subheader("The Secret Language of Central Park")

    st.write("Designed for wildlife photographers and animal "
             "behavior enthusiasts, Squirrel Speak explores how "
             "squirrels communicate through sounds and tail "
             "movements using data from the 2018 Central Park "
             "Squirrel Census.")

with right:
    st.image("images/squirrel.jpg")

#expandable explanation of the signals
with st.expander("Understanding Squirrel Communication"):
    st.write("The census recorded five types of "
             "communication signals.")

    st.markdown("""
    **Physical Signals**
    - Tail Twitches
    - Tail Flags

    **Vocal Signals**
    - Kuks
    - Quaas
    - Moans
    """)

    st.write("Squirrel Speak explores when and where these "
             "signals were recorded. The data does not "
             "establish the exact meaning of each signal.")

#place instructions and shared filters in the sidebar
st.sidebar.header("Customize Your Exploration")
st.sidebar.write("Use these filters to customize all "
                 "three sections of your exploration.")
st.sidebar.info("Data collected in Central Park in 2018.")

#each dropdown returns the selected text, or All when no restriction is wanted
selected_age = st.sidebar.selectbox("Select Squirrel Age:", ["All", "Adult", "Juvenile", "Unknown"])
selected_shift = st.sidebar.selectbox("Select Observation Time:", ["All", "AM", "PM"])
selected_location = st.sidebar.selectbox("Select Physical Location", ["All", "Ground Plane", "Above Ground", "Unknown"])

#copy the complete data so the original remains unchanged while filters are applied
filtered_df = df.copy()

if selected_age != "All":
    filtered_df = filtered_df[filtered_df["age"] == selected_age]

if selected_shift != "All":
    filtered_df = filtered_df[filtered_df["shift"] == selected_shift]

if selected_location != "All":
    filtered_df = filtered_df[filtered_df["location"] == selected_location]

#Original Overview Metrics code
#st.header("Observation Overview")
#total_observations = len(filtered_df)
#communicating = filtered_df["any_signal"].sum()

#if total_observations > 0:
    #communication_rate = (communicating / total_observations) * 100
#else:
    #communication_rate = 0

#col1, col2, col3 = st.columns(3)
#col1.metric("Matching Observations", total_observations)
#col2.metric("Observations With Signals", communicating)
#col3.metric("Communication Rate", f"{communication_rate:.1f}%")

#New Overview Metrics Code
st.header("Observation Overview")

#count matching records and count records with at least one signal, not total signal events
total_observations = len(filtered_df)
communicating = filtered_df["any_signal"].sum()

#only divide when observations exist; N/A distinguishes no data from a true zero rate
if total_observations > 0:
    communication_rate = (communicating / total_observations) * 100
    rate_display = f"{communication_rate:.1f}%"
else:
    rate_display = "N/A"

#display the three summary statistics side by side
col1, col2, col3 = st.columns(3)

col1.metric("Matching Observations", total_observations)
col2.metric("Observations With Signals", communicating)
col3.metric("Communication Rate", rate_display)

# Communication profile table
with st.expander("Explore Communication Profiles"):

    categories = ["Physical only", "Vocal only", "Both", "No recorded signal"]

    #count the filtered records in each profile
    profile_counts = filtered_df["signal_category"].value_counts()

    #keep every profile visible even when its count is zero
    profile_counts = profile_counts.reindex(categories, fill_value=0)

    #build a new summary DataFrame from the profile names and corresponding counts
    profile_table = pd.DataFrame({
        "Communication Profile": categories,
        "Observations": profile_counts.values
    })

    #calculate the share of matching observations in each profile; avoid division by zero
    if total_observations > 0:
        profile_table["Percentage"] = (
            profile_table["Observations"] /
            total_observations * 100).round(2)
    else:
        profile_table["Percentage"] = "N/A"

    #show the summary table without its default row index
    st.dataframe(profile_table, hide_index=True)

    st.caption("Each observation belongs to exactly one "
               "communication profile.")

#PART 1: Decode the Signals
st.divider()
st.header("Decode the Signals")

st.write("Explore the frequency of physical and vocal "
         "communication signals among the selected "
         "squirrel observations.")

#let users choose raw counts or percentages for the first chart
display_type = st.radio(
    "How would you like to display the results?",
    ["Count", "Percentage"],
    horizontal=True)

#only generate the chart when there are matching observations
if len(filtered_df) > 0:
    st.pyplot(signal_chart(filtered_df, display_type))

    signal_names = {
        "tail_twitches": "Tail Twitches",
        "tail_flags": "Tail Flags",
        "kuks": "Kuks",
        "quaas": "Quaas",
        "moans": "Moans"
    }

    #Original AI-generated code
    #signal_counts = filtered_df[list(signal_names.keys())].sum()
    #highest_count = signal_counts.max()

    #[MANUAL_CALC] AUGMENT
    #AI originally used the Pandas .max() method.
    #I added a loop to check each signal count. 
    #The loop updates a variable when it encounters a larger value.
    #It compares the manual max with the Pandas max.
    
    #count each signal separately using the same filtered records as the chart
    signal_counts = filtered_df[list(signal_names.keys())].sum()

    #use Pandas to calculate the largest of the five counts
    highest_count = signal_counts.max()

    manual_max = 0

    #look at each count and replace the saved max whenever a larger count appears
    for count in signal_counts:
        if count > manual_max:
            manual_max = count

    #compare the loop result with Pandas and report whether they agree
    if manual_max == highest_count:
        st.write("Manual calculation matches Pandas:", manual_max)
    else:
        st.warning("The calculations do not match.")

    #report the first signal with the largest positive count
    if highest_count > 0:
        most_common = signal_counts.idxmax()

        st.success(
            f"Most frequently recorded signal: "
            f"{signal_names[most_common]} "
            f"({highest_count} observations).")
    else:
        st.info("None of the five communication signals "
                "were recorded in these observations.")

else:
    st.warning("No observations match your selections. "
               "Please change your filters.")

st.caption("Green represents physical signals. "
           "Gold represents vocal signals. "
           "An observation may contain multiple signals.")

#PART 2: Human Interactions
st.divider()
st.header("Human Interactions")

st.write("Explore whether communication signals are "
         "recorded more frequently when squirrels "
         "interact with humans in different ways.")

interaction_options = {
    "Approaches Humans": "approaches",
    "Runs Away": "runs_from",
    "Indifferent to Humans": "indifferent"
}

#use the dictionary keys as dropdown options and retrieve the selected column name
selected_interaction = st.selectbox(
    "Select a human interaction:",
    list(interaction_options.keys()))

interaction_column = interaction_options[selected_interaction]

#count observations in which the selected interaction was recorded
recorded_count = (
    filtered_df[interaction_column] == True).sum()

#count observations in which the selected interaction was not recorded
not_recorded_count = (
    filtered_df[interaction_column] == False).sum()

#only compare rates if both groups contain observations
if recorded_count > 0 and not_recorded_count > 0:
    st.write("Interaction recorded:", recorded_count)
    st.write("Interaction not recorded:", not_recorded_count)

    st.pyplot(interaction_chart(
        filtered_df, interaction_column,
        selected_interaction))

else:
    st.warning("There are not enough matching observations "
               "in both groups to make a comparison. "
               "Please change your filters.")

st.caption("Percentages are calculated separately for "
           "each interaction group. These relationships "
           "do not demonstrate cause and effect.")

#PART 3: Mapping the Signals
st.divider()
st.header("Mapping the Signals")

st.write("Discover where different squirrel communication "
         "signals were recorded throughout Central Park.")

#[DICT_DRIVEN] IDENTIFY & EXPLAIN
#AI created two dictionaries to control the map. 
#map_options connects readable dropdown labels to the actual dataset column names.
#map_colors connects each communication signal to a color
#The user's selection determines which column is filtered and which color is displayed.
#Example: if user selects "moans", the map colors are [128, 0, 128], which is purple
map_options = {
    "All Communication Signals": "any_signal",
    "Tail Twitches": "tail_twitches",
    "Tail Flags": "tail_flags",
    "Kuks": "kuks",
    "Quaas": "quaas",
    "Moans": "moans",
    "Physical Signals": "physical_signal",
    "Vocal Signals": "vocal_signal"
}

map_colors = {
    "All Communication Signals": [46, 139, 87],
    "Tail Twitches": [46, 139, 87],
    "Tail Flags": [107, 142, 35],
    "Kuks": [218, 165, 32],
    "Quaas": [205, 133, 63],
    "Moans": [128, 0, 128],
    "Physical Signals": [46, 139, 87],
    "Vocal Signals": [218, 165, 32]
}

#use the map dictionary keys as the available signal selections
selected_signal = st.selectbox(
    "Select a communication signal to map:",
    list(map_options.keys()))

#allow user to change the radius of every marker on the map
marker_size = st.slider(
    "Adjust map marker radius (meters):",
    min_value=5,
    max_value=30,
    value=12,
    step=1
)

map_column = map_options[selected_signal]

#apply the additional signal filter to the already filtered observations
map_df = filtered_df[filtered_df[map_column] == True]

#exclude any records with missing coordinates before plotting them
map_df = map_df.dropna(subset=["lat", "lon"])

selected_color = map_colors[selected_signal]

st.write("Matching observations on map:", len(map_df))

#show the map only when it contains matching observations
if len(map_df) > 0:
    st.pydeck_chart(signal_map(map_df, selected_color, marker_size))
else:
    st.warning("No observations match the selected signal "
               "and filters. Try another selection.")

st.caption("Each marker represents a matching observation "
           "from the 2018 squirrel census. These locations "
           "do not guarantee future squirrel sightings.")

#data limitations 
st.divider()

st.subheader("About the Data")

st.write("This application uses observations from the "
         "2018 Central Park Squirrel Census.")

st.write("Communication signals represent behaviors "
         "recorded during individual observations, rather "
         "than every behavior a squirrel may exhibit.")

st.write("Differences in communication rates do not "
         "establish causation. Historical observations "
         "may not represent current squirrel activity.")
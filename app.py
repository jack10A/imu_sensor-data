"""IMU activity explorer.

A Streamlit front end for the accelerometer recordings in this repo: pick a
subject and an activity, look at the raw traces and the power spectral density,
then see how the three activities separate on the engineered window features.
"""
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from scipy.signal import welch

SAMPLES = "imu_samples.csv"
WINDOWS = "imu_windows.npy"
WINDOW_LABELS = "window_labels.npy"
FEATURES = "imu_messy_data.csv"

FS = 50.0                      # 20 ms between samples
FLOOR = 1e-4                   # PSD floor for the log axis
PHASE_SAMPLES = 3000           # each subject recorded 60 s per activity
SUBJECTS = ["subject_1", "subject_2", "subject_3"]
ACTIVITIES = ["still", "walk", "shake"]
COLORS = {"still": "#4c78a8", "walk": "#f2a541", "shake": "#d1495b"}
AXIS_COLORS = {"acc_x": "#4c78a8", "acc_y": "#54a24b", "acc_z": "#d1495b"}

st.set_page_config(page_title="IMU activity explorer", page_icon="📈", layout="wide")


@st.cache_data
def load_samples() -> pd.DataFrame:
    df = pd.read_csv(SAMPLES, parse_dates=["datetime"])
    df["sample_in_subject"] = df.groupby("subject").cumcount()
    df["phase"] = df["sample_in_subject"] // PHASE_SAMPLES
    df["phase_label"] = df["phase"].map(dict(enumerate(ACTIVITIES)))
    df["second"] = (df["sample_in_subject"] % PHASE_SAMPLES) / FS
    return df


@st.cache_data
def load_windows():
    return np.load(WINDOWS), np.load(WINDOW_LABELS)


@st.cache_data
def load_features() -> pd.DataFrame:
    return pd.read_csv(FEATURES)


@st.cache_data
def psd(values: np.ndarray, nperseg: int = 512):
    f, p = welch(values, fs=FS, nperseg=min(nperseg, len(values)))
    return f, p


def dominant_frequency(f: np.ndarray, p: np.ndarray) -> float:
    """Frequency of the largest peak above 0.5 Hz, ignoring the DC bin."""
    mask = f >= 0.5
    if not mask.any():
        return float("nan")
    return float(f[mask][np.argmax(p[mask])])


samples = load_samples()
windows, window_labels = load_windows()
features = load_features()

st.title("IMU activity explorer")
st.caption(
    "Accelerometer data from three subjects, each recorded for 60 seconds of standing still, "
    "60 seconds of walking and 60 seconds of shaking the device. 50 Hz, X/Y/Z in m/s², "
    "no gyroscope or magnetometer in this data."
)

# ------------------------------------------------------------------ sidebar
with st.sidebar:
    st.subheader("Selection")
    subject = st.selectbox("Subject", SUBJECTS)
    activity = st.selectbox("Activity", ACTIVITIES, index=1)
    span = st.slider("Seconds of the recording to draw", min_value=5, max_value=60, value=20, step=5)
    st.divider()
    st.subheader("Class separation")
    x_feature = st.selectbox("Horizontal feature", ["acc_z_std", "mag_mean", "acc_z_range", "acc_x_std", "mag_std"])
    y_feature = st.selectbox("Vertical feature", ["mag_mean", "acc_z_std", "acc_z_rms", "acc_x_rms", "acc_z_zcr"], index=0)
    box_feature = st.selectbox("Box plot feature", ["acc_z_std", "mag_mean", "acc_z_rms", "acc_z_range", "acc_x_std"])

selection = samples[(samples["subject"] == subject) & (samples["phase_label"] == activity)]
shown = selection[selection["second"] <= span]

# ------------------------------------------------------------------ headline numbers
z = selection["acc_z"].to_numpy()
f_z, p_z = psd(z)
peak = dominant_frequency(f_z, p_z)
cols = st.columns(4)
cols[0].metric("Samples in this activity", f"{len(selection):,}", help="60 seconds at 50 Hz, per subject.")
cols[1].metric("Sampling rate", f"{FS:.0f} Hz", help="One sample every 20 ms, from the timestamp column.")
cols[2].metric("Dominant frequency (Z)", f"{peak:.1f} Hz", help="Largest PSD peak above 0.5 Hz for the whole 60 seconds.")
cols[3].metric("Z standard deviation", f"{z.std():.2f} m/s²")

st.divider()

# ------------------------------------------------------------------ raw traces
st.header("Raw traces")
st.caption(
    f"{subject}, {activity}: the first {span} seconds of its 60-second block. "
    "The three axes are drawn in their own colours; gravity sits on Z, which is why it stays near 9.8 m/s² when the device is still."
)
trace = go.Figure()
for axis in ("acc_x", "acc_y", "acc_z"):
    trace.add_scatter(
        x=shown["second"],
        y=shown[axis],
        name=axis,
        line=dict(color=AXIS_COLORS[axis], width=1.4),
        hovertemplate="%{x:.2f} s<br>%{y:.2f} m/s²<extra>" + axis + "</extra>",
    )
trace.update_layout(
    height=340,
    margin=dict(l=10, r=10, t=10, b=10),
    xaxis_title="seconds into the activity",
    yaxis_title="m/s²",
    legend=dict(orientation="h", y=1.08),
)
st.plotly_chart(trace, use_container_width=True, config={"displayModeBar": False})

st.divider()

# ------------------------------------------------------------------ PSD
st.header("Power spectral density")
st.caption(
    "Welch estimate over the full 60 seconds of each block. Walking puts its energy near 1.5 Hz, "
    "shaking near 5 Hz, and standing still has no peak of its own, just the low-frequency drift of a body holding still. "
    "The vertical axis is logarithmic, with anything below 1e-4 clipped to the floor."
)
left, right = st.columns(2)

with left:
    fig_axes = go.Figure()
    for axis in ("acc_x", "acc_y", "acc_z"):
        f, p = psd(selection[axis].to_numpy())
        fig_axes.add_scatter(x=f, y=np.maximum(p, FLOOR), name=axis, line=dict(color=AXIS_COLORS[axis], width=1.5))
    fig_axes.update_layout(
        title=f"{subject}, {activity}: all three axes",
        height=360,
        margin=dict(l=10, r=10, t=44, b=70),
        xaxis_title="Hz",
        yaxis_title="power spectral density",
        xaxis_range=[0, 25],
        yaxis_type="log",
        yaxis_range=[-4, 1.5],
        yaxis_tickvals=[1e-4, 1e-3, 1e-2, 1e-1, 1, 10],
        yaxis_ticktext=["1e-4", "1e-3", "1e-2", "0.1", "1", "10"],
        legend=dict(orientation="h", yanchor="bottom", y=-0.42, x=0),
    )
    st.plotly_chart(fig_axes, use_container_width=True, config={"displayModeBar": False})

with right:
    fig_compare = go.Figure()
    for act in ACTIVITIES:
        block = samples[(samples["subject"] == subject) & (samples["phase_label"] == act)]
        f, p = psd(block["acc_z"].to_numpy())
        fig_compare.add_scatter(
            x=f,
            y=np.maximum(p, FLOOR),
            name=act,
            line=dict(color=COLORS[act], width=2.2 if act == activity else 1.2, dash=None if act == activity else "dot"),
        )
    fig_compare.update_layout(
        title=f"{subject}, Z axis: the three activities",
        height=360,
        margin=dict(l=10, r=10, t=44, b=70),
        xaxis_title="Hz",
        yaxis_title="power spectral density",
        xaxis_range=[0, 25],
        yaxis_type="log",
        yaxis_range=[-4, 1.5],
        yaxis_tickvals=[1e-4, 1e-3, 1e-2, 1e-1, 1, 10],
        yaxis_ticktext=["1e-4", "1e-3", "1e-2", "0.1", "1", "10"],
        legend=dict(orientation="h", yanchor="bottom", y=-0.42, x=0),
    )
    st.plotly_chart(fig_compare, use_container_width=True, config={"displayModeBar": False})

st.divider()

# ------------------------------------------------------------------ class separation
st.header("Class separation")
st.caption(
    "One point per 2-second window, from the 50 engineered features in imu_messy_data.csv. "
    "The windows file carries no subject column, so these 539 points are labelled by activity only; "
    f"the {activity} windows are drawn solid and the other two faded."
)
left, right = st.columns([3, 2])

with left:
    scatter = go.Figure()
    for act in ACTIVITIES:
        mask = window_labels == act
        scatter.add_scatter(
            x=features.loc[mask, x_feature],
            y=features.loc[mask, y_feature],
            mode="markers",
            name=act,
            marker=dict(
                color=COLORS[act],
                size=9 if act == activity else 5,
                opacity=0.95 if act == activity else 0.35,
                line=dict(width=0),
            ),
        )
    scatter.update_layout(
        height=400,
        margin=dict(l=10, r=10, t=10, b=10),
        xaxis_title=x_feature,
        yaxis_title=y_feature,
        legend=dict(orientation="h", y=1.08),
    )
    st.plotly_chart(scatter, use_container_width=True, config={"displayModeBar": False})

with right:
    box = go.Figure()
    for act in ACTIVITIES:
        mask = window_labels == act
        box.add_box(
            y=features.loc[mask, box_feature],
            name=act,
            marker_color=COLORS[act],
            boxpoints=False,
        )
    box.update_layout(
        height=400,
        margin=dict(l=10, r=10, t=10, b=10),
        yaxis_title=box_feature,
        showlegend=False,
    )
    st.plotly_chart(box, use_container_width=True, config={"displayModeBar": False})

st.divider()

# ------------------------------------------------------------------ labels
st.header("The labels, and where they are noisy")
st.caption(
    "Each subject's recording is three clean 60-second blocks in the order still, walk, shake. "
    "The sample-level label column is not clean: about 2% of samples carry a single-sample flip to another "
    "activity, which is why the analysis works on 2-second windows instead of single samples."
)
rows = []
for subj in SUBJECTS:
    block = samples[samples["subject"] == subj]
    for act in ACTIVITIES:
        phase = block[block["phase_label"] == act]
        rows.append(
            {
                "subject": subj,
                "activity": act,
                "samples": len(phase),
                "label agrees": f"{phase['label'].eq(act).mean():.1%}",
                "samples where the label says something else": int((phase["label"] != act).sum()),
            }
        )
st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)
st.caption(
    "The 539 windows line up index for index with 100-sample windows taken every 50 samples through "
    "imu_samples.csv. Their labels match the majority label of those samples on 538 of 539 windows; the one "
    "difference is a window that straddles the walk/shake boundary with exactly 50 samples of each. "
    "imu_windows.npy holds the same signals standardised rather than in m/s², so the raw traces above come "
    "from the CSV and the window features from imu_messy_data.csv."
)

<div align="center">

# IMU Activity Data

Accelerometer readings from three subjects doing three activities, the analysis figures that separate them, and a Streamlit explorer for reading the raw signal.

![activities](https://img.shields.io/badge/activities-still%20%7C%20walk%20%7C%20shake-F58518?style=flat-square)
![subjects](https://img.shields.io/badge/subjects-3-54A24B?style=flat-square)
![samples](https://img.shields.io/badge/samples-27%2C000-4C78A8?style=flat-square)
![windows](https://img.shields.io/badge/windows-539-E45756?style=flat-square)
![app](https://img.shields.io/badge/app-Streamlit-FF4B4B?style=flat-square)

</div>

![The explorer on subject_1, walking: summary numbers and the raw XYZ traces](screenshot-overview.png)

## What this is

Three subjects wore an accelerometer and performed three activities: standing still, walking, and shaking the device. The repo holds the readings, the windowed arrays cut from them, a feature table built on those windows, the figures from the analysis, and `app.py`, a Streamlit app that draws all of it.

The data is accelerometer only, X, Y and Z in m/s². There is no gyroscope or magnetometer in it.

## Run the explorer

```bash
pip install -r requirements.txt
streamlit run app.py
```

Then open the local address Streamlit prints (http://localhost:8501 by default).

The sidebar picks the subject, the activity, how many seconds of the recording to draw, and the three features the separation section plots. Everything else follows from those choices.

**Summary numbers.** For the chosen subject and activity: how many samples the block holds, the sample rate, the dominant frequency of the Z axis, and its standard deviation. Walking lands near 1.5 Hz, shaking near 5 Hz.

**Raw traces.** The three axes over the chosen window, in m/s². Gravity sits on Z, which is why that trace rides around 9.8 while the device is still, and why walking shows as a steady oscillation on top of it.

![Raw XYZ traces for subject_1 walking](screenshot-traces.png)

**Power spectral density.** A Welch estimate over the full 60 seconds of each block. The left chart is the chosen activity on all three axes, the right compares the three activities on Z. Shaking has a peak near 5 Hz, walking near 1.5 Hz, and standing still has no peak of its own, just the low-frequency drift of a body holding still. The vertical axis is logarithmic, with anything below 1e-4 clipped to the floor.

![Power spectral density of the Z axis per activity](screenshot-psd.png)

**Class separation.** All 539 windows plotted on any two of the engineered features, coloured by activity, with the chosen activity highlighted, plus a box plot of the horizontal feature per activity. On `acc_z_std` against `mag_mean` the three activities sit in three separate clusters.

![Class separation of the 539 windows](screenshot-separation.png)

**The labels, and where they are noisy.** How often the sample-level `label` column agrees with the activity its block is actually recording, per subject and per activity. It is 97.7% to 98.4%, so the labels flip to another activity for 47 to 70 samples out of every 3,000 even in the middle of a steady block.

![Label agreement per subject and activity](screenshot-label-agreement.png)

## Data

| File | What it holds |
|---|---|
| `imu_samples_raw.csv` | 27,710 rows: `timestamp, subject, acc_x, acc_y, acc_z, label`. The same ten minutes, with 525 repeated timestamps. |
| `imu_samples.csv` | 27,000 rows: `datetime, timestamp, subject, acc_x, acc_y, acc_z, label`, one row per timestamp, 9,000 samples per subject at 50 Hz. |
| `imu_windows.npy` | `(539, 100, 3)` float64: the signals cut into 539 windows of 100 samples on the three axes. |
| `window_labels.npy` | `(539,)` labels, one per window: `still`, `walk`, `shake`. |
| `imu_messy_data.csv` | 539 rows and 50 feature columns plus `label`: mean, std, min, max, range, SMA, energy, RMS and zero-crossing rate per axis, magnitude statistics, and per-axis spectral features (dominant frequency, spectral energy and entropy, and power in the 0-2, 2-5, 5-10 and 10-25 Hz bands). |
| `app.py` | The Streamlit explorer. Reads the four files above, nothing else. |

Labels are close to balanced: 180 windows of walking, 180 of shaking, 179 of standing still.

Each subject's recording is three clean 60-second blocks in the same order, still then walk then shake, which is what the agreement table in the app checks block by block.

## Analysis stages

**1. Normalisation.** The raw X/Y/Z traces next to three ways of scaling them: global z-score, min-max, and standardisation per subject. Min-max squeezes all three axes into a narrow band between about 0.40 and 0.65, while the two z-score variants keep the burst near 10:00:23 clearly readable.

![Normalisation approaches compared](stage1_normalization_comparison.png)

**2. Class separation.** The standard deviation of the Z axis alone already separates the three activities: standing still sits lowest, walking in the middle, shaking well above both.

![Class separation by Acc Z standard deviation](stage2_class_separation.png)

**3. Frequency content.** Power spectral density of the Z axis per activity. Shaking peaks near 5 Hz, walking near 1.5 Hz, and standing still shows no clear peak at all, which is what makes the spectral features worth computing.

![Power spectral density by activity](stage3_psd_by_activity.png)

**4. Single best feature.** Of the engineered features, the mean magnitude separates the three activities with the least overlap between groups.

![Best feature separation by magnitude mean](stage4_best_feature.png)

**5. Feature correlation.** The first 15 features are heavily correlated with each other: the per-axis statistics move together, which matters before any model is fitted.

![Correlation between the first 15 features](stage5_feature_correlation.png)

## More figures

The repo also holds `task3_3_subject_variability.png`, `task3_4_label_noise_inspection.png`, `task4_1_normalization.png`, `task5_1_separation.png`, `task5_2_psd.png`, `task5_3_best_feature.png` and `task5_3_correlation.png`.

## What the data will not do

- **The windows are standardised, not raw m/s².** `imu_windows.npy` has a mean of 0 and a standard deviation of 1 on each axis. Index for index the windows are the 100-sample stretches of `imu_samples.csv` stepped by 50 (window 0 is rows 0-99, window 538 is rows 26900-26999), but the stored values are a rescaled copy of those rows, not the original accelerations. Correlating each window back against the CSV gives about 0.99 per axis. Use the CSV when absolute m/s² matters, as the raw traces and the PSD in the app do.
- **The windows carry no subject column.** `imu_windows.npy` and `window_labels.npy` are labelled by activity only, so anything computed on the windows alone can compare activities but cannot hold a subject out or say which subject a window came from. The app gets subject-specific views by going through the CSV, which does have a subject column.
- **The sample-level labels are noisy.** Between 1.6% and 2.3% of samples carry the wrong label as single-sample flips inside an otherwise steady block, so the labels agree with the block 97.7% to 98.4% of the time. The window labels are much cleaner: they match the majority label of their own 100 samples on 538 of the 539 windows, and the one difference is a window that straddles the walk/shake boundary with exactly 50 samples of each. Window labels are the ones to train on.
- **Three subjects, one device, one session each.** Nothing here says how the three activities look on another person, another phone, or another mounting position, and there is no separate test recording.

## What is not here

The scripts that produced the arrays and figures are not in the repository, so the figures cannot be regenerated from the repo alone. `app.py` is the one piece of code here, and it only reads the data files.

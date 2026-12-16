<div align="center">

# IMU Activity Data

Accelerometer readings from three subjects doing three activities, and the analysis figures that separate them.

![activities](https://img.shields.io/badge/activities-still%20%7C%20walk%20%7C%20shake-F58518?style=flat-square)
![subjects](https://img.shields.io/badge/subjects-3-54A24B?style=flat-square)
![samples](https://img.shields.io/badge/samples-27%2C000-4C78A8?style=flat-square)
![windows](https://img.shields.io/badge/windows-539-E45756?style=flat-square)

</div>

![Class separation by accelerometer Z standard deviation](stage2_class_separation.png)

## What this is

Three subjects wore an accelerometer and performed three activities: standing still, walking, and shaking the device. The repo holds the readings, the windowed arrays cut from them, a feature table built on those windows, and the figures from the analysis.

The data is accelerometer only, X, Y and Z in m/s². There is no gyroscope or magnetometer in it.

## Data

| File | What it holds |
|---|---|
| `imu_samples_raw.csv` | 27,710 rows: `timestamp, subject, acc_x, acc_y, acc_z, label`. The same ten minutes, with 525 repeated timestamps. |
| `imu_samples.csv` | 27,000 rows: `datetime, timestamp, subject, acc_x, acc_y, acc_z, label`, one row per timestamp, 9,000 samples per subject. |
| `imu_windows.npy` | `(539, 100, 3)` float64: the signals cut into 539 windows of 100 samples on the three axes. |
| `window_labels.npy` | `(539,)` labels, one per window: `still`, `walk`, `shake`. |
| `imu_messy_data.csv` | 539 rows and 50 feature columns plus `label`: mean, std, min, max, range, SMA, energy, RMS and zero-crossing rate per axis, magnitude statistics, and per-axis spectral features (dominant frequency, spectral energy and entropy, and power in the 0-2, 2-5, 5-10 and 10-25 Hz bands). |

Labels are close to balanced: 180 windows of walking, 180 of shaking, 179 of standing still.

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

## What is not here

The scripts that produced the arrays and figures are not in the repository, so nothing here can be regenerated from the repo alone. The figures are the record of the analysis.

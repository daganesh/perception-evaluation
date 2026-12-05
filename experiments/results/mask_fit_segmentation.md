# Mask-overlap fit: segmentation quality and self-confirmation (`comb_proj`)

IoU against the proxy mask (projected true prism less nearer true prisms and the person cylinder). "Pull": IoU of the mask with the previous estimate minus with the truth.

## `identity`: views where the projected start was used, by the state of the previous estimate

| previous estimate / object | n | iou_box_median | iou_proj_median | iou_box_mean | iou_proj_mean | proj_better_by_0.05 | proj_worse_by_0.05 | box_below_0.5 | proj_below_0.5 | mask_change_median | pull_box_mean | pull_proj_mean |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| right | 691 | 0.828 | 0.836 | 0.808 | 0.832 | 112 | 20 | 14 | 8 | 0.004 | 0.036 | 0.037 |
| wrong_position | 64 | 0.744 | 0.819 | 0.703 | 0.785 | 29 | 5 | 1 | 0 | 0.134 | 0.048 | 0.040 |
| wrong_yaw | 35 | 0.838 | 0.854 | 0.795 | 0.841 | 7 | 1 | 1 | 0 | 0.004 | 0.007 | 0.005 |
| all projected | 790 | 0.825 | 0.834 | 0.799 | 0.829 | 148 | 26 | 16 | 8 | 0.004 | 0.035 | 0.036 |
| back_2 | 126 | 0.812 | 0.813 | 0.814 | 0.803 | 2 | 13 | 0 | 0 | 0.004 | 0.025 | 0.026 |
| back_3 | 117 | 0.826 | 0.831 | 0.805 | 0.818 | 19 | 1 | 3 | 3 | 0.002 | 0.070 | 0.075 |
| row_2 | 109 | 0.917 | 0.923 | 0.882 | 0.890 | 8 | 4 | 1 | 1 | 0.003 | 0.019 | 0.019 |
| row_3 | 115 | 0.851 | 0.867 | 0.825 | 0.843 | 17 | 2 | 2 | 1 | 0.005 | -0.028 | -0.032 |
| row_5 | 75 | 0.860 | 0.875 | 0.838 | 0.860 | 8 | 2 | 1 | 0 | 0.003 | -0.005 | -0.006 |
| row_6 | 101 | 0.594 | 0.820 | 0.631 | 0.805 | 78 | 2 | 6 | 0 | 0.309 | 0.058 | 0.057 |
| side_1 | 14 | 0.790 | 0.868 | 0.778 | 0.830 | 4 | 0 | 0 | 0 | 0.005 | 0.060 | 0.069 |
| side_2 | 50 | 0.853 | 0.855 | 0.852 | 0.854 | 1 | 0 | 0 | 0 | 0.002 | 0.082 | 0.083 |
| side_3 | 83 | 0.814 | 0.817 | 0.760 | 0.770 | 11 | 2 | 3 | 3 | 0.005 | 0.088 | 0.087 |

Fallbacks to the box start: box_disagrees (previous right): 26, box_disagrees (previous wrong_position): 7, box_disagrees (previous wrong_yaw): 13, few_visible_pixels (previous right): 15, few_visible_pixels (previous wrong_position): 1, first_box (previous None): 9

### `identity`: does one view's mask prefer the truth to the it000 box fit of that time?

| object | views | IoU with truth (median) | IoU with it000 (median) | truth higher | views with it000 > 10 cm off | truth higher there |
|---|---|---|---|---|---|---|
| back_2 | 127 | 0.817 | 0.824 | 23% | 28 | 18% |
| back_3 | 126 | 0.843 | 0.900 | 2% | 32 | 6% |
| row_2 | 110 | 0.923 | 0.891 | 66% | 17 | 100% |
| row_3 | 122 | 0.876 | 0.819 | 82% | 79 | 77% |
| row_5 | 97 | 0.916 | 0.898 | 66% | 63 | 56% |
| row_6 | 123 | 0.833 | 0.872 | 16% | 73 | 16% |
| side_1 | 15 | 0.860 | 0.746 | 67% | 9 | 100% |
| side_2 | 51 | 0.855 | 0.920 | 8% | 0 | - |
| side_3 | 90 | 0.822 | 0.900 | 12% | 7 | 14% |

## `noise_s0`: views where the projected start was used, by the state of the previous estimate

| previous estimate / object | n | iou_box_median | iou_proj_median | iou_box_mean | iou_proj_mean | proj_better_by_0.05 | proj_worse_by_0.05 | box_below_0.5 | proj_below_0.5 | mask_change_median | pull_box_mean | pull_proj_mean |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| right | 441 | 0.823 | 0.830 | 0.792 | 0.819 | 81 | 16 | 15 | 8 | 0.006 | 0.030 | 0.031 |
| wrong_position | 76 | 0.825 | 0.829 | 0.793 | 0.809 | 11 | 5 | 2 | 0 | 0.002 | 0.058 | 0.060 |
| wrong_yaw | 54 | 0.857 | 0.867 | 0.798 | 0.842 | 7 | 1 | 3 | 0 | 0.006 | -0.001 | -0.000 |
| all projected | 571 | 0.825 | 0.831 | 0.792 | 0.820 | 99 | 22 | 20 | 8 | 0.005 | 0.031 | 0.032 |
| back_2 | 92 | 0.808 | 0.812 | 0.805 | 0.800 | 6 | 8 | 0 | 0 | 0.005 | 0.030 | 0.030 |
| back_3 | 82 | 0.828 | 0.829 | 0.809 | 0.820 | 10 | 1 | 2 | 1 | 0.002 | 0.067 | 0.072 |
| row_2 | 82 | 0.909 | 0.920 | 0.875 | 0.885 | 7 | 0 | 1 | 1 | 0.003 | 0.023 | 0.023 |
| row_3 | 87 | 0.850 | 0.857 | 0.814 | 0.826 | 11 | 4 | 3 | 3 | 0.003 | -0.016 | -0.017 |
| row_5 | 55 | 0.865 | 0.876 | 0.823 | 0.855 | 5 | 2 | 2 | 0 | 0.006 | 0.003 | 0.003 |
| row_6 | 69 | 0.592 | 0.804 | 0.620 | 0.768 | 49 | 5 | 9 | 2 | 0.305 | 0.035 | 0.036 |
| side_1 | 9 | 0.762 | 0.851 | 0.769 | 0.807 | 2 | 0 | 0 | 0 | 0.010 | 0.032 | 0.040 |
| side_2 | 36 | 0.851 | 0.852 | 0.842 | 0.846 | 1 | 0 | 0 | 0 | 0.003 | 0.056 | 0.060 |
| side_3 | 59 | 0.805 | 0.814 | 0.749 | 0.764 | 8 | 2 | 3 | 1 | 0.005 | 0.069 | 0.070 |

Fallbacks to the box start: box_disagrees (previous right): 15, box_disagrees (previous wrong_position): 4, box_disagrees (previous wrong_yaw): 16, few_visible_pixels (previous right): 6, few_visible_pixels (previous wrong_position): 1, few_visible_pixels (previous wrong_yaw): 4, first_box (previous None): 9

### `noise_s0`: does one view's mask prefer the truth to the it000 box fit of that time?

| object | views | IoU with truth (median) | IoU with it000 (median) | truth higher | views with it000 > 10 cm off | truth higher there |
|---|---|---|---|---|---|---|
| back_2 | 93 | 0.820 | 0.819 | 48% | 10 | 60% |
| back_3 | 87 | 0.839 | 0.902 | 2% | 66 | 3% |
| row_2 | 83 | 0.921 | 0.909 | 53% | 4 | 50% |
| row_3 | 92 | 0.859 | 0.823 | 72% | 84 | 70% |
| row_5 | 73 | 0.912 | 0.899 | 58% | 72 | 58% |
| row_6 | 87 | 0.828 | 0.838 | 39% | 38 | 45% |
| side_1 | 10 | 0.854 | 0.771 | 70% | 7 | 100% |
| side_2 | 37 | 0.848 | 0.891 | 32% | 3 | 100% |
| side_3 | 64 | 0.820 | 0.861 | 12% | 18 | 17% |

## `later_start_a`: views where the projected start was used, by the state of the previous estimate

| previous estimate / object | n | iou_box_median | iou_proj_median | iou_box_mean | iou_proj_mean | proj_better_by_0.05 | proj_worse_by_0.05 | box_below_0.5 | proj_below_0.5 | mask_change_median | pull_box_mean | pull_proj_mean |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| right | 400 | 0.826 | 0.829 | 0.810 | 0.829 | 57 | 19 | 8 | 6 | 0.003 | 0.035 | 0.036 |
| wrong_position | 23 | 0.825 | 0.830 | 0.752 | 0.737 | 2 | 3 | 3 | 4 | 0.009 | 0.018 | 0.012 |
| wrong_yaw | 64 | 0.837 | 0.844 | 0.784 | 0.836 | 19 | 1 | 0 | 0 | 0.010 | 0.013 | 0.005 |
| all projected | 487 | 0.826 | 0.831 | 0.804 | 0.826 | 78 | 23 | 11 | 10 | 0.004 | 0.031 | 0.030 |
| back_2 | 85 | 0.814 | 0.814 | 0.820 | 0.820 | 2 | 2 | 0 | 0 | 0.002 | 0.028 | 0.028 |
| back_3 | 76 | 0.828 | 0.830 | 0.809 | 0.811 | 2 | 1 | 3 | 3 | 0.001 | 0.083 | 0.084 |
| row_2 | 77 | 0.909 | 0.917 | 0.871 | 0.883 | 7 | 1 | 1 | 1 | 0.004 | 0.032 | 0.033 |
| row_3 | 77 | 0.877 | 0.878 | 0.850 | 0.850 | 8 | 5 | 0 | 2 | 0.003 | -0.049 | -0.050 |
| row_5 | 44 | 0.853 | 0.854 | 0.831 | 0.846 | 5 | 1 | 0 | 0 | 0.004 | -0.014 | -0.019 |
| row_6 | 64 | 0.602 | 0.781 | 0.644 | 0.771 | 42 | 10 | 5 | 1 | 0.231 | 0.058 | 0.061 |
| side_2 | 12 | 0.899 | 0.897 | 0.871 | 0.870 | 0 | 0 | 0 | 0 | 0.003 | 0.035 | 0.038 |
| side_3 | 52 | 0.814 | 0.825 | 0.760 | 0.777 | 12 | 3 | 2 | 3 | 0.005 | 0.082 | 0.075 |

Fallbacks to the box start: box_disagrees (previous right): 13, box_disagrees (previous wrong_position): 10, box_disagrees (previous wrong_yaw): 16, few_visible_pixels (previous right): 7, few_visible_pixels (previous wrong_position): 1, few_visible_pixels (previous wrong_yaw): 7, first_box (previous None): 10

### `later_start_a`: does one view's mask prefer the truth to the it000 box fit of that time?

| object | views | IoU with truth (median) | IoU with it000 (median) | truth higher | views with it000 > 10 cm off | truth higher there |
|---|---|---|---|---|---|---|
| back_2 | 86 | 0.814 | 0.812 | 48% | 5 | 80% |
| back_3 | 86 | 0.829 | 0.885 | 7% | 30 | 20% |
| row_2 | 78 | 0.917 | 0.913 | 56% | 38 | 63% |
| row_3 | 85 | 0.880 | 0.810 | 98% | 78 | 97% |
| row_5 | 64 | 0.913 | 0.853 | 75% | 38 | 61% |
| row_6 | 83 | 0.840 | 0.899 | 10% | 25 | 12% |
| side_2 | 14 | 0.897 | 0.774 | 93% | 13 | 100% |
| side_3 | 55 | 0.831 | 0.895 | 16% | 5 | 100% |


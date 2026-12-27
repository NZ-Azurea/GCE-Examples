# Tiny CPU regression

A real, deterministic, one-node linear regression with no
GPU, downloads, dataset, or third-party Python packages. Eighty gradient steps
learn `y ≈ 2x + 1` from 41 noisy samples. This is a learning example, not a
benchmark or a general ML framework.

In GCE, use **File → Open project folder…** and select this directory. Enable local editing, then open **Project setup → Python/uv**
and choose **Prepare environment** (Python 3.12+ and uv). Approve the declared
local Python process when prompted. Choose **Run project** with the defaults
`epochs=80`, `learning_rate=0.1`. The callable returns the learned slope,
intercept and mean squared error (MSE).

Open the **train** node's observations. Its **Graph** tab contains 80 real `loss`
measurements; **Logs** has the epoch values. The prepared **predictions** view
uses GCE's supplied matrix visualizer: columns are input x, observed target and
learned prediction. Lower `epochs` (for example 3) and rerun to see an underfit
model. There is no artificial training delay. Finished observations remain
available for inspection.

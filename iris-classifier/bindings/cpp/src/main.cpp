#include <pybind11/numpy.h>
#include <cmath>
#include <stdexcept>

namespace py = pybind11;
using Matrix = py::array_t<double, py::array::c_style | py::array::forcecast>;

// Fit on train only. Return fresh arrays so the raw split stays reusable.
py::tuple standardize(Matrix train, Matrix test) {
    auto x = train.unchecked<2>();
    auto y = test.unchecked<2>();
    const auto n = x.shape(0), cols = x.shape(1);
    if (!n || !cols || cols != y.shape(1))
        throw std::invalid_argument("Expected nonempty training data and matching feature counts");
    Matrix a({n, cols}), b({y.shape(0), cols});
    auto tr = a.mutable_unchecked<2>();
    auto te = b.mutable_unchecked<2>();
    for (py::ssize_t j = 0; j < cols; ++j) {
        double mean = 0, variance = 0;
        for (py::ssize_t i = 0; i < n; ++i) mean += x(i,j);
        mean /= n;
        for (py::ssize_t i = 0; i < n; ++i) {
            double delta = x(i,j) - mean;
            variance += delta * delta;
        }
        const double scale = variance > 0 ? std::sqrt(variance / n) : 1.0;
        for (py::ssize_t i = 0; i < n; ++i) tr(i,j) = (x(i,j) - mean) / scale;
        for (py::ssize_t i = 0; i < y.shape(0); ++i) te(i,j) = (y(i,j) - mean) / scale;
    }
    return py::make_tuple(a, b);
}

PYBIND11_MODULE(iris_scaler, m) {
    m.def("standardize", &standardize);
}

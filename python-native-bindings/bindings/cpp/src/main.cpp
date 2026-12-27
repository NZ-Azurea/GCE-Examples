#include <pybind11/pybind11.h>

PYBIND11_MODULE(cpp_math, m) {
    m.def("increment", [](int value) { return value + 1LL; });
}

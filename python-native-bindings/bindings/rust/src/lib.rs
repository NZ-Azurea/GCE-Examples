use pyo3::prelude::*;

#[pymodule]
mod rust_math {
    use pyo3::prelude::*;

    #[pyfunction]
    fn double(value: i32) -> i64 {
        i64::from(value) * 2
    }
}

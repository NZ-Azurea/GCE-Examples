#[no_mangle]
pub extern "C" fn native_double(value: u32) -> u32 {
    value.wrapping_mul(2)
}

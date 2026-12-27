#include <cstdint>

extern "C" {
#ifdef _WIN32
__declspec(dllexport)
#endif
std::uint32_t native_increment(std::uint32_t value) {
    return value + std::uint32_t{1};
}
}

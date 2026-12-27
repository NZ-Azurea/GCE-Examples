#include <cstdint>
#include <iostream>

extern "C" std::uint32_t native_double(std::uint32_t value);
extern "C" std::uint32_t native_increment(std::uint32_t value);

int main() {
    const auto doubled = native_double(21);
    const auto incremented = native_increment(doubled);
    if (doubled != 42 || incremented != 43) {
        std::cerr << "Expected 21 -> 42 -> 43; got 21 -> " << doubled << " -> "
                  << incremented << '\n';
        return 1;
    }
    std::cout << "21 -> " << doubled << " -> " << incremented << '\n';
}

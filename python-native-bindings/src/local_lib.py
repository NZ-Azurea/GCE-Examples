import rust_math
import cpp_math

def rust_double(value: str) -> str: return str(rust_math.double(int(value)))

def cpp_increment(value: str) -> str: return str(cpp_math.increment(int(value)))

# C and C++

**Do:** RAII for everything owned; `unique_ptr` by default, raw pointers only observe; rule of zero; `span`, `string_view`, `optional`, `variant`; `const`, `constexpr`, `enum class`, `[[nodiscard]]`; strong types; exceptions or expected, one policy.

**Traps**
- Dangling: view or reference to a temporary, iterator after change, lambda capturing by reference outliving scope, `c_str()` kept; use after move; double free; missing virtual destructor; slicing.
- Out of bounds, off by one, signed overflow, narrowing, unsigned wrap in loops, uninitialised values, aliasing and alignment, shifting too far: undefined behaviour.
- Data race; lock order; unlocking on exception (use `scoped_lock`); condition variable without predicate; detached threads; static destruction order.
- `strcpy`, `sprintf`, `gets`, unchecked `memcpy` sizes, integer overflow in allocation size, format strings from outside, `system()`; secrets not wiped.
- `using namespace` in headers; macros where constexpr does; include cycles; ODR breaks; throwing destructors; catching by value.
- Copies in hot paths; `shared_ptr` by habit; allocation in loops; false sharing.

**Tests:** GoogleTest or Catch2; sanitizers on in tests (address, undefined, thread); fuzz parsers; death tests sparingly.
**Check:** warnings as errors (`-Wall -Wextra -Wpedantic -Wconversion`), clang-tidy, clang-format, ASan/UBSan/TSan runs, CTest.

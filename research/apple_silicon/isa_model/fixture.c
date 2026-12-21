#include <stdint.h>

extern uint64_t rattle_isa_arithmetic_fixture(void);

int main(void) {
    return rattle_isa_arithmetic_fixture() == UINT64_C(42) ? 0 : 1;
}

#include <stdint.h>

#if defined(_WIN32)
#define EXPORT __declspec(dllexport)
#else
#define EXPORT
#endif

/* Volumes synthétiques en m³, sans arrondi flottant à la frontière C/Python. */
EXPORT int64_t volume_mesure(int64_t secteur, int64_t jour)
{
    return 940 + (secteur * 37 + jour * 23) % 420;
}

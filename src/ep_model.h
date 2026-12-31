#ifndef EP_MODEL_H
#define EP_MODEL_H

#include <ctype.h>

/* Business models (EB series, PowerLite) lack the home cinema picture modes. The product name is %1INF2, for example
 * "EPSON QB1000B/QB1000W". Any other name, or none, is taken as a model with every mode: the projector refuses what it lacks.
 * The home models of the US are also called "PowerLite Home Cinema" and "PowerLite Pro Cinema": a name with CINEMA is not a business model. */
static int model_is_business(const char *name) {
    char n[48];
    size_t o = 0;
    for (const char *p = name; *p && o < sizeof(n) - 1; p++)
        if (isalnum((unsigned char)*p)) n[o++] = (char)toupper((unsigned char)*p);
    n[o] = '\0';
    const char *m = strncmp(n, "EPSON", 5) == 0 ? n + 5 : n;
    if (strstr(n, "CINEMA")) return 0;
    return (m[0] == 'E' && m[1] == 'B' && m[2] != 'H') || strncmp(m, "POWERLITE", 9) == 0 || strncmp(m, "BRIGHTLINK", 10) == 0;
}

static int model_offers(int business, const cmode_t *m) {
    return !(business && m->home_only);
}

#endif

#include <stdio.h>
#include "config.h"

#define MAX_USERS 64
#define VERSION "1.2"
#define SQUARE(x) ((x) * (x))
#define LOG(fmt, ...) printf("[log] " fmt "\n", __VA_ARGS__)

#ifdef USE_FAST_PATH
static int compute(int n) { return SQUARE(n); }
#else
static int compute(int n) { int s = 0; for (int i = 0; i < n; i++) s += i; return s; }
#endif

#if defined(_WIN32)
int platform_id(void) { return 1; }
#elif defined(__linux__)
int platform_id(void) { return 2; }
#else
int platform_id(void) { return 0; }
#endif

static const int RETRY_LIMIT = 3;
enum color { RED, GREEN = 5, BLUE };
typedef struct { int id; char name[MAX_USERS]; } user_t;
union value { int i; float f; };
int global_counter = 0;

int classify(int x) {
    if (x > RETRY_LIMIT) { return compute(x); }
    else if (x == 0) { return platform_id(); }
    else { LOG("small %d", x); return -1; }
}

int main(void) { user_t u = {1, "a"}; return classify(u.id) + SQUARE(2); }

/* imbe_ota.c - decode OTA P25 Phase-1 IMBE voice frames to PCM via mbelib.
 *
 * Reads deinterleaved IMBE frames from stdin (or a file given as argv[1]):
 * each frame is 8*23 = 184 bytes, value 0/1, imbe_fr[8][23] row-major
 * (the 8 code vectors; unused cells 0).  mbelib does C0 Golay, PN
 * descramble, Golay/Hamming ECC and IMBE synthesis internally.
 *
 * Writes signed 16-bit mono PCM @8000 Hz to stdout (160 samples/frame),
 * and one line to stderr:  QUALITY <total_frames> <bad_frames>
 * where a frame is "bad" when errs2 > 5 (matches the Python Rule #1 gate)
 * or mbelib flagged a repeat/mute (err_str non-empty).  The caller turns
 * bad/total into bad_frac to mute a too-weak key-up (project Rule #1).
 *
 * Build: see "Build imbe_ota.bat".  One key-up = one run (fresh mbe_parms),
 * same independence the Python decoder had (a fresh decoder per call).
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "mbelib/mbelib.h"

int main(int argc, char **argv) {
    FILE *f = stdin;
    if (argc >= 2 && strcmp(argv[1], "-") != 0) {
        f = fopen(argv[1], "rb");
        if (!f) { perror("open"); return 1; }
    }
#ifdef _WIN32
    /* binary stdio so Windows doesn't mangle 0x0A/0x0D in the byte streams */
    extern int _setmode(int, int);
    _setmode(0 /*stdin*/, 0x8000 /*_O_BINARY*/);
    _setmode(1 /*stdout*/, 0x8000 /*_O_BINARY*/);
#endif
    mbe_parms cur, prev, penh;
    mbe_initMbeParms(&cur, &prev, &penh);

    char imbe_fr[8][23];
    char imbe_d[88];
    short aout[160];
    int errs = 0, errs2 = 0;
    char errstr[256];
    unsigned char buf[8 * 23];
    long nframes = 0, nbad = 0;

    while (fread(buf, 1, sizeof(buf), f) == sizeof(buf)) {
        for (int r = 0; r < 8; r++)
            for (int c = 0; c < 23; c++)
                imbe_fr[r][c] = (char)(buf[r * 23 + c] & 1);
        errstr[0] = 0;
        mbe_processImbe7200x4400Frame(aout, &errs, &errs2, errstr,
                                      imbe_fr, imbe_d, &cur, &prev, &penh, 3);
        if (strchr(errstr, 'R')) nbad++;   /* 'R' = mbelib bad/repeat = Python (bad||errs2>5) */
        fwrite(aout, sizeof(short), 160, stdout);
        nframes++;
    }
    if (f != stdin) fclose(f);
    fflush(stdout);
    fprintf(stderr, "QUALITY %ld %ld\n", nframes, nbad);
    return 0;
}

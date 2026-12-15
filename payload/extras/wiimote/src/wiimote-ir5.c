#define _GNU_SOURCE
#include <dlfcn.h>
#include <stddef.h>
#include <string.h>
#include <unistd.h>

/* Cemu SDL3 HID output report: 0x16, flags, 24-bit address, length, data.
 * Only replace Cemu's exact standard IR sensitivity register writes.
 * Keep the rumble flag, padding and all unrelated reports intact. */
int SDL_hid_write(void *dev, const unsigned char *data, size_t length)
{
    typedef int (*write_fn)(void *, const unsigned char *, size_t);
    write_fn next = (write_fn)dlsym(RTLD_NEXT, "SDL_hid_write");
    if (!next) return -1;
    static const unsigned char old1[] = {2,0,0,0x71,1,0,0xaa,0,0x64};
    static const unsigned char new1[] = {7,0,0,0x71,1,0,0x72,0,0x20};
    static const unsigned char old2[] = {0x63,3};
    static const unsigned char new2[] = {0x1f,3};
    unsigned char packet[22];
    const unsigned char *replacement = NULL;
    size_t count = 0;
    if (data && length == sizeof(packet) && data[0] == 0x16 &&
        (data[1] & 0xfe) == 0x04 && data[2] == 0xb0 && data[3] == 0) {
        if (data[4] == 0 && data[5] == sizeof(old1) &&
            !memcmp(data+6, old1, sizeof(old1))) {
            replacement = new1; count = sizeof(new1);
        } else if (data[4] == 0x1a && data[5] == sizeof(old2) &&
                   !memcmp(data+6, old2, sizeof(old2))) {
            replacement = new2; count = sizeof(new2);
        }
    }
    if (!replacement) return next(dev, data, length);
    memcpy(packet, data, length);
    memcpy(packet+6, replacement, count);
    int result = next(dev, packet, length);
    if (result >= 0) {
        static const char msg1[] = "[wiiu-ir5] IR level 5 block 1 sent\n";
        static const char msg2[] = "[wiiu-ir5] IR level 5 block 2 sent\n";
        if (count == sizeof(new1)) (void)write(2, msg1, sizeof(msg1)-1);
        else (void)write(2, msg2, sizeof(msg2)-1);
    }
    return result;
}

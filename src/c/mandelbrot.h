#define MANDELBROT_H

#include <stdint.h>

void mandelbrot_render(
    uint8_t *rgb_buffer,
    int width,
    int height,
    double center_x,
    double center_y,
    double scale,
    int max_iterations
);

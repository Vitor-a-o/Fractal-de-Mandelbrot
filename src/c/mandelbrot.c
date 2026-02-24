#include "mandelbrot.h"

#include <math.h>
#include <stddef.h>

/* Converte a razão de iteração em uma paleta RGB contínua. */
static void iteration_to_color(int iter, int max_iter, uint8_t *r, uint8_t *g, uint8_t *b) {
    if (iter >= max_iter) {
        *r = 0;
        *g = 0;
        *b = 0;
        return;
    }

    const double t = (double)iter / (double)max_iter;
    const double inv_t = 1.0 - t;

    *r = (uint8_t)(9.0 * inv_t * t * t * t * 255.0);
    *g = (uint8_t)(15.0 * inv_t * inv_t * t * t * 255.0);
    *b = (uint8_t)(8.5 * inv_t * inv_t * inv_t * t * 255.0);
}

void mandelbrot_render(
    uint8_t *rgb_buffer,
    int width,
    int height,
    double center_x,
    double center_y,
    double scale,
    int max_iterations
) {
    if (rgb_buffer == NULL || width <= 0 || height <= 0 || max_iterations <= 0 || scale <= 0.0) {
        return;
    }

    const double aspect_ratio = (double)width / (double)height;
    const double half_width = scale;
    const double half_height = scale / aspect_ratio;

    const double min_re = center_x - half_width;
    const double max_re = center_x + half_width;
    const double min_im = center_y - half_height;
    const double max_im = center_y + half_height;

    const double width_scale = (width > 1) ? (max_re - min_re) / (double)(width - 1) : 0.0;
    const double height_scale = (height > 1) ? (max_im - min_im) / (double)(height - 1) : 0.0;

    for (int y = 0; y < height; ++y) {
        const double c_im = max_im - (double)y * height_scale;

        for (int x = 0; x < width; ++x) {
            const double c_re = min_re + (double)x * width_scale;
            double z_re = 0.0;
            double z_im = 0.0;

            int iter = 0;
            while (iter < max_iterations) {
                const double z_re_sq = z_re * z_re;
                const double z_im_sq = z_im * z_im;

                if ((z_re_sq + z_im_sq) > 4.0) {
                    break;
                }

                const double two_re_im = 2.0 * z_re * z_im;
                z_re = z_re_sq - z_im_sq + c_re;
                z_im = two_re_im + c_im;
                ++iter;
            }

            uint8_t r = 0;
            uint8_t g = 0;
            uint8_t b = 0;
            iteration_to_color(iter, max_iterations, &r, &g, &b);

            const ptrdiff_t idx = ((ptrdiff_t)y * width + x) * 3;
            rgb_buffer[idx] = r;
            rgb_buffer[idx + 1] = g;
            rgb_buffer[idx + 2] = b;
        }
    }
}

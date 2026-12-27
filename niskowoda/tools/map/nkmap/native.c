// Fast kernels for the preview renderer and the validator. Built on first use by native.py (gcc or clang, OpenMP).
#include <math.h>
#include <stdint.h>
#include <stdlib.h>
#include <string.h>
#define EXPORT __attribute__((visibility("default")))
#define MIN(a,b) ((a)<(b)?(a):(b))
#define MAX(a,b) ((a)>(b)?(a):(b))
typedef uint8_t u8; typedef uint16_t u16; typedef int32_t i32; typedef uint32_t u32;

// ---------------------------------------------------------------- light -------------------------------------------
static void spread(int sx, int sy, int sz, const u8 *op, u8 *L, i32 *q, long n) {
    long N = (long)sx * sy * sz, head = 0, cap = N; long tail = n;
    // simple ring buffer BFS, light falls by one per block
    while (n > 0) {
        i32 i = q[head]; head = (head + 1) % cap; n--;
        int l = L[i]; if (l < 2) continue;
        int x = i % sx, z = (i / sx) % sz, y = i / (sx * sz);
        int d[6][2] = {{x > 0, -1}, {x < sx - 1, 1}, {z > 0, -sx}, {z < sz - 1, sx}, {y > 0, -sx * sz}, {y < sy - 1, sx * sz}};
        for (int k = 0; k < 6; k++) if (d[k][0]) {
            i32 j = i + d[k][1];
            if (!op[j] && L[j] < l - 1) { L[j] = l - 1; if (n < cap) { q[tail] = j; tail = (tail + 1) % cap; n++; } }
        }
    }
}
EXPORT void light(int sx, int sy, int sz, const u8 *op, const u8 *emit, u8 *sky, u8 *blk) {
    long N = (long)sx * sy * sz; i32 *q = malloc(sizeof(i32) * N); long n = 0;
    memset(sky, 0, N); memset(blk, 0, N);
    for (int z = 0; z < sz; z++) for (int x = 0; x < sx; x++)
        for (int y = sy - 1; y >= 0; y--) { long i = ((long)y * sz + z) * sx + x; if (op[i]) break; sky[i] = 15; }
    for (long i = 0; i < N; i++) if (sky[i] == 15) {
        int x = i % sx, z = (i / sx) % sz; int edge = 0;
        if (x > 0 && sky[i - 1] < 14 && !op[i - 1]) edge = 1; if (x < sx - 1 && sky[i + 1] < 14 && !op[i + 1]) edge = 1;
        if (z > 0 && sky[i - sx] < 14 && !op[i - sx]) edge = 1; if (z < sz - 1 && sky[i + sx] < 14 && !op[i + sx]) edge = 1;
        if (edge) q[n++] = i;
    }
    spread(sx, sy, sz, op, sky, q, n);
    n = 0; for (long i = 0; i < N; i++) if (emit[i]) { blk[i] = emit[i]; q[n++] = i; }
    spread(sx, sy, sz, op, blk, q, n);
    free(q);
}

// ---------------------------------------------------------------- render ------------------------------------------
typedef struct { float o[3], u[3], v[3], n[3], t0[2], tu[2], tv[2], uu, vv, tint[3]; i32 tex, shade; } Quad;     // 25 floats-ish
typedef struct { i32 kind, start, count, alpha; } Model;   // kind 0 empty 1 cube (6 quads: d u n s w e) 2 quads 3 fluid
typedef struct {
    i32 sx, sy, sz, x0, y0, z0;
    const u16 *a; const i32 *vstart, *vcount; const Model *m; const Quad *q; const u8 *tex; const u8 *op, *sky, *blk;
    float sky_top[3], sky_hor[3], fog[3]; float fog0, fog1, bright, ambient, sun[3], sun_amt;
    i32 nbox; const float *box;      // nbox * 10: min xyz, max xyz, rgba
} Scene;
static inline u32 h3(int x, int y, int z) { u32 h = (u32)x * 374761393u + (u32)y * 668265263u + (u32)z * 2147483647u; h = (h ^ (h >> 13)) * 1274126177u; return h ^ (h >> 16); }
static inline long at(const Scene *s, int x, int y, int z) { return ((long)y * s->sz + z) * s->sx + x; }
static inline int in(const Scene *s, int x, int y, int z) { return x >= 0 && y >= 0 && z >= 0 && x < s->sx && y < s->sy && z < s->sz; }
static inline int opq(const Scene *s, int x, int y, int z) { return in(s, x, y, z) && s->op[at(s, x, y, z)]; }
static inline float curve(float l) { l /= 15.f; return l / (4.f - 3.f * l); }

static void shade(const Scene *s, const float p[3], const float n[3], int useshade, float out[3]) {
    int c[3], ax = fabsf(n[0]) > .7f ? 0 : fabsf(n[1]) > .7f ? 1 : fabsf(n[2]) > .7f ? 2 : -1;
    for (int i = 0; i < 3; i++) c[i] = (int)floorf(p[i] + n[i] * .02f);
    float skyl = 0, blkl = 0, ao = 1;
    if (ax >= 0) {
        int a = (ax + 1) % 3, b = (ax + 2) % 3; float fa = p[a] - c[a], fb = p[b] - c[b];
        fa = fmaxf(0, fminf(1, fa)); fb = fmaxf(0, fminf(1, fb));
        float asum = 0;
        for (int i = 0; i < 4; i++) {
            int da = (i & 1) ? 1 : -1, db = (i & 2) ? 1 : -1; float w = ((i & 1) ? fa : 1 - fa) * ((i & 2) ? fb : 1 - fb);
            int q[4][3]; for (int k = 0; k < 4; k++) memcpy(q[k], c, sizeof(int) * 3);
            q[1][a] += da; q[2][b] += db; q[3][a] += da; q[3][b] += db;
            float S = 0, B = 0, A = 0; int o1 = opq(s, q[1][0], q[1][1], q[1][2]), o2 = opq(s, q[2][0], q[2][1], q[2][2]);
            float cs = 0, cb = 0;
            for (int k = 0; k < 4; k++) {
                int o = k == 3 && o1 && o2 ? 1 : opq(s, q[k][0], q[k][1], q[k][2]);
                float sv = 15, bv = 0; if (in(s, q[k][0], q[k][1], q[k][2])) { long j = at(s, q[k][0], q[k][1], q[k][2]); sv = s->sky[j]; bv = s->blk[j]; }
                if (k == 0) { cs = sv; cb = bv; }
                if (o) { sv = cs; bv = cb; }
                S += sv; B += bv; A += o ? .2f : 1.f;
            }
            skyl += w * S / 4; blkl += w * B / 4; asum += w * A / 4;
        }
        ao = asum;
    } else if (in(s, c[0], c[1], c[2])) { long j = at(s, c[0], c[1], c[2]); skyl = s->sky[j]; blkl = s->blk[j]; } else skyl = 15;
    float f = 1;
    if (useshade) { float nx = n[0] * n[0], ny = n[1] * n[1], nz = n[2] * n[2]; f = nx * .6f + nz * .8f + ny * (n[1] > 0 ? 1.f : .5f); }
    float sk = curve(skyl) * s->bright, bl = curve(blkl);
    float L[3] = {sk + bl * 1.05f, sk + bl * .82f, sk * 1.02f + bl * .58f};
    for (int i = 0; i < 3; i++) {
        float x = L[i] + s->ambient; x = x > 1 ? 1 : x; float g = 1 - x; g = 1 - g * g * g * g; x = x * .55f + g * .45f; out[i] = x * f * ao;
    }
}

static int trace(const Scene *s, const float ro[3], const float rd[3], float tmax, float rgb[3], float *depth, int shadow) {
    // rgb gets the final colour; returns 1 when something opaque was hit
    float acc[3] = {0, 0, 0}, left = 1; float t0 = 0, t1 = tmax; int entry = -1;
    float size[3] = {s->sx, s->sy, s->sz};
    float inv[3]; for (int i = 0; i < 3; i++) inv[i] = fabsf(rd[i]) < 1e-9f ? 1e9f : 1 / rd[i];
    for (int i = 0; i < 3; i++) { float a = (0 - ro[i]) * inv[i], b = (size[i] - ro[i]) * inv[i]; if (a > b) { float q = a; a = b; b = q; } if (a > t0) { t0 = a; entry = i; } if (b < t1) t1 = b; }
    // overlay boxes: collect up to 16 hits sorted
    float bt[16]; int bi[16], nb = 0;
    if (!shadow) for (int k = 0; k < s->nbox; k++) {
        const float *b = s->box + k * 10; float a0 = 1e-3f, a1 = 1e9f;
        for (int i = 0; i < 3; i++) { float a = (b[i] - ro[i]) * inv[i], c = (b[i + 3] - ro[i]) * inv[i]; if (a > c) { float q = a; a = c; c = q; } a0 = MAX(a0, a); a1 = MIN(a1, c); }
        if (a0 < a1 && nb < 16) { int j = nb++; while (j > 0 && bt[j - 1] > a0) { bt[j] = bt[j - 1]; bi[j] = bi[j - 1]; j--; } bt[j] = a0; bi[j] = k; }
    }
    int cb = 0, hit = 0; float th = 1e9f;
#define FOG(col, t) { float f = (t - s->fog0) / (s->fog1 - s->fog0); f = f < 0 ? 0 : f > 1 ? 1 : f; for (int z_ = 0; z_ < 3; z_++) col[z_] += (s->fog[z_] - col[z_]) * f; }
#define BOXES(upto) while (cb < nb && bt[cb] < (upto) && left > .02f) { const float *b = s->box + bi[cb] * 10; float p_[3]; for (int i = 0; i < 3; i++) p_[i] = ro[i] + rd[i] * bt[cb]; \
        float g_ = 1; if (fabsf(p_[1] - b[4]) < .02f) g_ = 1.f; else if (fabsf(p_[0] - b[0]) < .02f || fabsf(p_[0] - b[3]) < .02f) g_ = .65f; else g_ = .82f; \
        float c_[3]; for (int i = 0; i < 3; i++) c_[i] = b[6 + i] * g_; FOG(c_, bt[cb]); for (int i = 0; i < 3; i++) acc[i] += left * b[9] * c_[i]; if (th > 1e8f) th = bt[cb]; left *= 1 - b[9]; cb++; }
    if (t0 < t1) {
        float t = t0 + 1e-4f; int c[3], st[3]; float tn[3], dt[3];
        for (int i = 0; i < 3; i++) {
            float p = ro[i] + rd[i] * t; c[i] = (int)floorf(p); if (c[i] < 0) c[i] = 0; if (c[i] >= (int)size[i]) c[i] = (int)size[i] - 1;
            st[i] = rd[i] > 0 ? 1 : -1; dt[i] = fabsf(inv[i]); tn[i] = ((rd[i] > 0 ? c[i] + 1 : c[i]) - ro[i]) * inv[i]; if (fabsf(rd[i]) < 1e-9f) tn[i] = 1e9f;
        }
        int ax = entry < 0 ? 1 : entry; float tc = t; u16 prev = 0;
        for (int it = 0; it < 1200 && left > .02f; it++) {
            u16 id = s->a[at(s, c[0], c[1], c[2])];
            if (id) {
                int nv = s->vcount[id]; const Model *m = &s->m[s->vstart[id] + (nv > 1 ? h3(c[0] + s->x0, c[1] + s->y0, c[2] + s->z0) % nv : 0)];
                const Quad *best = 0; float btm = 1e9f, bu = 0, bv = 0; u8 btex[4];
                if (m->kind == 1 && (it > 0 || entry >= 0)) {
                    int face = ax == 1 ? (rd[1] > 0 ? 0 : 1) : ax == 2 ? (rd[2] > 0 ? 2 : 3) : (rd[0] > 0 ? 4 : 5);
                    if (!(m->alpha && prev == id)) {
                        const Quad *q = &s->q[m->start + face]; float p[3]; for (int i = 0; i < 3; i++) p[i] = ro[i] + rd[i] * tc - c[i] - q->o[i];
                        bu = (p[0] * q->u[0] + p[1] * q->u[1] + p[2] * q->u[2]) * q->uu; bv = (p[0] * q->v[0] + p[1] * q->v[1] + p[2] * q->v[2]) * q->vv;
                        best = q; btm = tc;
                    }
                } else if (m->kind >= 1) {
                    if (m->kind == 3 && prev == id) goto next;
                    float lim = MIN(tn[0], MIN(tn[1], tn[2])) + 2e-3f; float from = tc - 2e-3f; int guard = 0;
                retry:
                    best = 0; btm = 1e9f;
                    for (int k = 0; k < m->count; k++) {
                        const Quad *q = &s->q[m->start + k]; float dn = rd[0] * q->n[0] + rd[1] * q->n[1] + rd[2] * q->n[2]; if (dn > -1e-6f) continue;
                        float d = 0; for (int i = 0; i < 3; i++) d += (q->o[i] + c[i] - ro[i]) * q->n[i]; float tt = d / dn; if (tt < from || tt > btm || tt > lim + 1.0f) continue;
                        float p[3]; for (int i = 0; i < 3; i++) p[i] = ro[i] + rd[i] * tt - c[i] - q->o[i];
                        float u = (p[0] * q->u[0] + p[1] * q->u[1] + p[2] * q->u[2]) * q->uu; if (u < -1e-4f || u > 1.0001f) continue;
                        float v = (p[0] * q->v[0] + p[1] * q->v[1] + p[2] * q->v[2]) * q->vv; if (v < -1e-4f || v > 1.0001f) continue;
                        int tx = (int)((q->t0[0] + u * q->tu[0] + v * q->tv[0]) * 16.f), ty = (int)((q->t0[1] + u * q->tu[1] + v * q->tv[1]) * 16.f);
                        const u8 *T = s->tex + ((long)q->tex * 256 + (MIN(15, MAX(0, ty))) * 16 + MIN(15, MAX(0, tx))) * 4; if (T[3] < 20) continue;
                        best = q; btm = tt; bu = u; bv = v;
                    }
                    (void)guard;
                }
                if (best) {
                    int tx = (int)((best->t0[0] + bu * best->tu[0] + bv * best->tv[0]) * 16.f), ty = (int)((best->t0[1] + bu * best->tu[1] + bv * best->tv[1]) * 16.f);
                    memcpy(btex, s->tex + ((long)best->tex * 256 + (MIN(15, MAX(0, ty))) * 16 + MIN(15, MAX(0, tx))) * 4, 4);
                    if (btex[3] >= 20) {
                        float al = m->alpha ? btex[3] / 255.f : 1.f;
                        if (shadow) { if (al > .6f) return 1; }
                        else {
                            BOXES(btm);
                            float p[3], L[3], col[3]; for (int i = 0; i < 3; i++) p[i] = ro[i] + rd[i] * btm;
                            shade(s, p, best->n, best->shade, L);
                            if (s->sun_amt > 0) { float d = best->n[0] * s->sun[0] + best->n[1] * s->sun[1] + best->n[2] * s->sun[2]; int lit = d > .01f;
                                if (lit) { float q[3], dm[3], dd; for (int i = 0; i < 3; i++) q[i] = p[i] + best->n[i] * .02f; lit = !trace(s, q, s->sun, 220, dm, &dd, 1); }
                                float k = lit ? 1 + s->sun_amt * .18f * d : 1 - s->sun_amt * .38f; L[0] *= k * (lit ? 1.03f : .96f); L[1] *= k; L[2] *= k * (lit ? .95f : 1.06f); }
                            for (int i = 0; i < 3; i++) { col[i] = btex[i] / 255.f * best->tint[i] * L[i]; }
                            FOG(col, btm);
                            for (int i = 0; i < 3; i++) acc[i] += left * al * col[i];
                            if (th > 1e8f) th = btm; left *= 1 - al; if (al >= .99f) { hit = 1; break; }
                        }
                    }
                }
            }
        next:
            prev = id;
            ax = tn[0] < tn[1] ? (tn[0] < tn[2] ? 0 : 2) : (tn[1] < tn[2] ? 1 : 2);
            tc = tn[ax]; if (tc > t1) break; c[ax] += st[ax]; tn[ax] += dt[ax];
            if (c[ax] < 0 || c[ax] >= (int)size[ax]) break;
        }
    }
    if (shadow) return 0;
    BOXES(1e9f);
    if (left > .02f && !hit) { float k = rd[1] < 0 ? 0 : powf(rd[1], .55f); for (int i = 0; i < 3; i++) acc[i] += left * (s->sky_hor[i] + (s->sky_top[i] - s->sky_hor[i]) * k); }
    for (int i = 0; i < 3; i++) rgb[i] = acc[i] > 1 ? 1 : acc[i];
    *depth = th; return hit;
}

EXPORT void render(const Scene *s, int W, int H, const float *cam /* pos3 right3 up3 fwd3 */, float tan_half, int ortho, int ss, u8 *out, float *zbuf) {
    #pragma omp parallel for schedule(dynamic, 4)
    for (int j = 0; j < H; j++) for (int i = 0; i < W; i++) {
        float sum[3] = {0, 0, 0}, dep = 1e9f;
        for (int k = 0; k < ss * ss; k++) {
            float px = ((i + ((k % ss) + .5f) / ss) / W * 2 - 1) * tan_half * W / H, py = (1 - (j + ((k / ss) + .5f) / ss) / H * 2) * tan_half;
            float ro[3], rd[3], rgb[3], d;
            if (ortho) for (int c = 0; c < 3; c++) { ro[c] = cam[c] + cam[3 + c] * px + cam[6 + c] * py; rd[c] = cam[9 + c]; }
            else { float l = 0; for (int c = 0; c < 3; c++) { ro[c] = cam[c]; rd[c] = cam[9 + c] + cam[3 + c] * px + cam[6 + c] * py; l += rd[c] * rd[c]; } l = 1 / sqrtf(l); for (int c = 0; c < 3; c++) rd[c] *= l; }
            ro[0] -= s->x0; ro[1] -= s->y0; ro[2] -= s->z0;
            trace(s, ro, rd, 2000, rgb, &d, 0); for (int c = 0; c < 3; c++) sum[c] += rgb[c]; dep = MIN(dep, d);
        }
        for (int c = 0; c < 3; c++) out[(j * W + i) * 3 + c] = (u8)(sum[c] / (ss * ss) * 255.f + .5f);
        if (zbuf) zbuf[j * W + i] = dep;
    }
}

// ---------------------------------------------------------------- collision grid, flood fill ------------------------
// Half-block grid: hx = 2*sx etc. bits: 8 half cells per block + 256 = half a block taller (fences, walls)
EXPORT void halfgrid(int sx, int sy, int sz, const u16 *a, const u16 *bits, u8 *g) {
    long X = 2 * sx, Z = 2 * sz; memset(g, 0, X * Z * 2 * sy);
    #pragma omp parallel for
    for (int y = 0; y < sy; y++) for (int z = 0; z < sz; z++) for (int x = 0; x < sx; x++) {
        u16 b = bits[a[((long)y * sz + z) * sx + x]]; if (!b) continue;
        for (int k = 0; k < 8; k++) if (b >> k & 1) g[((long)(2 * y + (k >> 2)) * Z + 2 * z + (k >> 1 & 1)) * X + 2 * x + (k & 1)] = 1;
    }
    for (int y = 0; y < sy - 1; y++) for (int z = 0; z < sz; z++) for (int x = 0; x < sx; x++) {
        u16 b = bits[a[((long)y * sz + z) * sx + x]]; if (!(b & 256)) continue;
        for (int k = 0; k < 4; k++) if (b >> (k + 4) & 1) g[((long)(2 * y + 2) * Z + 2 * z + (k >> 1 & 1)) * X + 2 * x + (k & 1)] = 1;
    }
}
// f[y][z][x] = 1 when a box of w x h x w half cells with its minimum corner there is empty (outside the world is empty)
EXPORT void freemask(int X, int Y, int Z, const u8 *g, int w, int h, u8 *f) {
    long P = (long)X * Z; u8 *t = malloc(P * Y);
    #pragma omp parallel for
    for (long c = 0; c < P; c++) { int run = 0; int last = Y + 1000; for (int y = Y - 1; y >= 0; y--) { if (g[y * P + c]) last = y; t[y * P + c] = last - y < h; } (void)run; }
    #pragma omp parallel for
    for (int y = 0; y < Y; y++) {
        u8 *q = malloc(P);
        for (int x = 0; x < X; x++) { int last = 1 << 28; for (int z = Z - 1; z >= 0; z--) { if (t[(y * (long)Z + z) * X + x]) last = z; q[(long)z * X + x] = last - z < w; } }
        for (int z = 0; z < Z; z++) { int last = 1 << 28; for (int x = X - 1; x >= 0; x--) { if (q[(long)z * X + x]) last = x; f[(y * (long)Z + z) * X + x] = !(last - x < w); } }
        free(q);
    }
    free(t);
}
typedef struct { int X, Y, Z; const u8 *f; i32 *cs; u8 *cy; long n; } Nodes;
static long find(const Nodes *N, int x, int y, int z) { long c = (long)z * N->X + x; for (i32 i = N->cs[c]; i < N->cs[c + 1]; i++) if (N->cy[i] == y) return i; return -1; }
// Walk graph of everything reachable from the seeds. step = climbable height in half cells. Returns the number of nodes;
// arrays are malloc'ed here and freed by freeptr. nodes: x,y,z half cells. edges: src,dst + cost.
EXPORT long flood(int X, int Y, int Z, const u8 *f, int step, int kill_y, int nseed, const i32 *seeds, i32 **onode, i32 **oedge, float **ocost, long *nedge, long *ndeath, i32 **odeath) {
    long P = (long)X * Z; Nodes N = {X, Y, Z, f, malloc(sizeof(i32) * (P + 1)), 0, 0};
    long n = 0;
    for (long c = 0; c < P; c++) { N.cs[c] = n; for (int y = 1; y < Y; y++) if (f[y * P + c] && !f[(y - 1) * P + c]) n++; }
    N.cs[P] = n; N.cy = malloc(n + 1); N.n = n; { long k = 0; for (long c = 0; c < P; c++) for (int y = 1; y < Y; y++) if (f[y * P + c] && !f[(y - 1) * P + c]) N.cy[k++] = y; }
    i32 *id = malloc(sizeof(i32) * n); memset(id, -1, sizeof(i32) * n);
    long cap = 1 << 20, cn = 0, ce = 0, ecap = 1 << 23, nd = 0; i32 *node = malloc(sizeof(i32) * 3 * cap), *raw = malloc(sizeof(i32) * cap); i32 *edge = malloc(sizeof(i32) * 2 * ecap); float *cost = malloc(sizeof(float) * ecap);
    i32 *death = malloc(sizeof(i32) * cap);
#define ADD(xx, yy, zz, r) { if (cn == cap) { cap *= 2; node = realloc(node, sizeof(i32) * 3 * cap); raw = realloc(raw, sizeof(i32) * cap); death = realloc(death, sizeof(i32) * cap); } node[cn * 3] = xx; node[cn * 3 + 1] = yy; node[cn * 3 + 2] = zz; raw[cn] = r; id[r] = cn++; }
    for (int s = 0; s < nseed; s++) { int x = seeds[s * 3], y = seeds[s * 3 + 1], z = seeds[s * 3 + 2]; if (x < 0 || z < 0 || x >= X || z >= Z) continue; while (y > 0 && y < Y && f[y * P + (long)z * X + x] && f[(y - 1) * P + (long)z * X + x]) y--; long r = find(&N, x, y, z); if (r >= 0 && id[r] < 0) ADD(x, y, z, r); }
    static const int DX[8] = {1, -1, 0, 0, 1, 1, -1, -1}, DZ[8] = {0, 0, 1, -1, 1, -1, 1, -1};
    for (long k = 0; k < cn; k++) {
        int x = node[k * 3], y = node[k * 3 + 1], z = node[k * 3 + 2]; int died = 0;
        for (int d = 0; d < 8; d++) {
            int nx = x + DX[d], nz = z + DZ[d]; if (nx < 0 || nz < 0 || nx >= X || nz >= Z) continue;
            long c = (long)nz * X + nx, c0 = (long)z * X + x; int up;
            for (up = 0; up <= step; up++) { if (y + up >= Y || !f[(y + up) * P + c0]) { up = step + 1; break; } if (f[(y + up) * P + c]) break; }
            if (up > step) continue;
            if (d > 3 && (!f[(y + up) * P + (long)z * X + nx] || !f[(y + up) * P + (long)nz * X + x])) continue;
            int ny = y + up; while (ny > 0 && f[(ny - 1) * P + c]) ny--;
            if (ny <= kill_y) { died = 1; continue; }
            long r = find(&N, nx, ny, nz); if (r < 0) continue;
            if (id[r] < 0) ADD(nx, ny, nz, r);
            if (ce == ecap) { ecap *= 2; edge = realloc(edge, sizeof(i32) * 2 * ecap); cost = realloc(cost, sizeof(float) * ecap); }
            edge[ce * 2] = k; edge[ce * 2 + 1] = id[r]; cost[ce++] = (d > 3 ? .70711f : .5f) + (ny < y - 2 ? .12f * (y - ny) : 0);
        }
        if (died) death[nd++] = k;
    }
    free(id); free(raw); free(N.cs); free(N.cy);
    *onode = node; *oedge = edge; *ocost = cost; *nedge = ce; *ndeath = nd; *odeath = death; return cn;
}
EXPORT void freeptr(void *p) { free(p); }

// Rays through the half grid. seg: n * 6 floats (half-cell units). out: 1 = free line of sight
EXPORT void los(int X, int Y, int Z, const u8 *g, long n, const float *seg, u8 *out) {
    #pragma omp parallel for schedule(dynamic, 256)
    for (long k = 0; k < n; k++) {
        const float *q = seg + k * 6; float d[3], tn[3], dt[3]; int c[3], e[3], st[3]; int size[3] = {X, Y, Z};
        for (int i = 0; i < 3; i++) { d[i] = q[3 + i] - q[i]; c[i] = (int)floorf(q[i]); e[i] = (int)floorf(q[3 + i]); st[i] = d[i] > 0 ? 1 : -1;
            dt[i] = fabsf(d[i]) < 1e-9f ? 1e9f : fabsf(1 / d[i]); tn[i] = fabsf(d[i]) < 1e-9f ? 1e9f : ((d[i] > 0 ? c[i] + 1 : c[i]) - q[i]) / d[i]; }
        out[k] = 1;
        for (int it = 0; it < 3000; it++) {
            if (c[0] >= 0 && c[1] >= 0 && c[2] >= 0 && c[0] < size[0] && c[1] < size[1] && c[2] < size[2] && g[((long)c[1] * Z + c[2]) * X + c[0]]) { out[k] = 0; break; }
            if (c[0] == e[0] && c[1] == e[1] && c[2] == e[2]) break;
            int a = tn[0] < tn[1] ? (tn[0] < tn[2] ? 0 : 2) : (tn[1] < tn[2] ? 1 : 2); if (tn[a] > 1) break; c[a] += st[a]; tn[a] += dt[a];
        }
    }
}

/* Hot loops of the kit: box queries, ambient occlusion, rasteriser. Compiled on first use by fast.py. */
#include <math.h>
#include <stdint.h>
#include <string.h>

/* cubes: inv = 12 doubles (3x4 world->local), lo/hi = 3 each */
static inline void tf(const double *m, const double *p, double *o) {
    for (int r = 0; r < 3; r++) o[r] = m[r*4]*p[0] + m[r*4+1]*p[1] + m[r*4+2]*p[2] + m[r*4+3];
}

/* For each point: the highest weight of a cube holding it (1 same bone, `other` else), 0 when free. */
void nk_inside(int np, const double *P, const int *self, const int *pbone, int nc, const double *inv,
               const double *lo, const double *hi, const int *cbone, const uint8_t *solid, double eps,
               double other, float *out, int *hit) {
    for (int i = 0; i < np; i++) {
        float best = 0; int h = -1;
        for (int c = 0; c < nc; c++) {
            if (!solid[c] || c == self[i]) continue;
            float w = cbone[c] == pbone[i] ? 1.f : (float)other;
            if (w <= best) continue;
            double q[3]; tf(inv + 12*c, P + 3*i, q);
            int in = 1;
            for (int k = 0; k < 3; k++) if (q[k] < lo[3*c+k] - eps || q[k] > hi[3*c+k] + eps) { in = 0; break; }
            if (in) { best = w; h = c; }
        }
        out[i] = best; if (hit) hit[i] = h;
    }
}

/* Openness 0..1. dirs are in a local frame with +Z as the normal. */
void nk_ao(int np, const double *P, const double *N, const int *self, const int *pbone, int nd, const double *dirs,
           const double *wts, double maxd, int nc, const double *inv, const double *lo, const double *hi,
           const int *cbone, const uint8_t *solid, double other, float *out) {
    for (int i = 0; i < np; i++) {
        const double *n = N + 3*i; double t[3], b[3];
        double ax = fabs(n[1]) < 0.9 ? 0 : 1, ay = fabs(n[1]) < 0.9 ? 1 : 0;
        t[0] = ay*n[2]; t[1] = -ax*n[2]; t[2] = ax*n[1] - ay*n[0];
        double l = sqrt(t[0]*t[0]+t[1]*t[1]+t[2]*t[2]); for (int k=0;k<3;k++) t[k]/=l;
        b[0]=n[1]*t[2]-n[2]*t[1]; b[1]=n[2]*t[0]-n[0]*t[2]; b[2]=n[0]*t[1]-n[1]*t[0];
        double o[3]; for (int k=0;k<3;k++) o[k]=P[3*i+k]+n[k]*0.06;
        double occ = 0, tot = 0;
        for (int d = 0; d < nd; d++) {
            double w[3]; for (int k=0;k<3;k++) w[k]=t[k]*dirs[3*d]+b[k]*dirs[3*d+1]+n[k]*dirs[3*d+2];
            double best = 0; tot += wts[d];
            for (int c = 0; c < nc; c++) {
                if (!solid[c] || c == self[i]) continue;
                const double *m = inv + 12*c; double q[3], r[3]; tf(m, o, q);
                for (int k=0;k<3;k++) r[k]=m[k*4]*w[0]+m[k*4+1]*w[1]+m[k*4+2]*w[2];
                double t0 = 0, t1 = maxd; int ok = 1;
                for (int k = 0; k < 3 && ok; k++) {
                    if (fabs(r[k]) < 1e-9) { if (q[k] < lo[3*c+k] || q[k] > hi[3*c+k]) ok = 0; continue; }
                    double a = (lo[3*c+k]-q[k])/r[k], e = (hi[3*c+k]-q[k])/r[k];
                    if (a > e) { double s=a;a=e;e=s; }
                    if (a > t0) t0 = a; if (e < t1) t1 = e; if (t0 > t1) ok = 0;
                }
                if (ok) { double v = (1 - t0/maxd) * (cbone[c]==pbone[i] ? 1.0 : other); if (v > best) best = v; }
            }
            occ += best * wts[d];
        }
        out[i] = (float)(1 - occ/tot);
    }
}

/* Quads in screen space: xy pixels, z view depth (>0), uv texels. mode: 0 cutout, 1 blend (no depth write), 2 flat colour */
void nk_raster(int nq, const float *V, const float *UV, const float *shade, const uint8_t *cull, int mode,
               const uint8_t *tex, const uint8_t *glow, int tw, int th, int W, int H,
               float *col, float *dep, int *ids, const int *qid, const float *flat) {
    static const int T[2][3] = {{0,1,2},{0,2,3}};
    for (int q = 0; q < nq; q++) {
        const float *v = V + q*12, *uv = UV + q*8;
        if (v[2] <= 0.05f || v[5] <= 0.05f || v[8] <= 0.05f || v[11] <= 0.05f) continue;
        for (int k = 0; k < 2; k++) {
            const float *a=v+3*T[k][0], *b=v+3*T[k][1], *c=v+3*T[k][2];
            const float *ua=uv+2*T[k][0], *ub=uv+2*T[k][1], *uc=uv+2*T[k][2];
            float ar=(b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0]);
            if (fabsf(ar) < 1e-7f) continue;
            if (cull[q] && ar < 0) continue;     /* screen y goes down: front faces are positive */
            float x0=fminf(a[0],fminf(b[0],c[0])), x1=fmaxf(a[0],fmaxf(b[0],c[0]));
            float y0=fminf(a[1],fminf(b[1],c[1])), y1=fmaxf(a[1],fmaxf(b[1],c[1]));
            int ix0=(int)fmaxf(0,floorf(x0-.5f)), ix1=(int)fminf(W-1,ceilf(x1)), iy0=(int)fmaxf(0,floorf(y0-.5f)), iy1=(int)fminf(H-1,ceilf(y1));
            float ia=1/a[2], ib=1/b[2], ic=1/c[2];
            for (int y=iy0;y<=iy1;y++) for (int x=ix0;x<=ix1;x++) {
                float px=x+.5f, py=y+.5f;
                float w0=((b[0]-px)*(c[1]-py)-(b[1]-py)*(c[0]-px))/ar;
                float w1=((c[0]-px)*(a[1]-py)-(c[1]-py)*(a[0]-px))/ar;
                float w2=1-w0-w1;
                if (w0<-1e-5f||w1<-1e-5f||w2<-1e-5f) continue;
                float iz=w0*ia+w1*ib+w2*ic, z=1/iz; int p=y*W+x;
                if (z >= dep[p]-1e-5f) continue;
                if (mode==2) { dep[p]=z; memcpy(col+4*p, flat+4*q, 16); if(ids) ids[p]=qid[q]; continue; }
                float u=(w0*ua[0]*ia+w1*ub[0]*ib+w2*uc[0]*ic)*z, w=(w0*ua[1]*ia+w1*ub[1]*ib+w2*uc[1]*ic)*z;
                int tx=(int)floorf(u), ty=(int)floorf(w);
                if (tx<0) tx=0; if (ty<0) ty=0; if (tx>=tw) tx=tw-1; if (ty>=th) ty=th-1;
                const uint8_t *t=tex+4*(ty*tw+tx); float A=t[3]/255.f, s=shade[q];
                float r=t[0]*s, g=t[1]*s, bb=t[2]*s;
                if (glow) { const uint8_t *e=glow+4*(ty*tw+tx); float E=e[3]/255.f; r+=(e[0]-r)*E; g+=(e[1]-g)*E; bb+=(e[2]-bb)*E; if (E>A) A=E; }
                float *o=col+4*p;
                if (mode==0) { if (A<0.1f) continue; dep[p]=z; o[0]=r;o[1]=g;o[2]=bb;o[3]=255; if(ids) ids[p]=qid[q]; }
                else { if (A<0.02f) continue; o[0]+=(r-o[0])*A;o[1]+=(g-o[1])*A;o[2]+=(bb-o[2])*A;o[3]+=(255-o[3])*A; if (A>0.98f) dep[p]=z; }
            }
        }
    }
}

package niskowoda.client.model;

import com.mojang.blaze3d.vertex.VertexConsumer;
import net.minecraft.util.ARGB;
import net.minecraft.world.phys.Vec3;
import org.joml.Matrix3f;
import org.joml.Matrix4f;
import org.joml.Vector3f;

/** Bone transforms of one model instance. Values are written by {@link Animator}, then {@link #build} makes matrices and moves the springs. */
public final class Pose {
	public final NkModel model;
	/** Per bone: rotation (degrees), position (units), scale. */
	public final float[] rot, pos, scl;
	/** Bones switched off or on by code; start values come from the rig. */
	public final boolean[] hidden;
	private final boolean[] off;
	/** Bone matrices in blocks, relative to the origin given to build. */
	public final Matrix4f[] mat; private final Matrix4f local = new Matrix4f(), root = new Matrix4f();
	private final SpringState[] springs; private final int[] springOf;
	private final Matrix3f frame = new Matrix3f(), tmp3 = new Matrix3f(); private final Vector3f v = new Vector3f(), w = new Vector3f();
	public boolean built;
	/** Sideways stretch of the whole model, 1 = normal (somebody ate too much). */
	public float wide = 1;
	/** RGB that dyes the bones called team_cloth*. */
	public int cloth = 0xFFFFFF;

	public Pose(NkModel m) {
		model = m; int n = m.bones.length; rot = new float[n * 3]; pos = new float[n * 3]; scl = new float[n * 3]; hidden = new boolean[n]; off = new boolean[n]; mat = new Matrix4f[n]; springOf = new int[n];
		for (int i = 0; i < n; i++) { mat[i] = new Matrix4f(); hidden[i] = m.bones[i].hidden; springOf[i] = -1; } springs = new SpringState[m.springs.length]; for (int i = 0; i < springs.length; i++) { springs[i] = new SpringState(m.springs[i]); springOf[m.springs[i].bone] = i; } clear();
	}

	public void clear() { java.util.Arrays.fill(rot, 0); java.util.Arrays.fill(pos, 0); java.util.Arrays.fill(scl, 1); }

	public void show(String bone, boolean on) { int b = model.bone(bone); if (b >= 0) hidden[b] = !on; }
	public void addRot(String bone, float x, float y, float z) { int b = model.bone(bone) * 3; if (b >= 0) { rot[b] += x; rot[b + 1] += y; rot[b + 2] += z; } }
	public void addPos(String bone, float x, float y, float z) { int b = model.bone(bone) * 3; if (b >= 0) { pos[b] += x; pos[b + 1] += y; pos[b + 2] += z; } }
	public void scale(String bone, float x, float y, float z) { int b = model.bone(bone) * 3; if (b >= 0) { scl[b] *= x; scl[b + 1] *= y; scl[b + 2] *= z; } }

	private static final float RAD = (float) (Math.PI / 180);

	/**
	 * @param at world position of the feet, only used by the springs
	 * @param yaw Minecraft yaw the model faces
	 * @param tilt extra rotation of the whole model in degrees: x pitch, z roll
	 * @param dt seconds since the last build, 0 = keep the springs as they are
	 */
	public void build(Vec3 at, float yaw, float tiltX, float tiltZ, float scale, float dt) {
		float s = scale * model.scale / 16; root.identity().rotateY((180 - yaw) * RAD); if (tiltX != 0 || tiltZ != 0) root.rotateX(tiltX * RAD).rotateZ(tiltZ * RAD); root.scale(s * wide, s, s * wide); double toUnits = 1 / s;
		for (int i = 0; i < mat.length; i++) {
			NkModel.Bone b = model.bones[i]; int k = i * 3; off[i] = hidden[i] || b.parent >= 0 && off[b.parent];
			local.translation(b.px + pos[k], b.py + pos[k + 1], b.pz + pos[k + 2]).rotateZYX((b.rz + rot[k + 2]) * RAD, (b.ry + rot[k + 1]) * RAD, (b.rx + rot[k]) * RAD); if (scl[k] != 1 || scl[k + 1] != 1 || scl[k + 2] != 1) local.scale(scl[k], scl[k + 1], scl[k + 2]); local.translate(-b.px, -b.py, -b.pz);
			Matrix4f m = mat[i]; (b.parent >= 0 ? mat[b.parent] : root).mul(local, m); int si = springOf[i];
			if (si >= 0) { SpringState sp = springs[si]; if (dt > 0) { m.get3x3(frame); norm(frame); v.set(b.px, b.py, b.pz); m.transformPosition(v); sp.step(frame, (at.x + v.x) * toUnits, (at.y + v.y) * toUnits, (at.z + v.z) * toUnits, dt); } if (sp.live && (sp.tx != 0 || sp.ty != 0 || sp.tz != 0)) { float a = (float) Math.sqrt(sp.tx * sp.tx + sp.ty * sp.ty + sp.tz * sp.tz); if (a > 1e-6f) m.translate(b.px, b.py, b.pz).rotate(a, sp.tx / a, sp.ty / a, sp.tz / a).translate(-b.px, -b.py, -b.pz); } }
		}
		built = true;
	}

	private static void norm(Matrix3f m) { float a = 1 / Math.max(1e-6f, (float) Math.sqrt(m.m00 * m.m00 + m.m01 * m.m01 + m.m02 * m.m02)), b = 1 / Math.max(1e-6f, (float) Math.sqrt(m.m10 * m.m10 + m.m11 * m.m11 + m.m12 * m.m12)), c = 1 / Math.max(1e-6f, (float) Math.sqrt(m.m20 * m.m20 + m.m21 * m.m21 + m.m22 * m.m22)); m.m00 *= a; m.m01 *= a; m.m02 *= a; m.m10 *= b; m.m11 *= b; m.m12 *= b; m.m20 *= c; m.m21 *= c; m.m22 *= c; }

	public void resetSprings() { for (SpringState s : springs) s.live = false; }

	/** Point on the model relative to the feet, in blocks; null when there is no such socket. */
	public Vec3 socket(String name) { NkModel.Socket s = model.sockets.get(name); if (s == null || !built) return null; v.set(s.x, s.y, s.z); mat[s.bone].transformPosition(v); return new Vec3(v.x, v.y, v.z); }

	/** Direction the socket's bone faces (model -Z). */
	public Vec3 socketDir(String name) { NkModel.Socket s = model.sockets.get(name); if (s == null || !built) return null; v.set(0, 0, -1); mat[s.bone].transformDirection(v).normalize(); return new Vec3(v.x, v.y, v.z); }

	public static final int BASE = 0, TRANSLUCENT = 1, GLOW = 2;

	/** Writes faces. ox..oz: feet relative to the camera. Faces turned away from the camera are skipped here, which halves the vertex count. */
	public void draw(VertexConsumer out, int pass, float ox, float oy, float oz, int plain, int light, int overlay) {
		int dyed = ARGB.multiply(plain, 0xFF000000 | cloth);
		float[] P = model.pos, T = model.uv, N = model.nrm; byte[] F = model.flag;
		for (int bi = 0; bi < mat.length; bi++) {
			NkModel.Bone b = model.bones[bi]; if (off[bi] || b.from == b.to || pass == BASE && b.translucent || pass == TRANSLUCENT && !b.translucent) continue; Matrix4f m = mat[bi]; int color = b.cloth ? dyed : plain;
			float a00 = m.m00(), a01 = m.m01(), a02 = m.m02(), a10 = m.m10(), a11 = m.m11(), a12 = m.m12(), a20 = m.m20(), a21 = m.m21(), a22 = m.m22(), tx = m.m30() + ox, ty = m.m31() + oy, tz = m.m32() + oz; float len = (float) Math.sqrt(a00 * a00 + a01 * a01 + a02 * a02); if (len < 1e-5f) continue; float inv = 1 / len;
			for (int f = b.from; f < b.to; f++) {
				if (pass == GLOW && (F[f] & NkModel.GLOW) == 0) continue; int q = f * 12, n = f * 3, t = f * 8; float nx = N[n], ny = N[n + 1], nz = N[n + 2]; float wx = (a00 * nx + a10 * ny + a20 * nz) * inv, wy = (a01 * nx + a11 * ny + a21 * nz) * inv, wz = (a02 * nx + a12 * ny + a22 * nz) * inv;
				float x = P[q], y = P[q + 1], z = P[q + 2]; float vx = a00 * x + a10 * y + a20 * z + tx, vy = a01 * x + a11 * y + a21 * z + ty, vz = a02 * x + a12 * y + a22 * z + tz; if ((F[f] & NkModel.TWO_SIDED) == 0 && vx * wx + vy * wy + vz * wz > 0) continue;
				out.addVertex(vx, vy, vz, color, T[t], T[t + 1], overlay, light, wx, wy, wz);
				for (int c = 1; c < 4; c++) { x = P[q + c * 3]; y = P[q + c * 3 + 1]; z = P[q + c * 3 + 2]; out.addVertex(a00 * x + a10 * y + a20 * z + tx, a01 * x + a11 * y + a21 * z + ty, a02 * x + a12 * y + a22 * z + tz, color, T[t + c * 2], T[t + c * 2 + 1], overlay, light, wx, wy, wz); }
			}
		}
	}

	/** Same maths as Spring.step in tools/nk/runtime.py. */
	private static final class SpringState {
		private static final float G = 157, LINEAR = 0.22f, DRAG = 1.4f; final NkModel.Spring s; boolean live; float tx, ty, tz, wx, wy, wz; final Matrix3f F = new Matrix3f(), R = new Matrix3f(); double px, py, pz; float Vx, Vy, Vz, Ox, Oy, Oz; private final Vector3f a = new Vector3f(), b = new Vector3f(), c = new Vector3f(), d = new Vector3f();
		SpringState(NkModel.Spring s) { this.s = s; }
		private static float cl(float v, float m) { return v < -m ? -m : v > m ? m : v; }
		void step(Matrix3f f, double x, double y, double z, float dt) {
			if (!live || Math.abs(x - px) > 48 || Math.abs(y - py) > 48 || Math.abs(z - pz) > 48) { live = true; F.set(f); px = x; py = y; pz = z; tx = ty = tz = wx = wy = wz = Vx = Vy = Vz = Ox = Oy = Oz = 0; return; }
			float vx = (float) ((x - px) / dt), vy = (float) ((y - py) / dt), vz = (float) ((z - pz) / dt);
			// angular velocity from the rotation between frames: R = f * F^T
			F.transpose(R); f.mul(R, R); float rx = (R.m12 - R.m21) * 0.5f, ry = (R.m20 - R.m02) * 0.5f, rz = (R.m01 - R.m10) * 0.5f, sn = (float) Math.sqrt(rx * rx + ry * ry + rz * rz), cs = (R.m00 + R.m11 + R.m22 - 1) * 0.5f; float k = sn < 1e-7f ? 1 : (float) Math.atan2(sn, cs) / sn; float ox = rx * k / dt, oy = ry * k / dt, oz = rz * k / dt;
			a.set(vx - Vx, vy - Vy, vz - Vz); f.transformTranspose(a); a.set(cl(a.x, 400), cl(a.y, 400), cl(a.z, 400)); b.set(ox - Ox, oy - Oy, oz - Oz); f.transformTranspose(b); b.set(cl(b.x, 40), cl(b.y, 40), cl(b.z, 40)); c.set(-vx * DRAG * s.drag, -G * s.gravity - vy * DRAG * s.drag, -vz * DRAG * s.drag); f.transformTranspose(c);
			int n = Math.max(1, (int) Math.ceil(dt * 60 - 1e-4)); float h = dt / n, li = LINEAR * s.inertia / s.len / n;
			for (int i = 0; i < n; i++) {
				d.set(s.dx, s.dy, s.dz); float an = (float) Math.sqrt(tx * tx + ty * ty + tz * tz); if (an > 1e-6f) d.rotateAxis(an, tx / an, ty / an, tz / an);
				wx -= b.x / n + (d.y * a.z - d.z * a.y) * li; wy -= b.y / n + (d.z * a.x - d.x * a.z) * li; wz -= b.z / n + (d.x * a.y - d.y * a.x) * li;
				wx += h * (-s.k * tx - s.c * wx + (d.y * c.z - d.z * c.y) / s.len); wy += h * (-s.k * ty - s.c * wy + (d.z * c.x - d.x * c.z) / s.len); wz += h * (-s.k * tz - s.c * wz + (d.x * c.y - d.y * c.x) / s.len); wx = cl(wx, 30); wy = cl(wy, 30); wz = cl(wz, 30);
				tx += h * wx; ty += h * wy; tz += h * wz; an = (float) Math.sqrt(tx * tx + ty * ty + tz * tz); if (an > s.max) { float ux = tx / an, uy = ty / an, uz = tz / an, o = Math.max(0, wx * ux + wy * uy + wz * uz); tx = ux * s.max; ty = uy * s.max; tz = uz * s.max; wx -= ux * o; wy -= uy * o; wz -= uz * o; }
			}
			F.set(f); px = x; py = y; pz = z; Vx = vx; Vy = vy; Vz = vz; Ox = ox; Oy = oy; Oz = oz;
		}
	}
}

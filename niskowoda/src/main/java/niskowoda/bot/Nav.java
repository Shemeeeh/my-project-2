package niskowoda.bot;

import java.util.ArrayList;
import java.util.Arrays;
import java.util.Collections;
import java.util.List;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.world.level.EmptyBlockGetter;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import net.minecraft.world.phys.shapes.VoxelShape;
import niskowoda.match.Arena;
import niskowoda.world.ArenaFile;

/** Walkable floors of the whole map and A* over them. Built once from the arena file. */
public final class Nav {
	private final int x0, z0, sx, sz; private final int[] start; private final short[] floor; private final byte[] head, wall; private final int[] column;
	private final byte[] blocked; private final int[] linkTo;
	private final float[] g; private final int[] from, stamp; private int[] heap = new int[4096]; private float[] key = new float[4096]; private int size, run; private final byte[] closed;
	public int budget;

	public Nav(ArenaFile f, Arena arena) {
		x0 = f.x0; z0 = f.z0; sx = f.sx; sz = f.sz; int n = f.palette.length; float[] top = new float[n], bottom = new float[n];
		for (int i = 0; i < n; i++) { BlockState s = f.palette[i]; VoxelShape v; try { v = s.getCollisionShape(EmptyBlockGetter.INSTANCE, BlockPos.ZERO); } catch (RuntimeException e) { v = net.minecraft.world.phys.shapes.Shapes.block(); } if (v.isEmpty()) { top[i] = 0; bottom[i] = 1; } else { top[i] = (float) v.max(Direction.Axis.Y); bottom[i] = (float) v.min(Direction.Axis.Y); } if (!s.getFluidState().isEmpty() && s.getFluidState().is(net.minecraft.tags.FluidTags.LAVA)) top[i] = 9; }
		start = new int[sx * sz + 1]; short[] fl = new short[sx * sz * 4]; byte[] hd = new byte[sx * sz * 4]; int c = 0;
		for (int z = 0; z < sz; z++) for (int x = 0; x < sx; x++) {
			start[z * sx + x] = c;
			for (int y = 0; y < f.sy - 3; y++) {
				int i = f.index(x + x0, y + f.y0, z + z0); if (top[i] <= 0 || top[i] > 2) continue; float h = y + top[i]; int cy = (int) Math.floor(h + 1e-4); float free = 0; boolean ok = true;
				for (int k = cy; k < Math.min(f.sy, cy + 5); k++) { int j = f.index(x + x0, k + f.y0, z + z0); if (k == y) continue; if (top[j] > 0) { if (k == cy && top[j] <= 0.13f) continue; free = k + bottom[j] - h; ok = false; break; } }
				if (ok) free = 5; if (free < 1.99f) continue;
				if (c == fl.length) { fl = Arrays.copyOf(fl, c * 2); hd = Arrays.copyOf(hd, c * 2); }
				fl[c] = (short) Math.round((h + f.y0) * 16); hd[c] = (byte) Math.min(80, Math.round(free * 16)); c++;
			}
		}
		start[sx * sz] = c; floor = Arrays.copyOf(fl, c); head = Arrays.copyOf(hd, c); column = new int[c]; for (int i = 0; i < sx * sz; i++) for (int k = start[i]; k < start[i + 1]; k++) column[k] = i;
		wall = new byte[c]; blocked = new byte[c]; linkTo = new int[c]; Arrays.fill(linkTo, -1); g = new float[c]; from = new int[c]; stamp = new int[c]; closed = new byte[c];
		for (int i = 0; i < c; i++) { int miss = 0; for (int d = 0; d < 8; d++) if (step(i, DX[d], DZ[d]) < 0) miss++; wall[i] = (byte) miss; }
		for (Arena.Link l : arena.links) { int a = node(l.a(), 3), b = node(l.b(), 4); if (a >= 0 && b >= 0) linkTo[a] = b; }
	}

	private static final int[] DX = {1, -1, 0, 0, 1, 1, -1, -1}, DZ = {0, 0, 1, -1, 1, -1, 1, -1};

	public int count() { return floor.length; }

	/** Node reached by one step, or -1. Up at most 1.2 blocks, down at most 5. */
	private int step(int n, int dx, int dz) {
		int col = column[n], x = col % sx + dx, z = col / sx + dz; if (x < 0 || z < 0 || x >= sx || z >= sz) return -1; int c = z * sx + x, h = floor[n], best = -1, bd = 1 << 20;
		for (int k = start[c]; k < start[c + 1]; k++) { int d = floor[k] - h; if (d > 19 || d < -80) continue; if (d > 8 && head[n] < 32 + d) continue; if (d < 0 && head[k] < 32 - d && head[k] < 80) continue; if (Math.abs(d) < bd) { bd = Math.abs(d); best = k; } }
		return best;
	}

	/** Closest floor to a point, looking a few blocks around. */
	public int node(Vec3 p, int r) {
		int bx = (int) Math.floor(p.x) - x0, bz = (int) Math.floor(p.z) - z0, best = -1; double bd = 1e9;
		for (int rr = 0; rr <= r; rr++) { for (int dx = -rr; dx <= rr; dx++) for (int dz = -rr; dz <= rr; dz++) { if (Math.max(Math.abs(dx), Math.abs(dz)) != rr) continue; int x = bx + dx, z = bz + dz; if (x < 0 || z < 0 || x >= sx || z >= sz) continue; int c = z * sx + x;
			for (int k = start[c]; k < start[c + 1]; k++) { if (blocked[k] != 0) continue; double dy = floor[k] / 16.0 - p.y; double d = dx * dx + dz * dz + dy * dy * (dy > 1.3 ? 4 : 1); if (d < bd) { bd = d; best = k; } } } if (best >= 0 && bd <= rr * rr + 2.5) return best; }
		return best;
	}

	public Vec3 pos(int n) { int c = column[n]; return new Vec3(c % sx + x0 + 0.5, floor[n] / 16.0, c / sx + z0 + 0.5); }

	public void setBlocked(AABB b, boolean on) { for (int x = (int) Math.floor(b.minX); x <= Math.floor(b.maxX); x++) for (int z = (int) Math.floor(b.minZ); z <= Math.floor(b.maxZ); z++) { int c = (z - z0) * sx + x - x0; if (x < x0 || z < z0 || x >= x0 + sx || z >= z0 + sz) continue; for (int k = start[c]; k < start[c + 1]; k++) { double y = floor[k] / 16.0; if (y > b.minY - 1.9 && y < b.maxY) blocked[k] = (byte) Math.max(0, blocked[k] + (on ? 1 : -1)); } } }

	// ================================================================ search

	/** Path as points to walk through; empty when there is none. May end short of the goal when it is far or unreachable. */
	public List<Vec3> path(Vec3 a, Vec3 b, int limit) {
		int s = node(a, 3), t = node(b, 5); if (s < 0 || t < 0) return List.of(); if (s == t) return List.of(b);
		run++; size = 0; g[s] = 0; from[s] = -1; stamp[s] = run; closed[s] = 0; int tc = column[t], tx = tc % sx, tz = tc / sx, th = floor[t]; push(s, h(s, tx, tz, th)); int best = s; float bh = h(s, tx, tz, th); int n = 0;
		while (size > 0 && n++ < limit) {
			int u = pop(); if (closed[u] == 1) continue; closed[u] = 1; if (u == t) { best = t; break; } float hu = h(u, tx, tz, th); if (hu < bh) { bh = hu; best = u; }
			for (int d = 0; d < 9; d++) {
				int v; float cost;
				if (d == 8) { v = linkTo[u]; if (v < 0) continue; cost = 6; }
				else { v = step(u, DX[d], DZ[d]); if (v < 0 || blocked[v] != 0) continue; if (d > 3 && (step(u, DX[d], 0) < 0 || step(u, 0, DZ[d]) < 0)) continue; int dh = floor[v] - floor[u]; cost = (d > 3 ? 1.414f : 1) + wall[v] * 0.12f + (dh > 9 ? 1.2f : 0) + (dh < -24 ? 1.5f : 0) + (head[v] < 44 ? 2f : 0); }
				float ng = g[u] + cost; if (stamp[v] == run && (closed[v] == 1 || ng >= g[v])) continue; stamp[v] = run; closed[v] = 0; g[v] = ng; from[v] = u; push(v, ng + h(v, tx, tz, th));
			}
		}
		List<Vec3> l = new ArrayList<>(); for (int v = best; v >= 0; v = from[v]) l.add(pos(v)); Collections.reverse(l); if (best == t) l.set(l.size() - 1, new Vec3(b.x, pos(t).y, b.z)); return l;
	}

	private float h(int n, int tx, int tz, int th) { int c = column[n], dx = Math.abs(c % sx - tx), dz = Math.abs(c / sx - tz); return Math.max(dx, dz) + 0.414f * Math.min(dx, dz) + Math.abs(floor[n] - th) / 16f * 0.5f; }

	private void push(int n, float k) { if (size + 1 >= heap.length) { heap = Arrays.copyOf(heap, size * 2); key = Arrays.copyOf(key, size * 2); } int i = size++; while (i > 0) { int p = (i - 1) >> 1; if (key[p] <= k) break; heap[i] = heap[p]; key[i] = key[p]; i = p; } heap[i] = n; key[i] = k; }

	private int pop() { int r = heap[0]; int n = heap[--size]; float k = key[size]; int i = 0; while (true) { int c = i * 2 + 1; if (c >= size) break; if (c + 1 < size && key[c + 1] < key[c]) c++; if (key[c] >= k) break; heap[i] = heap[c]; key[i] = key[c]; i = c; } heap[i] = n; key[i] = k; return r; }

	/** Can one walk straight from a to b without a wall or a fall? */
	public boolean straight(Vec3 a, Vec3 b) {
		int n = node(a, 1); if (n < 0) return false; double dx = b.x - a.x, dz = b.z - a.z, len = Math.hypot(dx, dz); int steps = (int) Math.ceil(len * 2); double x = a.x, z = a.z;
		for (int i = 1; i <= steps; i++) { double nx = a.x + dx * i / steps, nz = a.z + dz * i / steps; int ox = (int) Math.floor(nx) - (int) Math.floor(x), oz = (int) Math.floor(nz) - (int) Math.floor(z); x = nx; z = nz; if (ox == 0 && oz == 0) continue; if (ox != 0 && oz != 0 && (step(n, ox, 0) < 0 || step(n, 0, oz) < 0)) return false; int v = step(n, ox, oz); if (v < 0 || blocked[v] != 0 || Math.abs(floor[v] - floor[n]) > 9 || wall[v] > 4) return false; n = v; }
		return Math.abs(floor[n] / 16.0 - b.y) < 1.2;
	}

	/** Is there floor near this point (at most 2.5 below)? Used to keep bots from walking off edges in fights. */
	public boolean safe(Vec3 p) { int x = (int) Math.floor(p.x) - x0, z = (int) Math.floor(p.z) - z0; if (x < 0 || z < 0 || x >= sx || z >= sz) return false; int c = z * sx + x; for (int k = start[c]; k < start[c + 1]; k++) { double d = p.y - floor[k] / 16.0; if (d > -1.3 && d < 2.5 && blocked[k] == 0) return true; } return false; }
}

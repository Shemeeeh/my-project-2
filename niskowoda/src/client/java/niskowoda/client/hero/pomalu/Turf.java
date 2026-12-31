package niskowoda.client.hero.pomalu;

import java.util.ArrayList;
import java.util.Collection;
import java.util.HashSet;
import java.util.List;
import java.util.Set;
import net.minecraft.client.Minecraft;
import net.minecraft.client.multiplayer.ClientLevel;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.RenderShape;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;
import niskowoda.client.fx.Draw;
import niskowoda.client.fx.Fx;
import org.joml.Quaternionf;
import org.joml.Vector3f;

/** A piece of the real ground, remembered before it is taken away, and the crumbs that fall off it. */
final class Turf {
	/** Centre relative to the origin; {@code sides} are the faces no neighbour of the same piece hides. */
	record Piece(BlockState state, float x, float y, float z, int sides, long cell) {}

	final List<Piece> pieces = new ArrayList<>(); final Vec3 origin;
	private static final Vector3f V = new Vector3f();

	private Turf(Vec3 origin) { this.origin = origin; }

	/** Remembers these blocks as they are now. */
	static Turf cut(Collection<BlockPos> cells, Vec3 origin) {
		Turf t = new Turf(origin); ClientLevel l = Minecraft.getInstance().level; if (l == null) return t; Set<BlockPos> solid = new HashSet<>();
		for (BlockPos p : cells) if (l.getBlockState(p).isSolidRender()) solid.add(p.immutable());
		for (BlockPos p : cells) {
			BlockState s = l.getBlockState(p); if (s.isAir() || s.getRenderShape() != RenderShape.MODEL) continue; int sides = 0; for (Direction k : Direction.values()) if (!solid.contains(p.relative(k))) sides |= 1 << k.ordinal();
			t.pieces.add(new Piece(s, (float) (p.getX() + 0.5 - origin.x), (float) (p.getY() + 0.5 - origin.y), (float) (p.getZ() + 0.5 - origin.z), sides, p.asLong()));
		}
		return t;
	}

	boolean empty() { return pieces.isEmpty(); }

	BlockState any() { return pieces.isEmpty() ? Blocks.SAND.defaultBlockState() : pieces.get(Fx.random.nextInt(pieces.size())).state; }

	/** Where the one drawn now goes. */
	interface Mover { Vec3 at(Piece p); }

	/** Every piece on its own way, given relative to the world. Null = not drawn. */
	void draw(Draw d, Mover m, Quaternionf turn, float scale, int color) {
		for (Piece p : pieces) { Vec3 at = m.at(p); if (at != null) d.block(p.state, at, turn, scale, p.sides, d.light(at.add(0, 0.6, 0)), color); }
	}

	/** The top layer as one stiff body; the smaller the share, the more blocks have already fallen off. */
	void crust(Draw d, Vec3 at, Quaternionf turn, float scale, float share, int light) {
		int n = 0; for (Piece p : pieces) if (p.y > -1) n++; int keep = (int) Math.ceil(n * share), i = 0;
		for (Piece p : pieces) {
			if (p.y < -1) continue; int order = i++ * 5 % Math.max(1, n); if (n % 5 == 0) order = i - 1; if (order >= keep) continue; turn.transform(V.set(p.x, p.y, p.z).mul(scale)); d.block(p.state, at.add(V.x, V.y, V.z), turn, scale, 63, light, -1);
		}
	}

	// ---------------------------------------------------------------- crumbs

	static final int CRUMB = 24;

	/** Small copies of the block that fly, bounce once or twice and shrink away. */
	static void crumbs(BlockState s, Vec3 at, Vec3 push, int n, double speed, double up, float size, double spread) {
		if (s.isAir() || s.getRenderShape() != RenderShape.MODEL) return; double[] v = new double[n * 6]; float[] k = new float[n * 5];
		for (int i = 0; i < n; i++) {
			Vec3 b = Fx.ball(spread), w = Fx.ball(speed).add(push); int j = i * 6; v[j] = b.x; v[j + 1] = b.y * 0.6; v[j + 2] = b.z; v[j + 3] = w.x; v[j + 4] = w.y * 0.6 + up * (0.6 + 0.6 * Fx.random.nextDouble()); v[j + 5] = w.z;
			for (int c = 0; c < 3; c++) k[i * 5 + c] = Fx.random.nextFloat() * 2 - 1; k[i * 5 + 3] = size * (0.55f + 0.75f * Fx.random.nextFloat()); k[i * 5 + 4] = 0.7f + 0.3f * Fx.random.nextFloat();
		}
		int[] done = {0}; double[] floor = {Double.NaN}; Quaternionf q = new Quaternionf(); int life = CRUMB + Fx.random.nextInt(8);
		Fx.paint(life, (d, t) -> {
			if (Double.isNaN(floor[0])) { double y = d.floor((int) Math.floor(at.x), at.y, (int) Math.floor(at.z)); floor[0] = (Double.isNaN(y) ? at.y - 3 : y) - at.y + 0.06; }
			float age = t * life; while (done[0] < (int) age) { done[0]++; for (int j = 0; j < v.length; j += 6) { v[j + 4] -= 0.055; for (int c = 0; c < 3; c++) v[j + c] += v[j + 3 + c]; if (v[j + 1] < floor[0]) { v[j + 1] = floor[0]; v[j + 4] *= -0.38; v[j + 3] *= 0.55; v[j + 5] *= 0.55; } } }
			float f = age - done[0]; int light = d.light(at.add(0, 0.5, 0));
			for (int i = 0; i < n; i++) {
				float share = t / k[i * 5 + 4], s1 = k[i * 5 + 3] * (share > 0.7f ? Math.max(0, (1 - share) / 0.3f) : 1); if (s1 < 0.01f) continue; int j = i * 6; float spin = age * 0.35f * (v[j + 1] <= floor[0] + 0.01 ? 0 : 1);
				q.rotationXYZ(k[i * 5] * (2 + spin), k[i * 5 + 1] * (2 + spin), k[i * 5 + 2] * 2); d.block(s, at.add(v[j] + v[j + 3] * f, v[j + 1] + v[j + 4] * f + s1 * 0.4, v[j + 2] + v[j + 5] * f), q, s1, 63, light, -1);
			}
		});
	}

	/** Crumbs from every part of the piece. */
	void crumble(Vec3 at, int n, double speed, double up, float size, double spread) { if (!pieces.isEmpty()) for (int i = 0; i < 3; i++) crumbs(any(), at, Vec3.ZERO, Math.max(1, n / 3), speed, up, size, spread); }

	/** Dust in the colour of the block. */
	static int tint(BlockState s, int alpha) { var l = Minecraft.getInstance().level; int c = l == null ? 0xB8A890 : s.getMapColor(l, BlockPos.ZERO).col; return Draw.mix(0xFF000000 | c, 0xFFD8CBB0, 0.55f) & 0xFFFFFF | alpha << 24; }

	static BlockState state(float id) { BlockState s = id <= 0 ? null : Block.stateById((int) id); return s == null || s.isAir() ? Blocks.MUD.defaultBlockState() : s; }
}

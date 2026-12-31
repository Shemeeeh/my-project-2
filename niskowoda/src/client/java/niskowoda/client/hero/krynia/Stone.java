package niskowoda.client.hero.krynia;

import java.util.ArrayList;
import java.util.HashSet;
import java.util.Iterator;
import java.util.List;
import java.util.Set;
import java.util.function.ToDoubleFunction;
import net.minecraft.client.Minecraft;
import net.minecraft.client.multiplayer.ClientLevel;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.resources.Identifier;
import net.minecraft.util.Mth;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;
import niskowoda.client.fx.Draw;
import niskowoda.client.fx.Fx;
import niskowoda.client.fx.Mat;
import niskowoda.client.model.Animator;
import niskowoda.client.model.Models;
import niskowoda.client.model.NkModel;
import niskowoda.client.model.Pose;
import niskowoda.client.world.UnitView;
import niskowoda.client.world.World;
import niskowoda.hero.krynia.Rock;
import org.joml.Quaternionf;

/** Cast rock. One object watches the blocks of one wall or stair: new ones glow and cool down, lost ones fall apart. */
final class Stone {
	private static final Identifier MAGMA = Identifier.withDefaultNamespace("textures/block/magma.png"), SIDE = Identifier.withDefaultNamespace("textures/block/polished_basalt_side.png"), TOP = Identifier.withDefaultNamespace("textures/block/smooth_basalt.png");
	static final BlockState[] ROCK = {Blocks.POLISHED_BASALT.defaultBlockState(), Blocks.SMOOTH_BASALT.defaultBlockState(), Blocks.BLACKSTONE.defaultBlockState()}, EMBER = {Blocks.MAGMA_BLOCK.defaultBlockState()};
	private static final int COOL = 34, BRIGHT = 0xF000F0;

	private record Hot(BlockPos at, int born) {}
	private final List<Rock.Column> columns; private final int low, high, rising; private final Set<Long> old = new HashSet<>(), mine = new HashSet<>(); private final List<Hot> hot = new ArrayList<>();

	/** @param rising ticks until the last block is up */
	Stone(List<Rock.Column> columns, double y, int above, int rising) { this.columns = columns; this.rising = rising; low = Mth.floor(y) - 3; high = Mth.floor(y) + above; }

	private static boolean rock(BlockState s) { return s.is(Blocks.BASALT) || s.is(Blocks.POLISHED_BASALT) || s.is(Blocks.SMOOTH_BASALT) || s.is(Blocks.BLACKSTONE) || s.is(Blocks.MAGMA_BLOCK); }

	void tick(int age) {
		hot.removeIf(h -> World.tick - h.born > COOL); ClientLevel l = Minecraft.getInstance().level; int puffs = 0;
		if (age <= rising) for (Rock.Column c : columns) for (int y = low; y <= high; y++) {
			BlockPos p = new BlockPos(c.x(), y, c.z()); long k = p.asLong(); if (old.contains(k) || mine.contains(k) || !rock(l.getBlockState(p))) continue; if (age < 2) { old.add(k); continue; }
			mine.add(k); hot.add(new Hot(p, World.tick)); if (puffs++ < 6) { Vec3 at = Vec3.atCenterOf(p); burst(at, 0.5, 1, 0.16, 0.2f, ROCK); steam(at.add(Fx.flat(0.6)), 1, 0.05); }
		}
		int lost = 0; for (Iterator<Long> i = mine.iterator(); i.hasNext(); ) { BlockPos p = BlockPos.of(i.next()); if (rock(l.getBlockState(p))) continue; i.remove(); hot.removeIf(h -> h.at.equals(p)); if (lost++ < 10) { burst(Vec3.atCenterOf(p), 0.4, 2, 0.1, 0.3f, ROCK); if (lost % 2 == 0) dust(Vec3.atCenterOf(p), 1); } }
	}

	int left() { int n = 0; ClientLevel l = Minecraft.getInstance().level; for (Rock.Column c : columns) for (int y = low; y <= high; y++) if (rock(l.getBlockState(new BlockPos(c.x(), y, c.z())))) n++; return n; }

	void draw(Draw d, float pt) {
		ClientLevel l = Minecraft.getInstance().level;
		for (Hot h : hot) {
			float t = (World.tick - h.born + pt) / COOL; if (t >= 1) continue; int c = Draw.alpha(Draw.mix(0xFFFFF0D0, 0xFFB83428, Math.min(1, t * 2.2f)), (1 - t) * (1 - t)), frame = Math.floorMod(World.tick / 6 + h.at.getX() + h.at.getY(), 3);
			for (Direction k : Direction.values()) if (k != Direction.DOWN && !l.getBlockState(h.at.relative(k)).isSolidRender()) face(d, MAGMA, h.at.getX(), h.at.getY(), h.at.getZ(), 1, k, frame / 3f, (frame + 1) / 3f, c);
		}
	}

	/** One side of a column, a hair in front of the real block. */
	private static void face(Draw d, Identifier t, double x, double y, double z, double h, Direction k, float v0, float v1, int c) {
		double e = 0.004, x0 = k == Direction.EAST ? 1 + e : k == Direction.WEST ? -e : 0, z0 = k == Direction.SOUTH ? 1 + e : k == Direction.NORTH ? -e : 0; Vec3 o = new Vec3(x, y, z);
		if (k == Direction.UP) d.quad(Mat.GLOW, t, o.add(0, h + e, 0), o.add(0, h + e, 1), o.add(1, h + e, 1), o.add(1, h + e, 0), 0, v0, 1, v1, c, c);
		else { Vec3 a = o.add(x0, 0, z0), b = a.add(k.getAxis() == Direction.Axis.Z ? 1 : 0, 0, k.getAxis() == Direction.Axis.X ? 1 : 0); d.quad(Mat.GLOW, t, a.add(0, h, 0), a, b, b.add(0, h, 0), 0, v0, 1, v1, c, c); }
	}

	/** See-through preview of rock that would rise here. */
	static void ghost(Draw d, List<Rock.Column> columns, double y, ToDoubleFunction<Rock.Column> height, int color) { ghost(d, columns, floors(d, columns, y), height, color); }

	/** Floor under each column. Look it up once when real rock is about to grow there. */
	static double[] floors(Draw d, List<Rock.Column> columns, double y) { double[] f = new double[columns.size()]; for (int i = 0; i < f.length; i++) f[i] = d.floor(columns.get(i).x(), y, columns.get(i).z()); return f; }

	static void ghost(Draw d, List<Rock.Column> columns, double[] floors, ToDoubleFunction<Rock.Column> height, int color) {
		Set<Long> in = new HashSet<>(); for (Rock.Column c : columns) in.add(BlockPos.asLong(c.x(), 0, c.z())); int side = Draw.alpha(color, 0.75f);
		for (int i = 0; i < floors.length; i++) {
			Rock.Column c = columns.get(i); double base = floors[i], h = height.applyAsDouble(c); if (Double.isNaN(base) || h < 0.05) continue; face(d, TOP, c.x(), base, c.z(), h, Direction.UP, 0, 1, color);
			for (Direction k : Direction.Plane.HORIZONTAL) if (!in.contains(BlockPos.asLong(c.x() + k.getStepX(), 0, c.z() + k.getStepZ()))) face(d, SIDE, c.x(), base, c.z(), h, k, 0, 1, side);
		}
	}

	/** Lumps of real blocks that fly, fall and lie for a moment. */
	static void burst(Vec3 at, double spread, int n, double speed, float size, BlockState[] kinds) {
		Vec3[] p = new Vec3[n], v = new Vec3[n]; for (int i = 0; i < n; i++) { p[i] = at.add(Fx.ball(spread)); v[i] = Fx.ball(speed).add(0, speed * 1.1, 0); } int seed = Fx.random.nextInt(1000), life = 22 + Fx.random.nextInt(8);
		Fx.paint(life, (d, t) -> {
			float a = t * life; double floor = d.floor(Mth.floor(at.x), at.y, Mth.floor(at.z)); if (Double.isNaN(floor)) floor = at.y - 6;
			for (int i = 0; i < n; i++) { int h = Rock.hash(seed, i); float s = size * (0.6f + h % 5 * 0.15f) * Math.min(1, (1 - t) * 4), fall = (float) (p[i].y + v[i].y * a - 0.022 * a * a); boolean lies = fall < floor + s / 2; Vec3 q = new Vec3(p[i].x + v[i].x * a, lies ? floor + s / 2 : fall, p[i].z + v[i].z * a); float r = lies ? h % 4 * 1.57f : a * (0.12f + h % 7 * 0.03f); d.block(kinds[h % kinds.length], q, new Quaternionf().rotateY(h % 6).rotateX(r), s, 63, kinds == EMBER ? BRIGHT : d.light(q), -1); }
		});
	}

	/** Slabs of rock around a body. Those on an enemy still glow in the cracks: hit it. */
	static void crust(Draw d, Pose p, UnitView u, Vec3 at, String clip, float seconds, boolean armour) {
		p.clear(); Animator.sampleClip(p, p.model.clips.get(clip), seconds); for (int i = 1; i <= SLABS; i++) p.show("zyly" + i, !armour);
		float scale = u.height * 0.8f / 1.75f; p.wide = Math.clamp((u.width / 2 + 0.2f) / (0.6f * scale), 0.7f, 1.9f); p.build(at, u.bodyYaw(), 0, 0, scale, 0); d.submit(p, at, -1, d.light(at.add(0, 0.6, 0)), OverlayTexture.NO_OVERLAY);
	}
	static Pose slabs() { NkModel m = Models.get("krynia_skorupa"); return m == null ? null : new Pose(m); }
	private static final int SLABS = 7;

	static void dust(Vec3 at, int n) { Fx.p("dust").frames(4).at(at).spread(0.5).jitter(0.03).vel(0, 0.02, 0).drag(0.08).size(0.7f, 1.3f).color(0xB0A8A0A4, 0x40807A80).life(14, 8).spawn(n); }
	static void steam(Vec3 at, int n, double up) { Fx.p("puff").frames(4).at(at).spread(0.35).vel(0, up, 0).jitter(0.02).drag(0.04).size(0.6f, 1.5f).color(0xD8F4F1EA, 0x40C8D2D0).fade(0.1f, 0.6f).life(18, 12).spawn(n); }
}

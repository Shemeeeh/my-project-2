package niskowoda.client.hero.pomalu;

import net.minecraft.client.Minecraft;
import net.minecraft.client.resources.language.I18n;
import net.minecraft.core.BlockPos;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.Mth;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;
import niskowoda.Niskowoda;
import niskowoda.client.fx.Draw;
import niskowoda.client.fx.Fx;
import niskowoda.client.fx.FxEvent;
import niskowoda.client.fx.Looks;
import niskowoda.client.fx.Mat;
import niskowoda.client.fx.ProjectileLook;
import niskowoda.client.fx.ZoneLook;
import niskowoda.client.hero.HeroClient;
import niskowoda.client.hud.HudPen;
import niskowoda.client.input.AimMarker;
import niskowoda.client.model.Animator;
import niskowoda.client.model.NkModel;
import niskowoda.client.model.Pose;
import niskowoda.client.world.ProjectileView;
import niskowoda.client.world.UnitView;
import niskowoda.client.world.World;
import niskowoda.client.world.ZoneView;
import niskowoda.core.Unit;
import niskowoda.hero.pomalu.Ground;
import org.joml.Quaternionf;
import org.joml.Vector3f;

/** Pomalu's body, his notch and clump, and what his player sees. Blocks on loan: {@link LoanLooks}; big pieces of ground: {@link GroundLooks}. */
public final class PomaluClient extends HeroClient {
	private static final int BONE = LoanLooks.BONE, WARM = LoanLooks.WARM, HOT = LoanLooks.HOT, MOSS = 0xFFA8B070;
	/** Ticks the torn clump needs from its pit into his arms. */
	private static final int CATCH = 5;

	static final class State {
		/** What he took last with Wyrwa and with the ultimate. */
		Turf clod, slab; Vec3 pit = Vec3.ZERO; int clodAt = -99, slabUntil; final float[] peg = new float[6], pegSpeed = new float[6]; float phase; float share = 1;
	}
	static State state(UnitView u) { if (!(u.data instanceof State)) u.data = new State(); return (State) u.data; }

	/** Last tick on which an enemy of our own Pomalu stood on the way of a waiting block. */
	private static int hotTick = -99;
	static void hot() { hotTick = World.tick; }

	// ---------------------------------------------------------------- body

	@Override public void animate(UnitView u, Animator a, float dt) {
		State s = state(u); double speed = u.velocity().horizontalDistance(); a.loop("a1_loop", u.flag(0) ? 1 : 0); a.loop("ult_loop", World.tick < s.slabUntil && speed < 0.03 && u.onGround() && !u.flag(0) ? 1 : 0);
		float p = a.phase() * 2; if (Math.floor(p) != Math.floor(s.phase) && u.onGround() && speed > 0.05) footfall(u, (int) Math.floor(p)); s.phase = p;
	}

	@Override public void pose(UnitView u, Pose p, float dt) {
		State s = state(u); float step = Math.min(dt, 0.04f); int out = Math.round(u.aux[0]);
		for (int i = 0; i < 6; i++) {
			s.pegSpeed[i] += ((i < out ? 1 : 0) - s.peg[i]) * 480 * step - s.pegSpeed[i] * 16 * step; s.peg[i] += s.pegSpeed[i] * step; int b = p.model.bone("peg" + (i + 1)); if (b < 0) continue;
			NkModel.Bone n = p.model.bones[b]; Vector3f up = new Vector3f(0, 3.2f * s.peg[i], 0).rotateX(rad(n.rx)).rotateY(rad(n.ry)).rotateZ(rad(n.rz)); p.addPos("peg" + (i + 1), up.x, up.y, up.z);
		}
		boolean showcase = u.animator().current().equals("select") || u.animator().current().equals("victory"); p.show("clod_hand", showcase || u.aux[1] > 0 && u.aux[2] <= 0 || u.aux[1] <= 0 && u.aux[0] <= 0); s.share += (u.aux[3] - s.share) * Math.min(1, dt * 14);
	}

	private static float rad(float a) { return (float) Math.toRadians(a); }

	/** Two tonnes of wet sloth. */
	private static void footfall(UnitView u, int n) {
		Vec3 side = Unit.dir(u.bodyYaw() + 90, 0).scale(n % 2 == 0 ? 0.6 : -0.6), at = u.pos.add(side); var l = Minecraft.getInstance().level; if (l == null || at.distanceToSqr(Minecraft.getInstance().gameRenderer.mainCamera().position()) > 34 * 34) return;
		l.playLocalSound(at.x, at.y, at.z, SoundEvent.createVariableRangeEvent(Niskowoda.id("pomalu.step")), SoundSource.PLAYERS, 0.5f, 0.9f + Fx.random.nextFloat() * 0.15f, false);
		BlockState s = l.getBlockState(BlockPos.containing(at.x, at.y - 0.5, at.z)); Fx.p("dust").frames(4).at(at.add(0, 0.08, 0)).spread(0.25).vel(0, 0.03, 0).jitter(0.03).size(0.35f, 0.6f).color(Turf.tint(s, 150), Turf.tint(s, 30)).life(9, 4).spawn(3);
	}

	@Override public void tick(UnitView u) {
		if (World.tick % 9 == u.id % 9) Fx.p("drop").at(u.pos.add(Fx.flat(0.8)).add(0, 0.9 + Fx.random.nextDouble() * 1.1, 0)).gravity(0.035).size(0.12f, 0.09f).color(0xB0C8E0DC).life(13).spawn(); // his fur never dries
		if (u.mine() && World.gauges[5] >= 2 && !u.flag(1)) World.hint(I18n.get("hero.niskowoda.pomalu.zlap", Minecraft.getInstance().options.keyJump.getTranslatedKeyMessage().getString()));
		if (u.flag(1)) { BlockState s = Turf.state(u.aux[4]); Vec3 at = u.socket("grab"); Fx.p("dust").frames(4).at(at).spread(0.5).vel(u.velocity().scale(0.2)).size(0.5f, 0.9f).color(Turf.tint(s, 200), Turf.tint(s, 40)).life(11, 5).spawn(2); Fx.p("streak").at(u.center(1)).spread(1.2).vel(u.velocity().scale(0.6)).stretch(1.5f).size(0.12f, 0.04f).color(0xC0FFFBEA, 0x20F6E8C0).glow().life(7).spawn(2); }
	}

	@Override public void draw(UnitView u, Draw d, float pt) {
		Animator a = u.animator(); if (a == null || !a.pose.built) return; String now = a.current(); State s = state(u);
		if (u.aux[2] > 0 && u.aux[1] > 0) inPaw(u, d, a.pose);
		if (u.flag(0) || now.equals("a1_end") && size(a.pose, "slab_hold") > 0.5f) {
			float t = (World.tick - s.clodAt + pt) / CATCH; Quaternionf q = rotation(a.pose, "slab_hold"); Vec3 at = u.socket("slab"); float share = u.flag(0) ? Math.max(0.12f, s.share) : 1;
			if (t < 1) { double k = GroundLooks.ease(t); Vec3 from = s.pit.add(0, -2, 0); at = from.lerp(at, k).add(0, 2.4 * k * (1 - k), 0); q = new Quaternionf().slerp(q, (float) k); }
			Clump.draw(d, s.clod, at, q, 0.97f, share);
		}
		if (u.flag(1)) { BlockState b = Turf.state(u.aux[4]); Vec3 at = u.socket("grab").add(0, 0.35, 0); d.block(b, at, new Quaternionf().rotateY(rad(180 - u.bodyYaw())).rotateX(-0.2f).rotateZ((float) Math.sin((World.tick + pt) * 0.8) * 0.12f), 1.05f, 63, d.light(at), -1); LoanLooks.rideWay(d, u, pt); }
	}

	/** The next block on his palm, the ones after it piled on top like a cairn. */
	private static void inPaw(UnitView u, Draw d, Pose p) {
		float k = size(p, "block_hand"); if (k < 0.05f) return; Quaternionf q = rotation(p, "block_hand"); Vec3 at = u.socket("muzzle"); int n = Math.min(3, Math.round(u.aux[1])); BlockState first = Turf.state(u.aux[2]), next = u.aux[5] > 0 ? Turf.state(u.aux[5]) : first; float[] scale = {0.98f, 0.56f, 0.34f}; double y = 0.02; Vector3f v = new Vector3f();
		for (int i = 0; i < n; i++) { float s = scale[i] * k; q.transform(v.set(i == 0 ? 0 : i == 1 ? 0.06 : -0.03, y + (i == 0 ? 0 : s / 2), i == 1 ? -0.05 : 0.04)); d.block(i == 0 ? first : next, at.add(v.x, v.y, v.z), i == 0 ? q : new Quaternionf(q).rotateY(i * 0.55f), s, 63, d.light(at), -1); y += i == 0 ? s / 2 : s; }
	}

	private static Quaternionf rotation(Pose p, String bone) { return p.mat[p.model.bone(bone)].getNormalizedRotation(new Quaternionf()); }
	/** Scale that the clips give to a bone, 1 = normal. */
	private static float size(Pose p, String bone) { return p.mat[p.model.bone(bone)].getScale(new Vector3f()).y * 16 / p.model.scale; }

	// ---------------------------------------------------------------- looks

	@Override public void register() {
		LoanLooks.register(); GroundLooks.register(); Looks.onProjectile("pomalu.gruda", new Clod()); Looks.onProjectile("pomalu.karb", new Splinter()); Looks.onProjectile("pomalu.bryla", new Flung()); Looks.onZone("pomalu.karb.nosi", new Tally());
		Looks.onFx("pomalu.wyrwane", e -> { UnitView u = e.on(); if (u == null) return; State s = state(u); s.pit = e.at(); s.clodAt = World.tick; s.share = 1; Fx.shake(e.at(), 0.5f); if (s.clod != null) { s.clod.crumble(e.at(), 15, 0.16, 0.26, 0.26f, 1.1); square(e.at(), s.clod.any(), 1.5, 16, 0.14); } });
		Looks.onFx("pomalu.rozbija", PomaluClient::burst);
		Looks.onFx("pomalu.oslona", e -> { UnitView u = e.on(); if (u == null) return; Vec3 at = e.at().add(e.dir().scale(0.4)); BlockState b = piece(u); Turf.crumbs(b, at, e.dir().scale(0.06), 4, 0.12, 0.14, 0.2f, 0.25); LoanLooks.flash(at, 0.6f); LoanLooks.puffs(b, at, 2, 0.08); });
		Looks.onFx("pomalu.peka", e -> { UnitView u = e.on(); BlockState b = u == null ? null : piece(u); boolean slab = u == null; if (slab) for (UnitView o : World.all()) if (o.model.equals("pomalu") && state(o).slab != null && state(o).slab.origin.distanceToSqr(e.at().multiply(1, 0, 1).add(0, state(o).slab.origin.y, 0)) < 9) b = state(o).slab.any(); if (b == null) b = Turf.state(0); float k = slab ? 2.6f : 1; Fx.shake(e.at(), 0.4f * k); LoanLooks.flash(e.at(), 1.8f * k); for (int i = 0; i < 3; i++) Turf.crumbs(b, e.at(), Vec3.ZERO, 9, 0.2 * k, 0.2, 0.34f * (slab ? 1.5f : 1), k); LoanLooks.puffs(b, e.at(), 10, 0.2 * k); });
		Looks.onFx("pomalu.karb", e -> { LoanLooks.flash(e.at(), 1.4f); Fx.p("shell").at(e.at()).jitter(0.14).vel(0, 0.1, 0).gravity(0.03).size(0.16f, 0.08f).color(0xFFE2C791, 0xFF8A6A4C).randomRoll().spin(18).life(14, 6).spawn(7); Fx.paint(8, (d, t) -> d.sprite(Mat.GLOW, "pomalu_kreska", e.at(), 1.1f + t, 2.2f + 2 * t, 20, 0, 1, Draw.alpha(0xFFF4FAF0, 1 - t * t))); });
		Looks.onFx("pomalu.lapie", e -> { BlockState s = Turf.state(e.a()); LoanLooks.flash(e.at().add(0, 1.6, 0), 1.6f); Turf.crumbs(s, e.at().add(0, 1.6, 0), Vec3.ZERO, 8, 0.14, 0.12, 0.2f, 0.5); LoanLooks.puffs(s, e.at().add(0, -1.6, 0), 8, 0.14); Fx.ring("ring", e.at().add(0, -2, 0), 0.4f, 2.2f, 9, 0xC0F6E8C0); if (e.on() != null && e.on().mine()) Fx.shake(e.at(), 0.3f); });
	}

	/** A block of the clump he carries. */
	private static BlockState piece(UnitView u) { Turf t = state(u).clod; return t == null ? Turf.state(0) : t.any(); }

	/** Dust in the four directions of a square. */
	private static void square(Vec3 at, BlockState s, double r, int n, double speed) { for (int i = 0; i < n; i++) { double a = i * Math.PI * 2 / n; Vec3 o = new Vec3(Math.cos(a), 0, Math.sin(a)); double k = r / Math.max(Math.abs(o.x), Math.abs(o.z)); Fx.p("dust").frames(4).at(at.add(o.scale(k)).add(0, 0.15, 0)).vel(o.scale(speed).add(0, 0.05, 0)).drag(0.12).size(0.55f, 1.1f).color(Turf.tint(s, 210), Turf.tint(s, 40)).life(13, 6).spawn(); } }

	/** The clump comes apart. a = radius */
	private static void burst(FxEvent e) {
		UnitView u = e.on(); Vec3 at = e.at(); Turf t = u == null ? null : state(u).clod; BlockState s = t == null ? Turf.state(0) : t.any(); float r = e.a();
		Fx.shake(at, 0.65f); LoanLooks.flash(at.add(0, 0.4, 0), 3); Fx.ring("ring", at, 0.6f, r, 9, 0xF0F6E8C0); Fx.mark("crack_small", at, r * 0.8f, Fx.random.nextFloat() * 360, 70, 0xB0201A18); square(at, s, 0.7, 18, 0.26); if (t != null) for (int i = 0; i < 2; i++) t.crumble(at.add(0, 0.5, 0), 15, 0.24, 0.32, 0.36f, 0.8);
		Fx.p("leaf_kelp").frames(3).at(at.add(0, 0.6, 0)).vel(0, 0.24, 0).jitter(0.16).gravity(0.025).drag(0.03).size(0.34f).color(0xFF7BA45A, 0xFF706342).randomRoll().spin(11).life(26, 10).spawn(6); Fx.p("dot").mesh("pomalu_gruda").at(at.add(0, 0.6, 0)).vel(0, 0.3, 0).jitter(0.24).gravity(0.045).collide().size(0.8f).spin(16).life(26, 8).spawn(5);
	}

	/** Where he must not dig he throws mud. */
	private static final class Clod implements ProjectileLook {
		@Override public void draw(ProjectileView p, Draw d, float pt) { d.mesh("pomalu_gruda", p.at(pt), LoanLooks.yaw(p.vel), -(p.age + pt) * 24, 0, 1.05f); d.beam(Mat.GLOW, "beam_soft", p.at(pt).subtract(p.vel.scale(1.4)), p.at(pt), 0.05f, 0.6f, 1, 0, 0x6F523E, 0x70A88A66); }
		@Override public void tick(ProjectileView p) { if (p.age % 2 == 0) Fx.p("drop").at(p.pos).spread(0.2).vel(p.vel.scale(0.2)).gravity(0.04).size(0.16f, 0.1f).color(0xFF6F523E).life(9, 4).spawn(); }
		@Override public void end(ProjectileView p, Vec3 at, int how) { Fx.p("splash").frames(4).at(at).spread(0.2).vel(0, 0.03, 0).jitter(0.05).size(0.7f, 1.2f).color(0xF08A6A4E, 0x606F523E).life(9, 3).spawn(4); Fx.p("dot").at(at).vel(0, 0.14, 0).jitter(0.14).gravity(0.04).size(0.2f, 0.1f).color(0xFF6F523E, 0xFF5A4232).collide().life(16, 6).spawn(9); Fx.mark("scorch", at, 0.8f, Fx.random.nextFloat() * 360, 50, 0x80503A2C); }
	}

	private static final class Splinter implements ProjectileLook {
		@Override public void draw(ProjectileView p, Draw d, float pt) { Vec3 at = p.at(pt); d.mesh("pomalu_karb", at, LoanLooks.yaw(p.vel), pitch(p.vel), (p.age + pt) * 50, 1.5f); d.beam(Mat.GLOW, "beam_soft", at.subtract(p.vel.scale(1.6)), at, 0.02f, 0.42f, 1, 0, 0x00F4FAF0, 0xC0F4FAF0); d.beam(Mat.GLOW, "beam_core", at.subtract(p.vel.scale(0.7)), at, 0.02f, 0.1f, 1, 0, 0x00FFFFFF, 0xE0FFFFFF); }
		@Override public void tick(ProjectileView p) { Fx.p("glint").at(p.pos).spread(0.12).size(0.3f, 0).glow().color(0xD0F4FAF0, 0x40E2C791).life(7).spawn(); }
		@Override public void end(ProjectileView p, Vec3 at, int how) { Fx.p("shell").at(at).jitter(0.1).gravity(0.03).size(0.14f, 0.06f).color(0xFFE2C791, 0xFF8A6A4C).randomRoll().spin(18).life(11, 4).spawn(5); }
	}
	private static float pitch(Vec3 v) { return (float) Math.toDegrees(Math.atan2(v.y, v.horizontalDistance())); }

	private static final class Flung implements ProjectileLook {
		@Override public void draw(ProjectileView p, Draw d, float pt) {
			UnitView u = p.source(); float t = p.age + pt; Quaternionf q = Clump.turn(LoanLooks.yaw(p.vel), -t * 9, (float) Math.sin(t * 0.3) * 8); Vector3f c = q.transform(new Vector3f(0, -0.95f, 0)); Vec3 at = p.at(pt); Clump.draw(d, u == null ? null : state(u).clod, at.add(c.x, c.y, c.z), q, 0.95f, 1);
			d.beam(Mat.GLOW, "beam_soft", at.subtract(p.vel.scale(2.4)), at, 0.4f, 2.6f, 1, 0, 0xF6E8C0, 0x80F6E8C0); d.ground(Mat.SOFT, "circle", at, 1.5f, 45, 0x70101018);
		}
		@Override public void tick(ProjectileView p) { UnitView u = p.source(); BlockState s = u == null ? Turf.state(0) : piece(u); Turf.crumbs(s, p.pos.add(0, -0.8, 0), p.vel.scale(0.25), 2, 0.06, 0, 0.24f, 0.7); LoanLooks.puffs(s, p.pos, 1, 0.05); }
	}

	/** The debt sits on somebody: a = unit, b = strokes already used up. Five strokes, the last one across. */
	private static final class Tally implements ZoneLook {
		@Override public void draw(ZoneView z, Draw d, float pt) {
			UnitView u = World.unit((int) z.a); if (u == null || u.dead()) return; float t = z.time(pt), in = Math.min(1, t / 5), left = (z.ticks - t) / z.ticks, bob = (float) Math.sin(t * 0.16) * 0.05f; Vec3 at = u.at(pt).add(0, u.height + 0.95 + bob + (1 - in) * 0.8, 0); int used = Math.round(z.b);
			if (left < 0.2f && (int) (t / 2) % 2 == 1) return;
			for (int i = 0; i < 5; i++) { boolean gone = i < used, across = i == 4; Vec3 p = at.add(d.right.scale(across ? 0 : (i - 1.5) * 0.27)); int c = gone ? 0x50A89878 : 0xFFF4FAF0; float w = across ? 0.34f : 0.3f, h = across ? 1.5f : 0.75f; d.sprite(Mat.SOFT, "pomalu_kreska", p.subtract(d.fwd.scale(-0.03)), w * 1.5f, h * 1.18f, across ? 64 : i * 3 - 4, 0, 1, Draw.alpha(0xC02A1E1C, in)); d.sprite(Mat.GLOW, "pomalu_kreska", p.subtract(d.fwd.scale(across ? 0.04 : 0.02)), w, h, across ? 64 : i * 3 - 4, 0, 1, Draw.alpha(c, in)); }
			d.ground(Mat.GLOW, "ring_dashed", u.at(pt), 1.05f, t * 2, Draw.alpha(LoanLooks.tone(z.enemy()), 0.75f * in)); Vec3 chest = u.center(pt); d.mesh("pomalu_karb", chest.add(d.right.scale(u.width * 0.3)).subtract(d.fwd.scale(u.width * 0.5)), 40, -35, t * 2, 1.2f);
		}
		@Override public void end(ZoneView z) { UnitView u = World.unit((int) z.a); if (u != null) Fx.p("shell").at(u.at(1).add(0, u.height + 0.9, 0)).spread(0.3).jitter(0.06).gravity(0.03).size(0.16f, 0.08f).color(0xFFF4FAF0, 0xFF8A6A4C).randomRoll().spin(14).life(14, 6).spawn(8); }
	}

	// ---------------------------------------------------------------- aim

	@Override public boolean aim(int slot, UnitView u, Draw d, float pt) {
		Vec3 feet = u.at(pt); float t = World.tick + pt;
		if (slot == 2) {
			float yaw = u.yawAt(pt); Vec3 ahead = Unit.dir(yaw, 0); d.strip(Mat.GLOW, "pomalu_dywan", feet.add(ahead.scale(Ground.NEAR)), yaw, (float) (Ground.FAR - Ground.NEAR), 3.2f, 0xE0F6E8C0); for (int i = 0; i < 4; i++) d.strip(Mat.GLOW, "pomalu_slad", feet.add(ahead.scale(10.4 - (i * 2.2 + t * 0.1) % 8.6)), yaw + 180, 1.3f, 1.6f, 0xE0F6E8C0); return true;
		}
		if (slot != 0 && slot != 3) return false; boolean large = slot == 3; double range = large ? 18 : 6; d.ground(Mat.GLOW, "aim_range", feet, (float) range + 0.4f, 0, 0x50FFFFFF); Vec3 g = AimMarker.ground(range, pt); Vec3 at = new Vec3(Math.floor(g.x) + 0.5, Math.floor(g.y - 0.5) + 1, Math.floor(g.z) + 0.5);
		d.ground(Mat.GLOW, large ? "pomalu_plat9" : "pomalu_plat3", at, large ? 4.66f : 1.66f, 0, Draw.alpha(BONE, 0.8f + 0.2f * (float) Math.sin(t * 0.3))); if (large) for (int i = 0; i < 4; i++) { Vec3 o = Unit.dir(i * 90, 0); d.strip(Mat.GLOW, "pomalu_slad", at.add(o.scale(3.1)), i * 90, 1.3f, 1.8f, 0x90F6E8C0); } return true;
	}

	// ---------------------------------------------------------------- own screen

	/** Three blocks in the paw under the crosshair, six pegs above it: a warm one means a block out there that a click calls home. */
	@Override public boolean hud(HudPen p, UnitView u) {
		int out = (int) World.gauges[0], all = Math.max(out, Math.round(u.aux[0])); boolean carry = u.flag(0), hot = World.tick - hotTick < 3 && out > 0; float beat = 0.6f + 0.4f * (float) Math.sin((World.tick + p.pt) * 0.9), ride = World.gauges[5];
		p.rect(-0.75f, -0.75f, 1.5f, 1.5f, -1); int tick = hot ? Draw.mix(BONE, HOT, beat) : 0xE0FFFFFF; float gap = carry ? 9 : hot ? 6 + beat : 7;
		for (int i = 0; i < 4; i++) { p.push(); p.rotate(i * 90 + 45); p.rect(-0.6f, -gap - 3, 1.2f, 3.4f, 0x70101820); p.rect(-0.45f, -gap - 2.8f, 0.9f, 3, tick); p.pop(); } // four claws
		for (int i = 0; i < 6; i++) {
			boolean calls = i < out, lent = i < all; float h = calls ? 5.4f : lent ? 4.2f : 2.4f; p.push(); p.rotate((i - 2.5f) * 11); p.rect(-1.7f, -20.7f - h, 3.4f, h + 1.4f, 0x70101820); p.rect(-1.1f, -20 - h, 2.2f, h, calls ? hot ? Draw.mix(WARM, HOT, beat) : WARM : lent ? BONE : 0x50F6E8C0); p.pop();
		}
		if (carry) {
			p.arc(0, 0, 17, 2.2f, 0.56f, 0.38f, 0x60101820); p.arc(0, 0, 17, 1.6f, 0.56f, 0.38f * World.gauges[6], MOSS); p.arc(0, 0, 17, 2.2f, 0.06f, 0.38f, 0x60101820); p.arc(0, 0, 17, 1.6f, 0.06f, 0.38f * World.gauges[7], World.gauges[7] < 0.25f ? WARM : BONE);
		} else {
			int max = Math.max(1, World.ammoMax), left = World.ammo; float w = 6.4f, x = -(max * (w + 1.8f) - 1.8f) / 2;
			for (int i = 0; i < max; i++) { float a = x + i * (w + 1.8f); boolean has = i < left; int state = i < 4 ? (int) World.gauges[1 + i] : -1, c = !has ? 0x30F6E8C0 : state > 0 ? 0xFF000000 | Turf.tint(Turf.state(state), 255) : 0xFF8A6A4E; p.rect(a - 0.8f, 12.2f, w + 1.6f, w + 1.6f, 0x80101820); p.rect(a, 13, w, w, c); if (has) { p.rect(a, 13, w, 1.3f, 0x60FFFFFF); p.rect(a, 13 + w - 1.3f, w, 1.3f, 0x50000000); } }
			if (World.charge > 0) { p.rect(x - 0.8f, 22, max * (w + 1.8f) - 0.2f, 1.8f, 0x80101820); p.rect(x, 22.3f, (max * (w + 1.8f) - 1.8f) * World.charge, 1.2f, BONE); }
		}
		if (ride < 1) p.arc(0, 0, 27, 1.2f, 0.42f, 0.16f * ride, 0x90F6E8C0); else if (ride >= 2) for (int i = -1; i <= 1; i++) { p.push(); p.rotate(180 + i * 7); p.rect(-0.8f, -31 - (i == 0 ? 1.5f : 0) - 2 * beat, 1.6f, 6, HOT); p.pop(); } // three claws reach for a block
		return true;
	}

	/** The clump would hide the crosshair; the slab wants to be seen. */
	@Override public Vec3 camera(UnitView u) {
		State s = state(u); float in = u.flag(0) ? ramp((World.tick - s.clodAt + World.partial) / 8) : 0, up = World.tick < s.slabUntil ? ramp((s.slabUntil - World.tick - World.partial) / 10) * ramp((World.tick - (s.slabUntil - Ground.UP - Ground.HANG) + World.partial) / 10) : 0; return new Vec3(0.35 * in, 0.75 * in + 0.4 * up, 0.6 * in + 2.5 * up);
	}
	@Override public float zoom(UnitView u) { return u.flag(1) ? 1.12f : 1; }
	private static float ramp(float t) { return (float) Mth.smoothstep(Math.clamp(t, 0f, 1f)); }
}

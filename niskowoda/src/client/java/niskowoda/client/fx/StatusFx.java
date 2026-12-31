package niskowoda.client.fx;

import net.minecraft.util.Mth;
import net.minecraft.world.phys.Vec3;
import niskowoda.client.model.Pose;
import niskowoda.client.world.UnitView;
import niskowoda.client.world.World;
import niskowoda.core.Status;
import niskowoda.core.Status.Type;

/** Common look of status effects on any unit. */
public final class StatusFx {
	private StatusFx() {}

	/** RGB multiplier of the model. */
	public static int tint(UnitView u) { if (u.has(Type.FROZEN)) return 0xA8D8F0; if (u.has(Type.BURN)) return 0xFFC8A0; if (u.has(Type.SLOW)) return 0xC8DCEC; if (u.has(Type.VULNERABLE)) return 0xF0C8D0; return 0xFFFFFF; }

	public static void draw(UnitView u, Pose p, Vec3 at, Draw d, float pt) {
		if (u.dead()) return; float t = World.tick + pt; Vec3 head = u.socket("overhead");
		if (u.has(Type.STUN)) for (int i = 0; i < 4; i++) { double a = t * 0.28 + i * Math.PI / 2; d.sprite(Mat.GLOW, "star", head.add(Math.cos(a) * 0.45, -0.1 + Math.sin(a * 2) * 0.05, Math.sin(a) * 0.45), 0.26f, t * 6 + i * 40, 0xFFFFE58A); }
		if (u.has(Type.SLEEP)) for (int i = 0; i < 2; i++) { float k = (t * 0.028f + i * 0.5f) % 1; d.sprite(Mat.GLOW, "zzz", head.add(d.right.scale(0.25 + k * 0.5 + Math.sin(k * 9) * 0.08)).add(0, k * 1.1, 0), 0.35f + k * 0.4f, -12 + k * 20, Draw.alpha(0xFFE8E4FF, Math.min(1, Math.min(k * 5, (1 - k) * 3)))); }
		if (u.has(Type.SILENCE)) d.sprite(Mat.GLOW, "status_silence", head.add(0, 0.15, 0), 0.42f, 0, 0xFFE8E0F8);
		if (u.has(Type.ROOT) || u.has(Type.TRAPPED)) d.ground(Mat.GLOW, "status_root", at, u.width * 0.9f + 0.3f, 0, 0xD0D8C890);
		if (u.shield > 0.5f && u.hero()) { float k = Math.clamp(u.shield / 160, 0.35f, 1f); d.sprite(Mat.GLOW, "shield", at.add(0, u.height * 0.52, 0), u.height * 1.45f, 0, Draw.alpha(u.mine() ? 0x28C8E8FF : 0x60C8E8FF, k)); }
		if (u.has(Type.INVULNERABLE)) d.sprite(Mat.GLOW, "shield", at.add(0, u.height * 0.52, 0), u.height * 1.6f, t * 2, u.mine() ? 0x20FFE8B0 : 0x80FFE8B0);
	}

	/** Particles, 20 times a second. */
	public static void tick(UnitView u) {
		if (u.dead()) return; Vec3 c = u.center(1); int t = World.tick + u.id;
		if (u.has(Type.BURN) && t % 2 == 0) Fx.p("flame").at(c).spread(u.width * 0.6).vel(0, 0.05, 0).size(0.32f, 0.05f).life(9, 4).glow().frames(4).color(0xFFFFFFFF, 0xFFFF9050).spawn();
		if (u.has(Type.SLOW) && t % 5 == 0) Fx.p("drop").at(c).spread(u.width * 0.6).gravity(0.02).size(0.16f).life(14).color(0xE0A8D8F0).spawn();
		if (u.has(Type.HASTE) && t % 3 == 0 && u.velocity().lengthSqr() > 0.01) Fx.p("streak").at(c).spread(u.width * 0.7).vel(u.velocity().scale(-0.3)).stretch(3).size(0.06f).life(8).glow().color(0xA0E8FFE8).spawn();
		if (u.has(Type.REGEN) && t % 6 == 0) Fx.p("plus").at(c).spread(u.width * 0.7).vel(0, 0.05, 0).size(0.22f, 0.1f).life(16).glow().color(0xF0A8F0B0).spawn();
		if (u.has(Type.SMOKED) && t % 4 == 0) Fx.p("puff").at(c).spread(0.4).vel(0, 0.02, 0).size(0.5f, 0.9f).life(18).color(0x60D8D0C8).spawn();
	}
}

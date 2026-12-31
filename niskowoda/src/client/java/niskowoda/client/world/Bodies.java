package niskowoda.client.world;

import niskowoda.client.model.Pose;
import niskowoda.core.Team;
import niskowoda.core.UnitKind;

/** Parts that code moves on creatures and buildings: team cloth, turning lamps and cranes, gate leaves, damage. */
final class Bodies {
	private Bodies() {}

	private static final int ALLY = 0x6B7BFF, FOE = 0xFF6A5C, NOBODY = 0xD8CDB8;

	private static final String[] CRACKS = {"crack1", "crack2", "crack2_tower", "crack3", "crack3_tower", "crack3_head"}; private static final float[] CRACK_AT = {0.75f, 0.5f, 0.5f, 0.25f, 0.25f, 0.25f};

	/** Clips that play on top of the normal ones, before the pose is made. */
	static void layers(UnitView u, niskowoda.client.model.Animator a, float dt) {
		if (!u.model.equals("brama")) return; u.turned += (u.aux[0] - u.turned) * (1 - (float) Math.exp(-dt * 9)); a.loop("open", u.dead() || u.turned < 0.004f ? 0 : u.turned);
	}

	static void pose(UnitView u, Pose p, float dt) {
		p.cloth = u.team == Team.NEUTRAL ? NOBODY : u.ally() ? ALLY : FOE; if (u.kind != UnitKind.STRUCTURE) return;
		float hp = u.dead() ? 0 : u.hp / u.maxHp, k = 1 - (float) Math.exp(-dt * 9);
		switch (u.model) {
			case "latarnia_mala", "latarnia_wielka" -> { turn(u, k); p.addRot("lamp_head", 0, -u.turned, 0); }
			case "dzwig_maly", "dzwig_wielki" -> { turn(u, k); p.addRot("jib", 0, -u.turned, 0); p.addRot("jib_fallen", 0, -u.turned, 0); } // the attack clip hides the anchor while it lies on the ground
			case "dzwon" -> { // a quarter falls in its clip first, then the shards inside crackN lie in its place; quarter 4 stays until the end
				int n = (int) u.aux[2]; if (n != u.broken) { u.brokenAt = u.broken < 0 ? -1000 : World.tick; u.broken = n; }
				for (int i = 1; i <= 3; i++) { p.show("quarter" + i, i > n || i == n && World.tick - u.brokenAt < 38); p.show("crack" + i, i <= n); }
				return;
			}
			default -> {}
		}
		for (int i = 0; i < CRACKS.length; i++) p.show(CRACKS[i], hp < CRACK_AT[i]);
	}

	private static void turn(UnitView u, float k) { u.turned += net.minecraft.util.Mth.wrapDegrees(u.aux[0] - u.turned) * k; }
}

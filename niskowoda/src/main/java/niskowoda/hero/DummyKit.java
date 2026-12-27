package niskowoda.hero;

import niskowoda.bot.Brain;

/** Stand-in for heroes whose own kit does not exist yet; also the plainest example of a kit. */
public final class DummyKit extends Kit {
	static HeroDef def(String id) {
		HeroDef d = HeroDef.of(id).roles("damage");
		for (int i = 1; i <= 4; i++) d.ability(i == 4 ? "ult" : "a" + i, 8, AbilityDef.Aim.PRESS, 10, 3);
		return d;
	}

	private int nextShot;

	public DummyKit(Hero h) { super(h); }

	@Override protected void weapon() {
		if (!h.in.held(Input.PRIMARY) || m.tick < nextShot) return;
		nextShot = m.tick + h.fireDelay(0.25f);
		h.play("primary");
		m.projectile(h, "dummy", h.muzzle(), h.aimDir(40).scale(2.5)).radius(0.2).life(20)
			.onUnit((p, hit) -> combat.weapon(h, hit.unit(), 15, "dummy", hit.at(), hit.weak())).spawn();
	}

	@Override protected boolean cast(int slot) {
		h.play(slot == 3 ? "ult" : "a" + (slot + 1));
		combat.blast(h, h.pos, 4, 60, 0.6f, "dummy.blast", null);
		return true;
	}

	@Override public void think(Brain b) {
		b.wantRange = 14;
		if (b.target != null) { b.aimAt(b.target, 2.5); b.hold(Input.PRIMARY); if (b.dist < 4) b.press(Input.A1); }
	}
}

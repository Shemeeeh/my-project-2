package niskowoda.hero;

import java.util.ArrayList;
import java.util.Arrays;
import java.util.List;
import net.minecraft.world.phys.Vec3;
import niskowoda.core.HitShape;

/** Fixed facts about a hero, shared by server and client. Each kit class has {@code public static final HeroDef DEF}. */
public final class HeroDef {
	public final String id;
	public float hp = 600, speed = 5.2f;
	/** Movement box. Keep width at most 1.2 and height at most 2.7, or the hero gets stuck in passages. */
	public float width = 0.8f, height = 1.8f;
	public float step = 1.05f;
	/** Height of a normal jump in blocks; 0 = cannot jump. */
	public float jump = 1.25f;
	/** Jumps by itself whenever it touches the ground. */
	public boolean autoHop;
	public boolean dodge = true;
	/** Health regeneration out of combat is common; this is the extra constant part. */
	public List<HitShape> shapes = List.of(HitShape.body(0, 1.8, 0.4));
	/** Shot origin relative to the feet: right, up, forward. */
	public Vec3 muzzle = new Vec3(0.35, 1.3, 0.6);
	/** Camera relative to the feet: side (right shoulder), up, distance back. */
	public Vec3 camera = new Vec3(0.9, 1.75, 3.6);
	public float fov = 1;
	/** 1 easy .. 3 hard */
	public int difficulty = 2;
	/** Lang keys role.niskowoda.X: "damage", "control", "tank", "support", "sniper", "hunter" */
	public List<String> roles = List.of();
	/** Hero accent colour for UI. */
	public int color = 0xFFC8A060;
	public final List<AbilityDef> abilities = new ArrayList<>();
	/** Weapon range used by bots and the crosshair, in blocks. */
	public float range = 20;
	/** Favourite lane: 0 Falochron, 1 Kanal. */
	public int lane = 0;
	/** Meaning of Kit.hud[] slots; free text for the HUD author. */
	public final List<String> gauges = new ArrayList<>();

	private HeroDef(String id) { this.id = id; }

	public static HeroDef of(String id) { return new HeroDef(id); }

	public HeroDef hp(float v) { hp = v; return this; }
	public HeroDef speed(float v) { speed = v; return this; }
	public HeroDef body(float w, float h) { width = w; height = h; return this; }
	public HeroDef step(float v) { step = v; return this; }
	public HeroDef jump(float blocks) { jump = blocks; return this; }
	public HeroDef autoHop() { autoHop = true; return this; }
	public HeroDef noDodge() { dodge = false; return this; }
	public HeroDef shapes(HitShape... s) { shapes = List.of(s); return this; }
	public HeroDef muzzle(double right, double up, double fwd) { muzzle = new Vec3(right, up, fwd); return this; }
	public HeroDef camera(double side, double up, double back) { camera = new Vec3(side, up, back); return this; }
	public HeroDef difficulty(int d) { difficulty = d; return this; }
	public HeroDef roles(String... r) { roles = List.of(r); return this; }
	public HeroDef color(int rgb) { color = 0xFF000000 | rgb; return this; }
	public HeroDef range(float r) { range = r; return this; }
	public HeroDef lane(int l) { lane = l; return this; }
	public HeroDef gauges(String... g) { gauges.addAll(Arrays.asList(g)); return this; }

	/** Adds abilities in order: 1, 2, 3, ultimate. */
	public HeroDef ability(String id, float cooldown, AbilityDef.Aim aim, float range, float size) { abilities.add(new AbilityDef(id, cooldown, 1, aim, range, size, false)); return this; }
	public HeroDef charged(String id, float cooldown, int charges, AbilityDef.Aim aim, float range, float size) { abilities.add(new AbilityDef(id, cooldown, charges, aim, range, size, false)); return this; }
	/** The ability that is better with the lane partner. */
	public HeroDef duet(String id, float cooldown, AbilityDef.Aim aim, float range, float size) { abilities.add(new AbilityDef(id, cooldown, 1, aim, range, size, true)); return this; }

	/** Vanilla-style take-off speed for a jump of the given height. */
	public static double jumpPower(double blocks) {
		if (blocks <= 0) return 0;
		double lo = 0, hi = 3;
		for (int i = 0; i < 24; i++) {
			double mid = (lo + hi) / 2, v = mid, y = 0;
			while (v > 0) { y += v; v = (v - 0.08) * 0.98; }
			if (y < blocks) lo = mid; else hi = mid;
		}
		return hi;
	}
}

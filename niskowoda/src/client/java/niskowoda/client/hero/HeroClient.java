package niskowoda.client.hero;

import niskowoda.client.fx.Draw;
import niskowoda.client.hud.HudPen;
import niskowoda.client.model.Animator;
import niskowoda.client.model.Pose;
import niskowoda.client.world.UnitView;

/**
 * Client side of one hero: effects, extra animation rules, own HUD. One shared object per hero kind; per-unit things go to {@code u.data}.
 * Lives in {@code niskowoda.client.hero.<id>.<Id>Client} with a public constructor without arguments. Every method is optional.
 */
public abstract class HeroClient {
	/** Called once at start-up: register looks with {@code Looks.onFx / onProjectile / onZone}. */
	public void register() {}

	/** Every frame before clips are mixed: keep loops going with {@code a.loop(...)}, show or hide bones by {@code u.flags} and {@code u.aux}. */
	public void animate(UnitView u, Animator a, float dt) {}

	/** Every frame after clips are mixed and before matrices are built: add rotations by hand. */
	public void pose(UnitView u, Pose p, float dt) {}

	/** Every client tick for every living unit of this hero. */
	public void tick(UnitView u) {}

	/** Every frame: extra things in the world around the hero (tethers, trails, auras). */
	public void draw(UnitView u, Draw d, float pt) {}

	/** Event keyed on an animation's timeline ("step", "swing", ...). */
	public void event(UnitView u, String name) {}

	/** Every frame on the pier of the hero select, after the model was posed: things that belong to its picture (a string, a rope). */
	public void stage(Draw d, Pose p, net.minecraft.world.phys.Vec3 at) {}

	/** Own crosshair and gauges, only for the player's own hero. The pen's origin is the screen centre. Return true if the standard crosshair must not be drawn. */
	public boolean hud(HudPen p, UnitView u) { return false; }

	/** Own aim marker while an ability key is held. Return true if the standard marker must not be drawn. */
	public boolean aim(int slot, UnitView u, Draw d, float pt) { return false; }

	/** Opacity of this hero for the player at this screen. {@code common} is the usual value: 0 for a hidden enemy, 0.35 for a hidden ally, 1 otherwise. */
	public float alpha(UnitView u, float common) { return common; }

	/** Multiplier of the field of view for the owner (0.5 = zoomed in twice). */
	public float zoom(UnitView u) { return 1; }

	/** Highest visible point above the feet: health bar, and whether the hero is on the screen at all. */
	public float top(UnitView u) { return u.height; }

	/** Extra pitch of the owner's picture in degrees, negative = up. The aim does not turn with it: only for moves during which nobody aims. */
	public float tilt(UnitView u) { return 0; }

	/** Extra camera offset for the owner: side, up, back in blocks. */
	public net.minecraft.world.phys.Vec3 camera(UnitView u) { return net.minecraft.world.phys.Vec3.ZERO; }
}

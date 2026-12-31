package niskowoda.client.fx;

import java.util.HashMap;
import java.util.HashSet;
import java.util.Map;
import java.util.Set;
import java.util.function.Consumer;
import net.minecraft.world.phys.Vec3;
import niskowoda.Niskowoda;
import niskowoda.client.world.ProjectileView;
import niskowoda.client.world.World;
import niskowoda.client.world.ZoneView;

/** Which effect belongs to which name sent by the server. Hero packages fill it from {@code HeroClient.register}. */
public final class Looks {
	private Looks() {}

	private static final Map<String, Consumer<FxEvent>> FX = new HashMap<>(); private static final Map<String, ProjectileLook> PROJECTILES = new HashMap<>(); private static final Map<String, ZoneLook> ZONES = new HashMap<>(); private static final Map<String, UnitLook> UNITS = new HashMap<>(); private static final Map<String, Consumer<World.Event>> EVENTS = new HashMap<>(); private static final Set<String> TOLD = new HashSet<>();

	public static void onFx(String kind, Consumer<FxEvent> c) { FX.merge(kind, c, (a, b) -> e -> { a.accept(e); b.accept(e); }); }
	public static void onProjectile(String kind, ProjectileLook l) { PROJECTILES.put(kind, l); }
	public static void onZone(String kind, ZoneLook l) { ZONES.put(kind, l); }
	/** Units with this model name are drawn by code. */
	public static void onUnit(String model, UnitLook l) { UNITS.put(model, l); }
	public static void onEvent(String id, Consumer<World.Event> c) { EVENTS.merge(id, c, (a, b) -> e -> { a.accept(e); b.accept(e); }); }

	private static void missing(String what) { if (TOLD.add(what)) Niskowoda.LOG.warn("[nk-script] no look for {}", what); }

	/** Also callable by client code to start an effect locally. */
	public static void fx(FxEvent e) { Consumer<FxEvent> c = FX.get(e.kind()); if (c != null) try { c.accept(e); } catch (RuntimeException x) { Faults.note("fx " + e.kind(), x); } else missing("fx " + e.kind()); }
	public static void event(World.Event e) { Soundscape.event(e); Consumer<World.Event> c = EVENTS.get(e.id()); if (c != null) c.accept(e); }
	public static ProjectileLook projectile(String k) { ProjectileLook l = PROJECTILES.get(k); if (l == null) { missing("projectile " + k); return PLAIN; } return l; }
	public static ZoneLook zone(String k) { ZoneLook l = ZONES.get(k); if (l == null) { missing("zone " + k); return CIRCLE; } return l; }

	/** Null for units with an ordinary model. */
	public static UnitLook unit(String model) { return UNITS.get(model); }

	private static final ProjectileLook PLAIN = new ProjectileLook() {
		@Override public void draw(ProjectileView p, Draw d, float pt) { d.sprite(Mat.GLOW, "dot", p.at(pt), 0.35f * p.size, 0, 0xFFFFE8B0); d.beam(Mat.GLOW, "streak", p.at(pt).subtract(p.vel), p.at(pt), 0.18f * p.size, 1, 0, 0x90FFD890); }
		@Override public void end(ProjectileView p, Vec3 at, int how) { Fx.p("dot").at(at).jitter(0.12).size(0.16f, 0).life(8).glow().color(0xFFFFE0A0).spawn(5); }
	};
	private static final ZoneLook CIRCLE = new ZoneLook() { @Override public void draw(ZoneView z, Draw d, float pt) { d.ground(Mat.GLOW, "circle", z.at(pt), z.radius, z.time(pt) * 2, z.enemy() ? 0x90FF5A4F : 0x905B6CFF); } };
}

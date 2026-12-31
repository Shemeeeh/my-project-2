package niskowoda.client.world;

import java.util.ArrayList;
import java.util.Collection;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import net.minecraft.world.phys.Vec3;
import niskowoda.core.Team;
import niskowoda.hero.HeroDef;
import niskowoda.hero.Heroes;

/** Everything the server told us. Read freely from HUD and effects; written only by {@link Decoder}. */
public final class World {
	private World() {}

	/** We are connected to an arena server. */
	public static boolean arena;
	/** Holes Hopsa has knocked into the moon in this match. */
	public static int moonBites;
	/** The match is loaded for us (playing or watching). */
	public static boolean joined;
	public static int selfId; public static Team team = Team.A; public static boolean spectator;
	public static final Map<Integer, UnitView> units = new LinkedHashMap<>();
	public static final Map<Integer, ProjectileView> projectiles = new LinkedHashMap<>();
	public static final Map<Integer, ZoneView> zones = new LinkedHashMap<>();
	public static int tick, serverTick; public static float partial; public static boolean freezeTime; public static float freezeDt = 0.016f;

	public static UnitView unit(int id) { return units.get(id); }
	/** Our own hero, or null. */
	public static UnitView self() { return selfId == 0 ? null : units.get(selfId); }
	public static boolean playing() { return joined && selfId != 0; }
	public static HeroDef def() { UnitView u = self(); return u == null ? null : Heroes.def(u.model); }
	public static Collection<UnitView> all() { return units.values(); }

	// --- own hero, every tick ---
	public static final class AbilityState { public int charges, left; public float share; public boolean active, unlocked; }
	public static final class ItemState { public String id; public int left, full; }
	public static final AbilityState[] abilities = {new AbilityState(), new AbilityState(), new AbilityState(), new AbilityState()};
	public static int dodgeLeft, ammo = -1, ammoMax, amber, respawn, aiming = -1; public static float charge, moveSpeed, airControl = 1; public static final float[] gauges = new float[8]; public static boolean rooted, inShop, freezeJump; public static final List<ItemState> actives = new ArrayList<>();

	// --- match ---
	public static final class MatchInfo { public int phase, time, snailIn, bossIn, locked; public final int[] levels = {1, 1}, kills = new int[2]; public final float[] xp = new float[2]; public int wind; public boolean ringing; public int[] structures = {}; }
	public static final MatchInfo match = new MatchInfo();
	public static final class Row { public int id, level, kills, deaths, assists, lastHits, earned, damage, structure, healing, respawn, lane; public String name, hero; public Team team; public boolean human, ult; public final List<String> items = new ArrayList<>(); }
	public static List<Row> score = new ArrayList<>();
	public static Row row(int id) { for (Row r : score) if (r.id == id) return r; return null; }
	public static Row selfRow() { return row(selfId); }
	public static Team winner; public static int resultTime;

	// --- lobby ---
	public static final class Seat { public String name = "", hero = ""; public boolean human, ready; }
	public static final Seat[] seats = new Seat[8]; public static int seat = -1, skill = 1, countdown; public static Vec3 lobbyCamera = Vec3.ZERO, lobbyLook = new Vec3(0, 0, 1); public static boolean lobby;
	static { for (int i = 0; i < 8; i++) seats[i] = new Seat(); }

	// --- short-lived news for the HUD ---
	public record Kill(int killer, int victim, int[] helpers, String tag, int streak, int tick) {}
	public record Event(String id, Team team, String arg, int tick) {}
	public static final class Number { public int unit; public float amount; public boolean weak, kill; public int type, tick; public Vec3 at; public float dx, dy; }
	public record Hurt(Vec3 from, float amount, String tag, int tick) {}
	public record Ping(Vec3 at, int kind, int by, int tick) {}
	public static final List<Kill> kills = new ArrayList<>(); public static final List<Event> events = new ArrayList<>(); public static final List<Number> numbers = new ArrayList<>(); public static final List<Hurt> hurts = new ArrayList<>(); public static final List<Ping> pings = new ArrayList<>();
	/** Tick of our last hit, for the hit marker; kind: 0 body, 1 weak spot, 2 kill. */
	public static int hitTick = -100, hitKind;

	/** One line of advice under the crosshair ("jump to get on"); call it every tick while it is true. */
	public static void hint(String text) { hint = text; hintUntil = tick + 3; }
	public static String hint = ""; public static int hintUntil;

	public static void resetMatch() { moonBites = 0; Vision.clear();
		joined = false; selfId = 0; units.clear(); projectiles.clear(); zones.clear(); score = new ArrayList<>(); kills.clear(); events.clear(); numbers.clear(); hurts.clear(); pings.clear(); winner = null; actives.clear(); aiming = -1; respawn = 0; match.phase = 0; match.structures = new int[0];
	}

	public static void disconnect() { resetMatch(); arena = lobby = spectator = false; seat = -1; }

	public static void clientTick() {
		tick++; for (UnitView u : units.values()) u.tick(); projectiles.values().removeIf(p -> { try { return p.tick(); } catch (RuntimeException e) { niskowoda.client.fx.Faults.note("projectile " + p.kind, e); return true; } });
		zones.values().removeIf(z -> { try { return z.tick(); } catch (RuntimeException e) { niskowoda.client.fx.Faults.note("zone " + z.kind, e); return true; } });
		kills.removeIf(k -> tick - k.tick > 140); events.removeIf(k -> tick - k.tick > 110); numbers.removeIf(k -> tick - k.tick > 26); hurts.removeIf(k -> tick - k.tick > 30); pings.removeIf(k -> tick - k.tick > 100);
	}
}

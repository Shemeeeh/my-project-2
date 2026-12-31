package niskowoda.match;

import java.util.ArrayList;
import java.util.List;
import net.minecraft.core.BlockPos;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import niskowoda.core.Team;
import niskowoda.hero.Hero;

/** All gameplay positions of the map, read from markers.json. Index 0 = team A (west), 1 = team B (east). */
public final class Arena {
	public record Spot(String type, Vec3 pos, float yaw, int lane, Team team, int tier, int size) {}
	public record Track(String id, List<Vec3> points) {
		public double length() { double l = 0; for (int i = 1; i < points.size(); i++) l += points.get(i).distanceTo(points.get(i - 1)); return l; }
		/** Point at a distance from the start. */
		public Vec3 at(double s) {
			if (s <= 0) return points.get(0);
			for (int i = 1; i < points.size(); i++) { double l = points.get(i).distanceTo(points.get(i - 1)); if (s <= l) return points.get(i - 1).lerp(points.get(i), l < 1e-6 ? 0 : s / l); s -= l; }
			return points.get(points.size() - 1);
		}
		/** Distance along the track that is closest to the point. */
		public double nearest(Vec3 p) {
			double best = 1e18, at = 0, s = 0;
			for (int i = 1; i < points.size(); i++) {
				Vec3 a = points.get(i - 1), d = points.get(i).subtract(a); double l = d.length(); if (l < 1e-6) continue;
				double t = Math.max(0, Math.min(1, p.subtract(a).dot(d) / (l * l))); double q = a.add(d.scale(t)).distanceToSqr(p);
				if (q < best) { best = q; at = s + t * l; } s += l;
			}
			return at;
		}
	}
	/** Movement shortcut for bots: walk to a, end up at b. */
	public record Link(String type, Vec3 a, Vec3 b) {}
	/** Water that shoots everybody who steps in up to another floor. */
	public record Geyser(Vec3 pos, Vec3 land, double radius) {}
	/** Slippery ramp: fast downwards. */
	public record Slide(Track track, double width) {}
	public record Area(String id, String zone, AABB box) {}

	public int minY = 32;
	public final List<Vec3>[] spawns = lists();
	public final Vec3[] fountain = new Vec3[2];
	/** Where bots stand to be healed: the closest place to the fountain that can be walked to. */
	public final Vec3[] rest = new Vec3[2];
	public double fountainRadius = 10;
	public final List<Spot> structures = new ArrayList<>();
	/** Lane tracks from west to east; 0 Falochron, 1 Kanal. */
	public final Track[] lanes = new Track[2];
	public final List<Spot> camps = new ArrayList<>();
	public final List<Spot> shops = new ArrayList<>();
	public Vec3 boss; public final List<Vec3> altars = new ArrayList<>();
	/** Snail: from the middle to pond A and to pond B. */
	public final Track[] snail = new Track[2];
	/** Manta flights, index team * 2 + lane, from base to lane. */
	public final Track[] mantas = new Track[4];
	public final List<Link> links = new ArrayList<>();
	public final List<Geyser> geysers = new ArrayList<>();
	public final List<Slide> slides = new ArrayList<>();
	public double killY = 40;
	public final List<Area> areas = new ArrayList<>();
	public Vec3 lobbyCamera = new Vec3(0, 95, 40), lobbyLook = new Vec3(0, 66, 0);
	private final List<AABB> protectedBoxes = new ArrayList<>();

	@SuppressWarnings("unchecked") private static List<Vec3>[] lists() { return new List[]{new ArrayList<Vec3>(), new ArrayList<Vec3>()}; }

	public Vec3 spawn(Hero h) { List<Vec3> l = spawns[h.team.ordinal()]; int i = 0; for (Hero o : h.match.heroes) { if (o == h) break; if (o.team == h.team) i++; } return l.get(i % l.size()); }

	/** Ground within 4 blocks of buildings cannot be changed. */
	public boolean isProtected(BlockPos p) { for (AABB b : protectedBoxes) if (b.contains(p.getX() + 0.5, p.getY() + 0.5, p.getZ() + 0.5)) return true; return false; }

	public void protect(AABB b) { protectedBoxes.add(b); }

	/** Id of the named place that contains the point, for the HUD; empty when none. */
	public String areaAt(Vec3 p) { for (Area a : areas) if (a.box.contains(p)) return a.id; return ""; }

	public boolean inZone(String zone, Vec3 p) { for (Area a : areas) if (a.zone.equals(zone) && a.box.contains(p)) return true; return false; }

	/** 0 or 1 for points on a lane, -1 elsewhere. */
	public int laneAt(Vec3 p) { return p.z < -34 && p.z > -64 ? 0 : p.z > 29 && p.z < 60 ? 1 : -1; }
}

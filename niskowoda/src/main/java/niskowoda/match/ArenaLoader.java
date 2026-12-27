package niskowoda.match;

import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import java.util.ArrayList;
import java.util.List;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import niskowoda.core.Team;

/** Reads markers.json into an {@link Arena}. */
public final class ArenaLoader {
	private ArenaLoader() {}

	public static Arena load(JsonObject o) {
		Arena a = new Arena(); JsonObject sp = o.getAsJsonObject("spawns"), f = o.getAsJsonObject("fountain");
		for (int t = 0; t < 2; t++) { String k = t == 0 ? "a" : "b"; a.spawns[t].addAll(line(sp.get(k))); a.fountain[t] = vec(f.get(k)); }
		if (f.has("radius")) a.fountainRadius = f.get("radius").getAsDouble();
		for (JsonElement e : o.getAsJsonArray("structures")) { JsonObject s = e.getAsJsonObject(); a.structures.add(new Arena.Spot(s.get("type").getAsString(), vec(s.get("pos")), num(s, "yaw", 0), (int) num(s, "lane", -1), team(s), 0, 0)); }
		JsonArray l = o.getAsJsonArray("lanes"); for (int i = 0; i < 2; i++) a.lanes[i] = new Arena.Track("lane" + i, line(l.get(i)));
		for (JsonElement e : arr(o, "camps")) { JsonObject s = e.getAsJsonObject(); a.camps.add(new Arena.Spot(s.get("type").getAsString(), vec(s.get("pos")), 0, -1, Team.NEUTRAL, 0, 0)); }
		for (JsonElement e : arr(o, "shops")) { JsonObject s = e.getAsJsonObject(); a.shops.add(new Arena.Spot("shop", vec(s.get("pos")), num(s, "yaw", 0), -1, team(s), 0, 0)); }
		if (o.has("boss")) a.boss = vec(o.get("boss")); for (JsonElement e : arr(o, "altars")) a.altars.add(vec(e));
		if (o.has("snail")) { JsonObject s = o.getAsJsonObject("snail"); a.snail[0] = new Arena.Track("snail_a", line(s.get("a"))); a.snail[1] = new Arena.Track("snail_b", line(s.get("b"))); }
		if (o.has("mantas")) { JsonObject s = o.getAsJsonObject("mantas"); String[] k = {"a0", "a1", "b0", "b1"}; for (int i = 0; i < 4; i++) if (s.has(k[i])) a.mantas[i] = new Arena.Track(k[i], line(s.get(k[i]))); }
		for (JsonElement e : arr(o, "links")) { JsonObject s = e.getAsJsonObject(); a.links.add(new Arena.Link(s.get("type").getAsString(), vec(s.get("a")), vec(s.get("b")))); }
		for (JsonElement e : arr(o, "areas")) { JsonObject s = e.getAsJsonObject(); JsonArray b = s.getAsJsonArray("box"); a.areas.add(new Arena.Area(s.get("id").getAsString(), s.has("zone") ? s.get("zone").getAsString() : s.get("id").getAsString(), new AABB(b.get(0).getAsDouble(), b.get(1).getAsDouble(), b.get(2).getAsDouble(), b.get(3).getAsDouble(), b.get(4).getAsDouble(), b.get(5).getAsDouble()))); }
		if (o.has("lobby")) { JsonObject s = o.getAsJsonObject("lobby"); a.lobbyCamera = vec(s.get("camera")); a.lobbyLook = vec(s.get("look")); }
		for (int t = 0; t < 2; t++) { Vec3 c = a.fountain[t]; a.protect(new AABB(c.x - 14, c.y - 6, c.z - 14, c.x + 14, c.y + 10, c.z + 14)); }
		return a;
	}

	/** Adds geysers, slides and the depth that nobody survives. */
	public static Arena extra(Arena a, JsonObject o) {
		for (JsonElement e : arr(o, "geysers")) { JsonObject s = e.getAsJsonObject(); a.geysers.add(new Arena.Geyser(vec(s.get("pos")), vec(s.get("land")), num(s, "radius", 1.8f))); }
		for (JsonElement e : arr(o, "slides")) { JsonObject s = e.getAsJsonObject(); a.slides.add(new Arena.Slide(new Arena.Track("slide", line(s.get("points"))), num(s, "width", 4))); }
		a.killY = num(o, "kill_y", 40); return a;
	}

	private static JsonArray arr(JsonObject o, String k) { return o.has(k) ? o.getAsJsonArray(k) : new JsonArray(); }
	private static float num(JsonObject o, String k, float d) { return o.has(k) ? o.get(k).getAsFloat() : d; }
	private static Vec3 vec(JsonElement e) { JsonArray a = e.getAsJsonArray(); return new Vec3(a.get(0).getAsDouble(), a.get(1).getAsDouble(), a.get(2).getAsDouble()); }
	private static List<Vec3> line(JsonElement e) { List<Vec3> l = new ArrayList<>(); for (JsonElement x : e.getAsJsonArray()) l.add(vec(x)); return l; }
	private static Team team(JsonObject o) { String t = o.has("team") ? o.get("team").getAsString() : "n"; return t.equals("a") ? Team.A : t.equals("b") ? Team.B : Team.NEUTRAL; }
}

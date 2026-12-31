package niskowoda.match;

import java.util.ArrayList;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.phys.Vec3;
import niskowoda.bot.Brain;
import niskowoda.core.Dmg;
import niskowoda.core.Team;
import niskowoda.core.Unit;
import niskowoda.hero.Hero;
import niskowoda.item.ItemList;

/** Test commands used by tools/play.sh scripts and by operators through /nk. Documented in tools/README.md. */
public final class DevCommands {
	private DevCommands() {}

	private static void navtest(Match m) {
		Arena a = m.arena; java.util.LinkedHashMap<String, Vec3> at = new java.util.LinkedHashMap<>(); int bad = 0, n = 0; long all = 0, worst = 0;
		for (int t = 0; t < 2; t++) at.put("spawn" + t, a.spawns[t].get(0)); for (int l = 0; l < 2; l++) for (double d = 6; d < a.lanes[l].length(); d += 24) at.put("lane" + l + "_" + (int) d, a.lanes[l].at(d));
		int i = 0; for (Arena.Spot s : a.camps) at.put("camp" + i++ + "_" + s.type(), s.pos()); i = 0; for (Arena.Spot s : a.shops) at.put("shop" + i++, s.pos()); i = 0; for (Vec3 v : a.altars) at.put("altar" + i++, v); if (a.boss != null) at.put("boss", a.boss);
		i = 0; for (Arena.Geyser g : a.geysers) { at.put("geyser" + i, g.pos()); at.put("geyserland" + i++, g.land()); } i = 0; for (Arena.Slide s : a.slides) { at.put("slide" + i, s.track().at(0)); at.put("slideend" + i++, s.track().at(s.track().length())); }
		for (int t = 0; t < 2; t++) if (a.snail[t] != null) for (double d = 0; d < a.snail[t].length(); d += 15) at.put("snail" + t + "_" + (int) d, a.snail[t].at(d));
		double[][] sizes = {{0.8, 2.2}, {0.9, 2.7}, {1.2, 2.6}};
		for (double[] s : sizes) { m.nav.body(s[0], s[1]); for (var f : at.entrySet()) for (var to : java.util.List.of(a.rest[0], a.rest[1], a.lanes[0].at(a.lanes[0].length() / 2), a.lanes[1].at(a.lanes[1].length() / 2))) for (int back = 0; back < (f.getKey().startsWith("spawn") ? 1 : 2); back++) { // nobody has to climb back up to the spawn balcony
			Vec3 p = back == 0 ? f.getValue() : to, q = back == 0 ? to : f.getValue(); long t0 = System.nanoTime(); var path = m.nav.path(p, q, 60000); long took = (System.nanoTime() - t0) / 1000; all += took; worst = Math.max(worst, took); n++;
			if (!m.nav.reached) { bad++; niskowoda.Niskowoda.LOG.info("[nk-script] NO WAY size {} {} {} {} ends at {} after {} floors", s, back == 0 ? "from" : "to", f.getKey(), back == 0 ? "to " + q : "from " + p, path.isEmpty() ? "-" : path.get(path.size() - 1), m.nav.looked); }
		} }
		niskowoda.Niskowoda.LOG.info("[nk-script] navtest: {} ways, {} impossible, {} floors, {} us on average, {} us at worst, {} of {} shortcuts usable", n, bad, m.nav.count(), all / Math.max(1, n), worst, m.nav.usable, m.nav.links);
	}

	public static void run(Game g, ServerPlayer p, String line) {
		String[] a = line.trim().split("\\s+"); Match m = g.match; Hero me = g.hero(p);
		switch (a[0]) {
			case "match" -> { Game.Seat s = g.seat(p); if (a.length > 1 && s != null) s.hero = a[1]; if (a.length > 2) g.skill = Integer.parseInt(a[2]); if (a.length > 3 && s != null) g.seats.get(s.team == Team.A ? 4 : 0).hero = a[3]; g.start(false); g.match.director.countdown = 5; }
			case "sandbox" -> { Game.Seat s = g.seat(p); if (a.length > 1 && s != null) s.hero = a[1]; if (a.length > 2 && s != null) g.seats.get(s.team == Team.A ? 4 : 0).hero = a[2]; g.start(true); g.match.director.countdown = 2; for (Hero h : g.match.heroes) if (h.player == null) { h.brain = null; } }
			case "end" -> g.endMatch();
			case "go" -> { if (m != null) m.director.countdown = 1; }
			case "tp" -> me.teleport(new Vec3(d(a[1]), d(a[2]), d(a[3])));
			case "level" -> m.director.setLevel(me.team, Integer.parseInt(a[1]));
			case "levels" -> { m.director.setLevel(Team.A, Integer.parseInt(a[1])); m.director.setLevel(Team.B, Integer.parseInt(a[1])); }
			case "amber" -> me.gain(Integer.parseInt(a[1]));
			case "item" -> { me.amber += 9999; boolean dead = me.dead; me.dead = true; me.items.buy(ItemList.ALL.get(a[1])); me.dead = dead; me.amber -= 9999; }
			case "ready" -> { for (Hero h : m.heroes) for (var ab : h.abilities) ab.reset(); }
			case "god" -> me.status.add(niskowoda.core.Status.Type.INVULNERABLE, "dev", 1, 1000000);
			case "heal" -> { for (Hero h : m.heroes) h.hp = h.maxHp; }
			// hurt n [index|id]
			case "hurt" -> { Hero h = a.length > 2 ? find(m, a[2], me) : me; m.combat.deal(null, h, (float) d(a[1]), Dmg.Type.TRUE, "dev", h.center(), false); }
			// put <index 0..7 | hero id> x y z [yaw]: moves another hero
			case "put" -> { Hero h = find(m, a[1], me); h.teleport(new Vec3(d(a[2]), d(a[3]), d(a[4]))); if (a.length > 5) h.yaw = (float) d(a[5]); }
			// bring <index|id> right up forward: relative to me, facing me
			case "bring" -> { Hero h = find(m, a[1], me); if (h.dead) h.respawn(); Vec3 q = me.pos.add(me.lookFlat().scale(d(a[4]))).add(Unit.dir(me.yaw + 90, 0).scale(d(a[2]))).add(0, d(a[3]), 0); h.teleport(q); h.yaw = me.yaw + 180; h.pitch = 0; h.status.clear(); }
			case "brain" -> { Hero h = find(m, a[1], me); h.brain = a.length > 2 && a[2].equals("off") ? null : new Brain(h, a.length > 2 ? Integer.parseInt(a[2]) : 1); h.in.clear(); }
			case "brains" -> { for (Hero h : m.heroes) if (h.player == null || a.length > 1 && a[1].equals("all")) h.brain = new Brain(h, g.skill); }
			// press <index|id> <slot 0..3|p|s|d> : a bot hero uses a button for 5 ticks
			case "press" -> { Hero h = find(m, a[1], me); int bit = switch (a[2]) { case "p" -> 1; case "s" -> 2; case "d" -> niskowoda.hero.Input.DODGE; default -> niskowoda.hero.Input.ability(Integer.parseInt(a[2])); }; h.brain = null; h.botAim = me.center(); h.face(me.center()); h.in.receive(bit); m.director.later(6, () -> h.in.receive(0)); }
			case "spawn" -> { Vec3 at = me.pos.add(me.lookFlat().scale(a.length > 2 ? d(a[2]) : 8)); Team t = a.length > 3 && a[3].equals("ally") ? me.team : me.team.opposite(); switch (a[1]) { case "tarczak", "procarz", "taran" -> m.add(new Minion(m, t, Minion.Type.valueOf(a[1].toUpperCase()), me.lane, at.add(0, 1, 0), 0)); case "dzwoniak", "meduza" -> m.add(new Camp(m, new Arena.Spot(a[1], at, 0, -1, Team.NEUTRAL, 0, 0), at.add(0, 1, 0))); case "pustelnik" -> m.add(new Boss(m, Team.NEUTRAL, at.add(0, 1, 0), 0)); default -> {} } }
			case "kill" -> { if (a.length > 1 && a[1].equals("minions")) { for (Unit u : new ArrayList<>(m.units())) if (u instanceof Minion) u.remove(); } else { Hero h = find(m, a[1], me); m.combat.deal(me, h, 99999, Dmg.Type.TRUE, "dev", h.center(), false); } }
			// slow 4: four ticks per second, so that a slow machine can photograph every tick; slow 20 = normal
			case "slow" -> g.server.tickRateManager().setTickRate(Float.parseFloat(a[1]));
			case "time" -> m.director.time = Integer.parseInt(a[1]) * 20;
			case "win" -> m.director.finish(a[1].equals("a") ? Team.A : Team.B);
			// smash a 0 small|big|gate|bell
			case "smash" -> { for (Structure s : m.director.structures()) { boolean k = switch (a[3]) { case "small" -> s.type.attacks() && !s.type.big(); case "big" -> s.type.big(); case "gate" -> s.type == Structure.Type.GATE; default -> s.type == Structure.Type.BELL; }; if (k && s.team == (a[1].equals("a") ? Team.A : Team.B) && (s.lane == Integer.parseInt(a[2]) || s.type == Structure.Type.BELL)) { s.status.clear(); if (s.type != Structure.Type.BELL) s.hp = 1; m.combat.deal(me, s, 99999, Dmg.Type.TRUE, "dev", s.center(), false); } } }
			case "angerboss" -> { for (Unit u : new ArrayList<>(m.units())) if (u.isBoss()) { me.lastDealtTick = m.tick; m.combat.deal(me, u, 10, Dmg.Type.TRUE, "dev", u.center(), false); } }
			// watch: a bot takes over my hero for good and I only look on; for matches of eight bots
			case "watch" -> { Brain.trace = true; me.player = null; me.brain = new Brain(me, g.skill); me.in.clear(); p.setGameMode(net.minecraft.world.level.GameType.SPECTATOR); m.sendAll(p, null); }
			// navtest: can bodies of every size walk between all the places that matter?
			case "navtest" -> navtest(m);
			case "barriers" -> { for (var z : m.zones()) if (z.barrier != null) niskowoda.Niskowoda.LOG.info("[nk-script] barrier {} hp {}/{}", z.kind, z.barrier.hp, z.barrier.maxHp); }
			case "trace" -> Brain.trace = true;
			case "killboss" -> { for (Unit u : new ArrayList<>(m.units())) if (u.isBoss()) m.combat.deal(me, u, 99999, Dmg.Type.TRUE, "dev", u.center(), false); }
			case "sandboxoff" -> m.director.sandbox = false;
			default -> niskowoda.Niskowoda.LOG.warn("[nk-script] unknown server command {}", a[0]);
		}
	}

	private static double d(String s) { return Double.parseDouble(s); }

	/** Index, or hero id (enemy first), or "me". */
	private static Hero find(Match m, String s, Hero me) { if (s.equals("me")) return me; if (Character.isDigit(s.charAt(0))) return m.heroes.get(Integer.parseInt(s)); Hero ally = null; for (Hero h : m.heroes) if (h.def.id.equals(s) && h != me) { if (h.team != me.team) return h; ally = h; } if (ally != null) return ally; throw new IllegalArgumentException("No hero " + s); }
}

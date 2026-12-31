package niskowoda.match;

import java.util.ArrayList;
import java.util.List;
import net.minecraft.network.FriendlyByteBuf;
import net.minecraft.world.phys.Vec3;
import niskowoda.core.Dmg;
import niskowoda.core.Status;
import niskowoda.core.Team;
import niskowoda.core.Unit;
import niskowoda.core.Zone;
import niskowoda.hero.Hero;
import niskowoda.item.Items;
import niskowoda.net.Net;

/** Runs the match clock: waves, camps, bosses, income, levels, the returning sea and the end. */
public final class Director {
	public enum Phase { COUNTDOWN, PLAY, OVER }

	private static final int[] XP = {0, 1500, 3400, 5800, 8800, 12200, 16000, 20200, 24600, 29200, 34000, 39000};
	public static final int WAVE = 600, CAMP_START = 2400, CAMP_BACK = 1500, SNAIL_FIRST = 4200, SNAIL_EVERY = 5400, BOSS_FIRST = 10800, BOSS_EVERY = 7200, SEA = 21600, END = 26400;

	private final Match m;
	public Phase phase = Phase.COUNTDOWN;
	/** Ticks since the gates opened. */
	public int time;
	public int countdown = 200;
	public Team winner;
	public int overAt;
	public final float[] xp = new float[2]; public final int[] levels = {1, 1}, kills = new int[2];
	private final List<Structure> structures = new ArrayList<>();
	private final int[] campBack;
	private Snail snail; private Boss boss; private int bossBack = BOSS_FIRST, snailBack = SNAIL_FIRST;
	/** After the boss falls: progress of each altar bell 0..1 per team. */
	private boolean ringing; private int ringUntil; private final float[] ring = new float[4]; private final Zone[] ringZones = new Zone[2];
	private int nextWind = 800, windUntil; private float windDir; private int nextTide = 1200; private Zone tide;
	private boolean seaWarned; private int waveNo;
	/** Sandbox for tests and training: no waves, no end. */
	public boolean sandbox;

	Director(Match m) { this.m = m; campBack = new int[64]; }

	public void setup() {
		for (Arena.Spot s : m.arena.structures) { Structure st = new Structure(m, s.team(), Structure.Type.valueOf(s.type()), s.lane(), s.pos(), s.yaw()); structures.add(st); m.add(st); }
		for (int t = 0; t < 2; t++) for (int l = 0; l < 2; l++) if (m.arena.mantas[t * 2 + l] != null) m.add(new Manta(m, Team.of(t), l, m.arena.mantas[t * 2 + l]));
		for (int i = 0; i < campBack.length; i++) campBack[i] = CAMP_START;
	}

	public List<Structure> structures() { return structures; }

	// ================================================================ clock

	private record Later(int at, Runnable run) {}
	private final List<Later> later = new ArrayList<>();
	/** Runs once after some ticks, no matter who dies. */
	public void later(int ticks, Runnable r) { later.add(new Later(m.tick + ticks, r)); }

	void tick() {
		for (Later l : new ArrayList<>(later)) if (m.tick >= l.at) { later.remove(l); l.run.run(); }
		if (phase == Phase.COUNTDOWN) { if (countdown % 20 == 0 && countdown <= 60 && countdown > 0) m.event("odliczanie", Team.NEUTRAL, "" + countdown / 20); if (--countdown <= 0) { phase = Phase.PLAY; m.event("start", Team.NEUTRAL, ""); for (Structure s : structures()) if (s.type == Structure.Type.BELL) s.play("attack"); } return; }
		if (phase == Phase.OVER) return;
		time++;
		if (sandbox) { clean(); ways(); return; }
		if (time % 20 == 0) for (Hero h : m.heroes) h.gain(time % 40 == 0 ? 2 : 1);
		waves(); camps(); snail(); boss(); weather(); clean();
		if (time == SEA - 1200) m.event("morze_wraca", Team.NEUTRAL, "60");
		if (time >= SEA) sea();
		if (time >= END) decide();
	}

	private void clean() {
		for (Unit u : m.units()) if (u instanceof Minion x && x.gone() || u instanceof Camp c && c.gone() || u instanceof Boss b && b.gone()) u.remove();
	}

	private void waves() {
		if (time % WAVE != 100) return;
		waveNo++; boolean ram = waveNo % 3 == 0 || time > 14400;
		for (int t = 0; t < 2; t++) for (int l = 0; l < 2; l++) {
			Arena.Track tr = m.arena.lanes[l]; double len = tr.length(); Team team = Team.of(t); int n = 0;
			List<Minion.Type> w = new ArrayList<>(List.of(Minion.Type.TARCZAK, Minion.Type.TARCZAK, Minion.Type.PROCARZ, Minion.Type.PROCARZ)); if (ram) w.add(2, Minion.Type.TARAN); if (time > SEA) { w.add(0, Minion.Type.TARCZAK); w.add(Minion.Type.PROCARZ); }
			for (Minion.Type ty : w) {
				double s = 4 + (w.size() - n) * 1.4; double side = (n % 2 == 0 ? -1 : 1) * 1.1; n++; Vec3 p = tr.at(t == 0 ? s : len - s), q = tr.at(t == 0 ? s + 1 : len - s - 1); Vec3 d = q.subtract(p).normalize();
				m.add(new Minion(m, team, ty, l, p.add(-d.z * side, 0.2, d.x * side), side));
			}
		}
		m.sound("fala.rog", new Vec3(-90, 70, 0), 3, 1); m.sound("fala.rog", new Vec3(90, 70, 0), 3, 1);
	}

	private void camps() {
		if (time > SEA) return;
		for (int i = 0; i < m.arena.camps.size(); i++) {
			Arena.Spot s = m.arena.camps.get(i); if (campBack[i] < 0) { boolean any = false; for (Unit u : m.units()) if (u instanceof Camp c && c.home == s && !c.dead) { any = true; break; } if (!any) campBack[i] = time + CAMP_BACK; continue; }
			if (time < campBack[i]) continue; campBack[i] = -1; int n = s.type().equals("meduza") ? 3 : 2;
			for (int k = 0; k < n; k++) { double a = k * Math.PI * 2 / n; m.add(new Camp(m, s, m.ground(s.pos().add(Math.cos(a) * 1.8, 1, Math.sin(a) * 1.8)))); }
		}
	}

	private void snail() {
		if (snail != null && snail.removed) { snail = null; snailBack = time + SNAIL_EVERY; }
		if (snail == null && time >= snailBack && time < SEA && m.arena.snail[0] != null) { snail = m.add(new Snail(m)); m.event("slimak", Team.NEUTRAL, ""); }
	}

	void onSnail(Team t, Vec3 at) { m.event("slimak_koniec", t, ""); m.fx("amber.rain", null, at, Vec3.ZERO, 0, 0); int v = 350 + time / 60; for (Hero h : m.heroes) if (h.team == t) h.gain(v); addXp(t, v * 3); }

	private void boss() {
		if (boss != null && boss.removed) boss = null;
		if (boss == null && !ringing && time >= bossBack && m.arena.boss != null) { boss = m.add(new Boss(m, Team.NEUTRAL, m.arena.boss, 0)); bossBack = Integer.MAX_VALUE; m.event("pustelnik", Team.NEUTRAL, ""); }
		if (!ringing) return;
		for (int i = 0; i < m.arena.altars.size() && i < 2; i++) {
			int[] n = new int[2]; for (Hero h : m.heroes) if (!h.dead && h.pos.distanceToSqr(m.arena.altars.get(i)) < 9) n[h.team.ordinal()]++;
			for (int t = 0; t < 2; t++) { int k = i * 2 + t; ring[k] = n[t] > 0 && n[1 - t] == 0 ? ring[k] + 1 / 80f : Math.max(0, ring[k] - 1 / 60f); if (ring[k] >= 1) { summon(Team.of(t), i); return; } }
			if (ringZones[i] != null && time % 4 == 0) { float a = Math.max(ring[i * 2], ring[i * 2 + 1]); if (Math.abs(ringZones[i].a - a) > 0.01) { ringZones[i].a = a; ringZones[i].b = ring[i * 2] >= ring[i * 2 + 1] ? 1 : 2; m.sendZone(ringZones[i]); } }
		}
		if (time > ringUntil) stopRinging();
	}

	private void stopRinging() { ringing = false; bossBack = time + BOSS_EVERY; for (int i = 0; i < 2; i++) if (ringZones[i] != null) { ringZones[i].cancel(); ringZones[i] = null; } }

	private void summon(Team t, int altar) {
		stopRinging(); int lane = weakLane(t.opposite()); Arena.Track tr = m.arena.lanes[lane]; double len = tr.length(), s = len * (t == Team.A ? 0.38 : 0.62);
		m.add(new Boss(m, t, m.ground(tr.at(s).add(0, 1, 0)), lane)); m.event("pustelnik_wezwany", t, "" + lane); m.sound("dzwon.wielki", m.arena.altars.get(altar), 4, 1);
	}

	/** Lane where the given team has lost more. */
	private int weakLane(Team t) { float[] hp = new float[2]; for (Structure s : structures) if (s.team == t && s.lane >= 0 && s.lane < 2 && !s.dead) hp[s.lane] += s.hp; return hp[0] <= hp[1] ? 0 : 1; }

	/** Geysers, slides and the bottom of the world. */
	private void ways() {
		for (Hero h : m.heroes) {
			if (h.dead) continue;
			if (h.pos.y < m.arena.killY) { h.teleport(m.ground(m.arena.lanes[h.lane].at(m.arena.lanes[h.lane].length() * (h.team == Team.A ? 0.25 : 0.75)).add(0, 1, 0))); continue; }
			if (h.forced() || h.rooted()) continue;
			for (Arena.Geyser g : m.arena.geysers) if (Math.hypot(h.pos.x - g.pos().x, h.pos.z - g.pos().z) < g.radius() && Math.abs(h.pos.y - g.pos().y) < 1.5) { m.fx("way.geyser", h, g.pos()); m.sound("common.geyser", g.pos(), 1.2f, 1); h.leap(g.land().add((m.random.nextDouble() - 0.5) * 2, 0, (m.random.nextDouble() - 0.5) * 2), 26, 6, null); break; }
			if (h.onGround) for (Arena.Slide s : m.arena.slides) { java.util.List<Vec3> p = s.track().points(); Vec3 a = p.get(0), b = p.get(p.size() - 1); if (h.pos.y > b.y - 0.5 && h.pos.y < a.y + 0.5 && Math.abs(h.pos.x - a.x) < s.width() / 2 && (h.pos.z - a.z) * (h.pos.z - b.z) < 0 && h.vel.dot(b.subtract(a)) > 0.02) { h.status.add(Status.Type.HASTE, "slide", 0.7f, 8); break; } }
		}
	}

	private void weather() {
		ways();
		if (time >= nextWind) { nextWind = time + 800; windDir = m.random.nextBoolean() ? 1 : -1; m.event("podmuch", Team.NEUTRAL, windDir > 0 ? "s" : "n"); windUntil = time + 100; }
		if (time < windUntil && time > windUntil - 80) for (Hero h : m.heroes) if (!h.dead && m.arena.inZone("falochron", h.pos) && h.pos.y > 72 && !h.def.id.equals("kafel") && !h.forced() && !h.status.has(Status.Type.UNSTOPPABLE)) h.push(new Vec3(0, h.onGround ? 0 : 0.012, windDir * (h.onGround ? 0.022 : 0.034)));
		if (time >= nextTide) { nextTide = time + 1200; m.event("cofka", Team.NEUTRAL, ""); Arena.Track t = m.arena.lanes[1]; double len = t.length(); Vec3 a = t.at(len * 0.24), b = t.at(len * 0.76); tide = m.zone(null, "cofka", a.add(0, 0, 0), (float) a.distanceTo(b) / 2, 300).data((float) a.distanceTo(b), 5).yaw(-90).spawn(); }
		if (tide != null && !tide.dead && tide.age > 30) for (Unit u : m.units()) if (u.alive() && (u instanceof Hero || u instanceof Minion) && tide.inStrip(u.pos, 2.5)) u.status.add(Status.Type.HASTE, "cofka", 0.35f, 6);
	}

	public boolean windy() { return time < windUntil; }
	/** -1 to north, 1 to south, 0 calm. */
	public float wind() { return windy() ? windDir : 0; }
	/** Water strip in the Kanal right now, or null. */
	public Zone tide() { return tide == null || tide.dead ? null : tide; }

	/** Height of the water that comes back into the crypt after 18:00; it needs half a minute to rise. */
	public static double seaLevel(int time) { return time < SEA ? -100 : 47.4 + 6.8 * Math.min(1, (time - SEA) / 600.0); }

	private void sea() {
		if (!seaWarned) { seaWarned = true; m.event("morze", Team.NEUTRAL, ""); }
		if (time % 20 == 0) m.nav.water = seaLevel(time) - 0.7; if (time % 20 == 0) for (Hero h : m.heroes) if (!h.dead && h.pos.y + 0.7 < seaLevel(time)) m.combat.deal(null, h, h.maxHp * 0.06f, Dmg.Type.TRUE, "morze", h.center(), false);
	}

	// ================================================================ money and levels

	/** Gives amber for something that happened at a place: split between heroes of the team near it. */
	public void reward(Team t, Vec3 at, int value, Hero always) {
		List<Hero> l = new ArrayList<>(); for (Hero h : m.heroes) if (h.team == t && !h.dead && (h == always || h.pos.distanceToSqr(at) < 32 * 32)) l.add(h);
		if (l.isEmpty()) return; float share = l.size() == 1 ? 0.7f : l.size() == 2 ? 0.5f : l.size() == 3 ? 0.36f : 0.28f;
		for (Hero h : l) { int v = Math.round(value * share); h.gain(v); m.fxTo(h, "ui.amber", h, at, Vec3.ZERO, v, 0); } addXp(t, value * share * l.size());
	}

	private void drop(Team t, Vec3 at, int value, Hero last) { reward(t, at, Math.round(value * 0.4f), last); m.add(new Amber(m, t, at.add(0, 0.6, 0), Math.round(value * 0.6f))); }

	private void addXp(Team t, float v) {
		int i = t.ordinal(); if (i > 1) return; xp[i] += v; int l = levels[i]; while (l < 12 && xp[i] >= XP[l]) l++;
		if (l > levels[i]) { levels[i] = l; for (Hero h : m.heroes) if (h.team == t) h.levelUp(l); m.event("poziom", t, "" + l); }
	}

	public void setLevel(Team t, int l) { int i = t.ordinal(); xp[i] = Math.max(xp[i], XP[Math.min(11, l - 1)]); levels[i] = l; for (Hero h : m.heroes) if (h.team == t) h.levelUp(l); }

	// ================================================================ deaths

	void onUnitDeath(Unit u, Dmg d) {
		Team t = d.src == null ? u.team.opposite() : d.src.team; Hero last = d.src instanceof Hero h ? h : null;
		if (u instanceof Minion x) { if (last != null) last.score.lastHits++; if (t != Team.NEUTRAL) { boolean near = false; for (Hero h : m.heroes) if (h.team == t && !h.dead && h.pos.distanceToSqr(u.pos) < 1024) near = true; if (near) drop(t, u.pos, x.type.value, last); } }
		else if (u instanceof Camp c && t != Team.NEUTRAL) drop(t, u.pos, c.value + time / 300, last);
		else if (u instanceof Structure s) onStructure(s, t);
		else if (u instanceof Boss b) {
			if (!b.summoned) { m.event("pustelnik_pokonany", t, ""); reward(t, u.pos, 900, last); ringing = true; ringUntil = time + 1200; java.util.Arrays.fill(ring, 0); for (int i = 0; i < m.arena.altars.size() && i < 2; i++) ringZones[i] = m.zone(null, "altar", m.arena.altars.get(i), 3, 1200).spawn(); }
			else { m.event("wezwany_pokonany", t, ""); reward(t, u.pos, 500, last); }
		}
	}

	private void onStructure(Structure s, Team by) {
		if (s.type == Structure.Type.BELL) { finish(s.team.opposite()); return; }
		m.event(s.type == Structure.Type.GATE ? "brama_padla" : s.type.big() ? "wielka_padla" : "mala_padla", s.team, "" + s.lane);
		int v = s.type == Structure.Type.GATE ? 500 : s.type.big() ? 450 : 300; Team w = s.team.opposite(); for (Hero h : m.heroes) if (h.team == w) h.gain(v); addXp(w, v * 3);
	}

	void onHeroDeath(Hero v, Hero killer, List<Hero> helpers, int streak) {
		if (killer == null) return; kills[killer.team.ordinal()]++; int worth = 260 + 18 * v.level + 60 * Math.min(6, streak); killer.gain(worth); for (Hero h : helpers) h.gain(Math.round(worth * 0.55f)); addXp(killer.team, worth * (1 + 0.55f * helpers.size()));
		m.fxTo(killer, "ui.kill", v, v.center(), Vec3.ZERO, worth, 0);
	}

	public boolean locked(Structure s) {
		if (phase != Phase.PLAY) return true;
		switch (s.type) {
			case LAMP_SMALL, CRANE_SMALL: return false;
			case LAMP_BIG, CRANE_BIG: return standing(s.team, s.lane, false, false);
			case GATE: return standing(s.team, s.lane, true, false);
			default: for (Structure o : structures) if (o.team == s.team && o.type == Structure.Type.GATE && o.dead) return false; return true;
		}
	}

	private boolean standing(Team t, int lane, boolean big, boolean gate) { for (Structure o : structures) if (o.team == t && o.lane == lane && !o.dead && o.type.attacks() && o.type.big() == big) return true; return false; }

	public Structure bell(Team t) { for (Structure s : structures) if (s.team == t && s.type == Structure.Type.BELL) return s; return null; }

	/** First enemy building on a lane that can be attacked by team t, or null. */
	public Structure front(Team t, int lane) { Structure best = null; for (Structure s : structures) if (s.team != t && !s.dead && (s.lane == lane || s.type == Structure.Type.BELL) && !s.locked()) { if (best == null || best.type == Structure.Type.BELL) best = s; } return best; }

	private void decide() {
		Structure a = bell(Team.A), b = bell(Team.B); float x = a == null ? 0 : -a.cracks * 1e6f + a.hp, y = b == null ? 0 : -b.cracks * 1e6f + b.hp;
		if (x == y) for (Structure s : structures) if (!s.dead) { if (s.team == Team.A) x += 1000; else y += 1000; }
		if (x == y) for (Hero h : m.heroes) if (h.team == Team.A) x += h.earned; else y += h.earned;
		finish(x >= y ? Team.A : Team.B);
	}

	public void finish(Team w) {
		if (phase == Phase.OVER) return; phase = Phase.OVER; winner = w; overAt = m.tick; m.event("koniec", w, "");
		for (Hero h : m.heroes) { h.in.clear(); if (!h.dead) h.play(h.team == w ? "victory" : "idle"); }
		m.broadcast(b -> { b.writeByte(Net.RESULT); b.writeByte(w.ordinal()); b.writeVarInt(time); }); 
	}

	// ================================================================ what the HUD needs

	void write(FriendlyByteBuf b) {
		b.writeByte(Net.MATCH); b.writeByte(phase.ordinal()); b.writeVarInt(phase == Phase.COUNTDOWN ? countdown : time); b.writeByte(levels[0]); b.writeByte(levels[1]); b.writeShort(kills[0]); b.writeShort(kills[1]);
		for (int i = 0; i < 2; i++) { int l = levels[i]; b.writeFloat(l >= 12 ? 1 : (xp[i] - XP[l - 1]) / (XP[l] - XP[l - 1])); }
		b.writeVarInt(Math.max(0, snail != null ? 0 : snailBack - time)); b.writeVarInt(boss != null || ringing ? 0 : Math.max(0, bossBack == Integer.MAX_VALUE ? 0 : bossBack - time)); b.writeByte((int) wind()); b.writeByte(ringing ? 1 : 0);
		int lock = 0, i = 0; for (Structure s : structures) { if (!s.dead && s.locked()) lock |= 1 << i; i++; } b.writeInt(lock); b.writeByte(structures.size()); for (Structure s : structures) b.writeVarInt(s.id);
	}

	void writeScore(FriendlyByteBuf b) {
		b.writeByte(Net.SCORE); b.writeByte(m.heroes.size());
		for (Hero h : m.heroes) {
			b.writeVarInt(h.id); b.writeUtf(h.name); b.writeUtf(h.def.id); b.writeByte(h.team.ordinal()); b.writeBoolean(h.player != null); b.writeByte(h.level); b.writeShort(h.score.kills); b.writeShort(h.score.deaths); b.writeShort(h.score.assists); b.writeShort(h.score.lastHits); b.writeVarInt(h.earned);
			b.writeVarInt(Math.round(h.score.heroDamage)); b.writeVarInt(Math.round(h.score.structureDamage)); b.writeVarInt(Math.round(h.score.healing)); b.writeShort(h.dead ? Math.max(0, h.respawnAt - m.tick) / 20 + 1 : 0); b.writeBoolean(h.abilities[3].ready());
			b.writeByte(h.items.slots.size()); for (Items.Slot s : h.items.slots) b.writeUtf(s.def.id); b.writeByte(h.lane);
		}
	}
}

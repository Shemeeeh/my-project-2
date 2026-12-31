package niskowoda.match;

import java.util.ArrayList;
import java.util.Collections;
import java.util.List;
import java.util.UUID;
import net.minecraft.network.FriendlyByteBuf;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.level.GameType;
import net.minecraft.world.level.gamerules.GameRules;
import net.minecraft.world.phys.Vec3;
import niskowoda.Niskowoda;
import niskowoda.bot.Brain;
import niskowoda.bot.Nav;
import niskowoda.core.Team;
import niskowoda.hero.Hero;
import niskowoda.hero.Heroes;
import niskowoda.item.ItemDef;
import niskowoda.item.ItemList;
import niskowoda.net.Net;
import niskowoda.world.ArenaFile;
import niskowoda.world.ArenaGenerator;
import io.netty.buffer.Unpooled;

/** Server side of the whole session: who sits where, hero choice, starting and ending matches. */
public final class Game {
	public static Game current;

	/** One of eight places. No player means a bot. */
	public static final class Seat { public final Team team; public UUID uuid; public String name = ""; public String hero = ""; public boolean ready; Seat(Team t) { team = t; } boolean human() { return uuid != null; } }

	public final MinecraftServer server; public final ServerLevel level; public final Arena arena; public final Nav nav;
	public final List<Seat> seats = new ArrayList<>(); public Match match; public int skill = 1; private int countdown = -1, tick, closeAt = -1;
	private static final String[] BOTS = {"Szyper", "Meduzka", "Kotwica", "Wodorost", "Bosman", "Mewa", "Flądra", "Latarnik", "Muszla", "Nurek", "Szprotka", "Rufa"};

	private Game(MinecraftServer s, ServerLevel l) {
		server = s; level = l; arena = ArenaLoader.extra(ArenaLoader.load(ArenaFile.markers()), ArenaFile.extra()); long t = System.nanoTime(); nav = new Nav(ArenaFile.get(), arena); Niskowoda.LOG.info("Navigation: {} floors in {} ms", nav.count(), (System.nanoTime() - t) / 1000000);
		for (int i = 0; i < 8; i++) seats.add(new Seat(i < 4 ? Team.A : Team.B));
	}

	static boolean isArena(ServerLevel l) { return l.getChunkSource().getGenerator() instanceof ArenaGenerator; }

	public static void onServerStart(MinecraftServer s) {
		ServerLevel l = s.overworld(); if (!isArena(l)) { current = null; return; }
		GameRules r = l.getGameRules(); r.set(GameRules.ADVANCE_TIME, false, s); r.set(GameRules.ADVANCE_WEATHER, false, s); r.set(GameRules.SPAWN_MOBS, false, s); r.set(GameRules.RANDOM_TICK_SPEED, 0, s); r.set(GameRules.FALL_DAMAGE, false, s); r.set(GameRules.DROWNING_DAMAGE, false, s); r.set(GameRules.SHOW_ADVANCEMENT_MESSAGES, false, s); r.set(GameRules.LOCATOR_BAR, false, s); r.set(GameRules.SPAWN_WANDERING_TRADERS, false, s); r.set(GameRules.PVP, false, s); r.set(GameRules.PLAYER_MOVEMENT_CHECK, false, s); r.set(GameRules.RESPAWN_RADIUS, 0, s); r.set(GameRules.MOB_GRIEFING, false, s);
		current = new Game(s, l);
	}

	public static void onServerStop() { if (current != null && current.match != null) current.match.close(); current = null; }

	// ================================================================ players

	public Seat seat(ServerPlayer p) { for (Seat s : seats) if (p.getUUID().equals(s.uuid)) return s; return null; }

	public Hero hero(ServerPlayer p) { if (match != null) for (Hero h : match.heroes) if (h.player == p) return h; return null; }

	public void join(ServerPlayer p) {
		p.setGameMode(GameType.ADVENTURE); p.getInventory().clearContent(); p.getAbilities().invulnerable = true; p.getAbilities().mayfly = match == null; p.onUpdateAbilities();
		Seat s = seat(p); if (s == null) { int a = count(Team.A), b = count(Team.B); Team want = a <= b ? Team.A : Team.B; s = free(want); if (s == null) s = free(want.opposite()); }
		if (s != null) { s.uuid = p.getUUID(); s.name = p.getGameProfile().name(); s.ready = false; }
		if (match != null && s != null) { Hero h = match.heroes.size() > seats.indexOf(s) ? match.heroes.get(seats.indexOf(s)) : null; if (h != null) { take(h, p); return; } }
		if (match != null) { p.setGameMode(GameType.SPECTATOR); match.sendAll(p, null); return; }
		place(p); sendLobby();
	}

	private void take(Hero h, ServerPlayer p) { h.player = p; h.brain = null; h.name = p.getGameProfile().name(); h.in.clear(); Vec3 at = h.pos; h.teleport(at); match.sendAll(p, h); Net.sendNow(p, b -> { b.writeByte(Net.LOBBY); b.writeByte(1); }); }

	private void place(ServerPlayer p) { Vec3 c = arena.lobbyCamera; p.getAbilities().mayfly = true; p.getAbilities().flying = true; p.onUpdateAbilities(); p.teleportTo(c.x, c.y, c.z); }

	private int count(Team t) { int n = 0; for (Seat s : seats) if (s.team == t && s.human()) n++; return n; }
	private Seat free(Team t) { for (Seat s : seats) if (s.team == t && !s.human()) return s; return null; }

	public void leave(ServerPlayer p) {
		Seat s = seat(p); if (s != null) { s.uuid = null; s.name = ""; s.hero = ""; s.ready = false; }
		Hero h = hero(p); if (h != null) { h.player = null; h.brain = new Brain(h, skill); h.name = botName(match.heroes.indexOf(h)); }
		if (match != null && humans() == 0) endMatch(); else if (match == null) sendLobby();
	}

	private int humans() { int n = 0; for (Seat s : seats) if (s.human()) n++; return n; }
	private static String botName(int i) { return BOTS[Math.floorMod(i, BOTS.length)]; }

	// ================================================================ messages from clients

	/** A message that makes no sense is dropped; it must never throw the player or the server out. */
	public void receive(ServerPlayer p, byte[] data) { try { read(p, new FriendlyByteBuf(Unpooled.wrappedBuffer(data))); } catch (RuntimeException e) { Niskowoda.LOG.warn("Bad message from {}", p.getScoreboardName(), e); } }

	private void read(ServerPlayer p, FriendlyByteBuf b) {
		while (b.isReadable()) {
			int op = b.readByte(); Hero h = hero(p); Seat s = seat(p);
			switch (op) {
				case Net.C_INPUT -> input(h, b);
				case Net.C_PICK -> { String id = b.readUtf(32); if (match == null && s != null && Heroes.exists(id) && !taken(s, id)) { s.hero = id; sendLobby(); } }
				case Net.C_TEAM -> { if (match == null && s != null) { Seat n = free(s.team.opposite()); if (n != null) { n.uuid = s.uuid; n.name = s.name; n.hero = taken(n, s.hero) ? "" : s.hero; s.uuid = null; s.name = ""; s.hero = ""; s.ready = false; sendLobby(); } } }
				case Net.C_READY -> { if (match == null && s != null) { s.ready = b.readBoolean(); boolean all = true; for (Seat x : seats) if (x.human() && !x.ready) all = false; countdown = all ? 60 : -1; sendLobby(); } else b.readBoolean(); }
				case Net.C_LEVEL -> { int v = b.readByte(); if (match == null) { skill = Math.max(0, Math.min(2, v)); sendLobby(); } }
				case Net.C_START -> { if (match == null) start(false); }
				case Net.C_BUY -> { ItemDef d = ItemList.ALL.get(b.readUtf(48)); if (h != null) { if (h.items.buy(d)) { match.fxTo(h, "ui.buy", h, h.center(), Vec3.ZERO, 0, 0); } else match.fxTo(h, "ui.deny", h, h.center(), Vec3.ZERO, 0, 0); } }
				case Net.C_SELL -> { String id = b.readUtf(48); if (h != null) h.items.sell(id); }
				case Net.C_PING -> { Vec3 at = Net.vec(b); int kind = b.readByte(); if (h != null) for (Hero o : match.heroes) if (o.team == h.team) match.mail(o, m -> { m.writeByte(Net.PING); m.writeVarInt(h.id); Net.vec(m, at); m.writeByte(kind); }); }
				case Net.C_EMOTE -> { if (h != null && !h.dead && !h.isBusy()) { h.play("emote"); h.sound(h.def.id + ".emote"); } }
				case Net.C_AGAIN -> { if (match != null && match.director.phase == Director.Phase.OVER) endMatch(); }
				case Net.C_DEV -> { String c = b.readUtf(256); if (Boolean.getBoolean("fabric.development") || p.permissions().hasPermission(net.minecraft.server.permissions.Permissions.COMMANDS_GAMEMASTER)) DevCommands.run(this, p, c); }
				default -> { Niskowoda.LOG.warn("Unknown message {} from {}", op, p.getGameProfile().name()); return; }
			}
		}
	}

	private static void input(Hero h, FriendlyByteBuf b) {
		int bits = b.readShort() & 0xFFFF; float fwd = b.readByte() / 127f, left = b.readByte() / 127f, yaw = b.readFloat(), pitch = b.readFloat(); Vec3 cam = Net.vec(b); if (h == null) return;
		if (!Float.isFinite(yaw) || !Float.isFinite(pitch) || !Double.isFinite(cam.x + cam.y + cam.z)) return; if (cam.lengthSqr() > 144) cam = cam.normalize().scale(12);
		h.in.receive(bits); Vec3 f = Hero.dir(yaw, 0), r = Hero.dir(yaw + 90, 0); Vec3 mv = f.scale(fwd).add(r.scale(-left)); h.in.move = mv.lengthSqr() > 1 ? mv.normalize() : mv; h.camPos = cam; h.aimYaw = yaw; h.aimPitch = Math.max(-90, Math.min(90, pitch));
	}

	private boolean taken(Seat me, String hero) { for (Seat s : seats) if (s != me && s.team == me.team && s.human() && s.hero.equals(hero)) return true; return false; }

	private void sendLobby() {
		for (ServerPlayer p : server.getPlayerList().getPlayers()) Net.sendNow(p, b -> { b.writeByte(Net.LOBBY); b.writeByte(0); b.writeByte(seats.indexOf(seat(p))); b.writeByte(skill); b.writeVarInt(Math.max(0, countdown)); Net.vec(b, arena.lobbyCamera); Net.vec(b, arena.lobbyLook); for (Seat s : seats) { b.writeUtf(s.name); b.writeUtf(s.hero); b.writeBoolean(s.human()); b.writeBoolean(s.ready); } });
	}

	// ================================================================ match life

	public void start(boolean sandbox) {
		if (match != null) endMatch(); countdown = -1; match = new Match(level, arena, nav); match.director.sandbox = sandbox; match.director.setup();
		for (int t = 0; t < 2; t++) {
			List<String> pool = new ArrayList<>(Heroes.IDS); Collections.shuffle(pool, match.random); for (int i = 0; i < 4; i++) pool.remove(seats.get(t * 4 + i).hero);
			for (int i = 0; i < 4; i++) {
				Seat s = seats.get(t * 4 + i); String id = s.hero.isEmpty() ? pool.remove(0) : s.hero; ServerPlayer p = s.human() ? server.getPlayerList().getPlayer(s.uuid) : null; Vec3 at = arena.spawns[t].get(i % arena.spawns[t].size());
				Hero h = new Hero(match, s.team, id, at, p == null ? botName(t * 4 + i) : s.name); h.yaw = t == 0 ? -90 : 90; match.add(h); h.gain(600);
				if (p != null) { h.player = p; p.setGameMode(GameType.ADVENTURE); p.getAbilities().flying = false; p.getAbilities().mayfly = false; p.getAbilities().invulnerable = true; p.onUpdateAbilities(); } else h.brain = new Brain(h, skill);
			}
			lanes(Team.of(t));
		}
		for (Hero h : match.heroes) if (h.player != null) match.sendAll(h.player, h); for (Hero h : match.heroes) h.respawn();
		for (ServerPlayer p : server.getPlayerList().getPlayers()) if (hero(p) == null) { p.setGameMode(GameType.SPECTATOR); match.sendAll(p, null); }
		for (Seat s : seats) s.ready = false;
	}

	/** Two per lane; everybody gets the favourite lane if there is room, people first. */
	private void lanes(Team t) { int[] n = new int[2]; List<Hero> l = new ArrayList<>(); for (Hero h : match.heroes) if (h.team == t) l.add(h); l.sort((a, b) -> Boolean.compare(b.player != null, a.player != null)); for (Hero h : l) { int w = h.def.lane; if (n[w] >= 2) w = 1 - w; h.lane = w; n[w]++; } }

	public void endMatch() {
		if (match == null) return; match.close(); match = null; closeAt = -1;
		for (ServerPlayer p : server.getPlayerList().getPlayers()) { p.setGameMode(GameType.ADVENTURE); Net.sendNow(p, b -> b.writeByte(Net.RESET)); if (seat(p) == null) { Seat s = free(Team.A) != null ? free(Team.A) : free(Team.B); if (s != null) { s.uuid = p.getUUID(); s.name = p.getGameProfile().name(); } } place(p); }
		sendLobby();
	}

	public void tick() {
		tick++; if (countdown > 0) { if (countdown % 20 == 0) sendLobby(); if (--countdown == 0) start(false); }
		if (match != null) { match.tick(); if (match.director.phase == Director.Phase.OVER) { if (closeAt < 0) closeAt = tick + 20 * 60; else if (tick >= closeAt) endMatch(); } }
		if (match == null && tick % 20 == 0) sendLobby();
		if (tick % 40 == 0) for (ServerPlayer p : server.getPlayerList().getPlayers()) { p.getFoodData().setFoodLevel(20); p.setHealth(p.getMaxHealth()); p.clearFire(); }
		if (match != null && tick % 10 == 0) for (ServerPlayer p : server.getPlayerList().getPlayers()) if (hero(p) == null && !match.watchers.contains(p)) { match.watchers.add(p); match.sendAll(p, null); }
	}
}

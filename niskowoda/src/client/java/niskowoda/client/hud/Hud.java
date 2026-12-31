package niskowoda.client.hud;

import java.util.ArrayList;
import java.util.List;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.client.resources.language.I18n;
import net.minecraft.locale.Language;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;
import niskowoda.client.fx.Draw;
import niskowoda.client.input.Keys;
import niskowoda.client.screen.Screens;
import niskowoda.client.world.UnitView;
import niskowoda.client.world.Vision;
import niskowoda.client.world.World;
import niskowoda.core.Status;
import niskowoda.core.Team;
import niskowoda.core.UnitKind;
import niskowoda.hero.HeroDef;
import org.joml.Matrix4f;
import org.joml.Vector4f;

/** The match HUD. Drawn every frame above the world. */
public final class Hud {
	private Hud() {}

	public static final int ALLY = 0xFF5B6CFF, FOE = 0xFFFF5A4F, ALLY_TEXT = 0xFFAAB4FF, FOE_TEXT = 0xFFFFA49A, CREAM = 0xFFF4EAD0, DIM = 0xFFB8AC98, AMBER = 0xFFFFC24A, INK = 0xD0141319;
	public static boolean hidden;
	private static final Matrix4f VP = new Matrix4f(); private static final Vector4f V = new Vector4f(); private static Vec3 cam = Vec3.ZERO;

	/** World point to HUD units: x, y, distance; null behind the camera. */
	public static float[] project(Vec3 p, HudPen pen) { V.set((float) (p.x - cam.x), (float) (p.y - cam.y), (float) (p.z - cam.z), 1).mul(VP); if (V.w <= 0.05f) return null; return new float[]{(V.x / V.w * 0.5f + 0.5f) * pen.w, (0.5f - V.y / V.w * 0.5f) * pen.h, V.w}; }

	public static void draw(GuiGraphicsExtractor g) {
		Minecraft mc = Minecraft.getInstance(); if (!World.joined || hidden || mc.level == null) return;
		float pt = World.partial; HudPen p = new HudPen(g, pt).begin(); var c = mc.gameRenderer.mainCamera(); c.getViewRotationProjectionMatrix(VP); cam = c.position(); boolean free = mc.gui.screen() == null; UnitView u = World.self();
		bars(p, pt); numbers(p, pt); pings(p, pt);
		if (u != null) {
			HeroDef def = World.def();
			if (!u.dead() && free) { danger(p, u); p.push(); p.move(p.w / 2f, p.h / 2f); boolean own = u.client() != null && u.client().hud(p, u); if (!own) crosshair(p); hitMarker(p, pt); hurtArcs(p, pt); p.pop(); }
			hero(p, u, def); abilities(p, u, def); if (u.dead()) dead(p); if (free && World.inShop) hint(p, I18n.get("niskowoda.hud.shop", Keys.name(Keys.SHOP)));
		}
		top(p); Minimap.draw(p, pt); feed(p); events(p, pt); if (World.tick < World.hintUntil) p.text(World.hint, p.w / 2f, p.h * 0.64f, 1.1f, 0xFFFFF0D0, 0.5f, true); if (Keys.SCORE.isDown() && free) Scoreboard.draw(p, 58); p.end();
	}

	// ================================================================ centre

	private static void crosshair(HudPen p) {
		p.rect(-1, -1, 2, 2, 0xFFFFFFFF); for (int i = 0; i < 4; i++) { p.push(); p.rotate(i * 90); p.rect(-0.5f, 4, 1, 4, 0xE0FFFFFF); p.pop(); }
		if (World.ammo >= 0) { p.text(World.ammo + "", 15, 6, 1, World.ammo == 0 ? 0xFFFF8070 : 0xE0FFFFFF, 0, true); if (World.ammoMax > 0) p.text("/" + World.ammoMax, 16 + p.width(World.ammo + ""), 8, 0.7f, 0x90FFFFFF, 0, true); }
		if (World.charge > 0) p.arc(0, 0, 13, 1.6f, 0.6f, World.charge * 0.3f, 0xE0FFE0A0);
	}

	private static void hitMarker(HudPen p, float pt) {
		float t = World.tick + pt - World.hitTick; if (t < 0 || t > 6) return; int col = Draw.alpha(World.hitKind == 2 ? 0xFFFF7060 : World.hitKind == 1 ? 0xFFFFE070 : 0xFFFFFFFF, 1 - t / 6); float r = 5 + t * 0.5f;
		for (int i = 0; i < 4; i++) { p.push(); p.rotate(45 + i * 90); p.rect(-0.6f, r, 1.2f, World.hitKind == 2 ? 6 : 4, col); p.pop(); }
	}

	/** Red-brown arcs that point at whoever is hurting us. */
	private static void hurtArcs(HudPen p, float pt) {
		float yaw = Minecraft.getInstance().gameRenderer.mainCamera().yRot();
		for (World.Hurt h : World.hurts) { float t = (World.tick - h.tick() + pt) / 24f; if (t > 1 || h.from() == null) continue; Vec3 d = h.from().subtract(cam); float a = (float) Math.toDegrees(Math.atan2(-d.x, d.z)) - yaw, w = Math.min(0.16f, 0.05f + h.amount() / 900); p.arc(0, 0, 58, 3, a / 360 - w / 2, w, Draw.alpha(0xD0E0503C, 1 - t)); }
	}

	private static void danger(HudPen p, UnitView u) { float hp = u.hp / u.maxHp; if (hp < 0.35f) { float beat = 0.75f + 0.25f * (float) Math.sin((World.tick + World.partial) * 0.35); p.image("vignette_low", 0, 0, p.w, p.h, Draw.alpha(0xFFFFFFFF, (0.35f - hp) / 0.35f * beat)); } }

	private static void hint(HudPen p, String s) { float w = p.width(s) + 18; p.rect(p.w / 2f - w / 2, p.h - 84, w, 15, INK); p.text(s, p.w / 2f, p.h - 80, 1, AMBER, 0.5f, true); }

	private static void dead(HudPen p) {
		p.rect(0, 0, p.w, p.h, 0x38182028); float y = p.h * 0.28f; World.Kill last = null; for (World.Kill k : World.kills) if (k.victim() == World.selfId) last = k;
		p.text(I18n.get("niskowoda.hud.dead"), p.w / 2f, y, 1.4f, CREAM, 0.5f, true); p.text((World.respawn + 19) / 20 + "", p.w / 2f, y + 18, 4, AMBER, 0.5f, true); if (last != null && World.unit(last.killer()) != null) p.text(I18n.get("niskowoda.hud.killed_by", name(last.killer())), p.w / 2f, y + 56, 1, FOE_TEXT, 0.5f, true);
		if (World.inShop || World.playing()) p.text(I18n.get("niskowoda.hud.shop", Keys.name(Keys.SHOP)), p.w / 2f, y + 72, 1, DIM, 0.5f, true);
	}

	// ================================================================ own hero, bottom left

	private static final Status.Type[] SHOWN = {Status.Type.STUN, Status.Type.ROOT, Status.Type.SILENCE, Status.Type.SLOW}; private static final String[] SHOWN_TEX = {"status_stun", "status_root", "status_silence", "status_slow"};

	private static void hero(HudPen p, UnitView u, HeroDef def) {
		float x = 8, y = p.h - 52; p.rect(x + 5, y + 5, 34, 34, 0xFF1C2230); p.image("portrait/" + def.id, x + 6, y + 6, 32, 32, u.dead() ? 0xFF606060 : -1); p.image("frame_portrait", x, y); p.rect(x + 30, y + 31, 13, 11, INK); p.text(u.level + "", x + 36.5f, y + 33, 1, AMBER, 0.5f, true);
		float hp = u.hp / u.maxHp, bx = x + 48, by = y + 25; u.hpShown = u.hpShown < 0 ? hp : u.hpShown + (hp - u.hpShown) * 0.08f; p.rect(bx + 2, by + 3, 180, 10, 0xE0141319); p.rect(bx + 2, by + 3, 180 * u.hpShown, 10, 0xFFF0D8B0);
		p.image(HudPen.gui("bar_fill"), bx + 2, by + 3, 180 * hp, 10, 0, 0, hp, 1, hp < 0.35f ? 0xFFE0643C : 0xFF7CC46A); if (u.shield > 0) p.rect(bx + 2, by + 3, Math.min(180, 180 * u.shield / u.maxHp), 3.5f, 0xFFBFE6FF); p.image("bar_health", bx, by); p.text(Math.round(u.hp) + " / " + Math.round(u.maxHp), bx + 92, by + 4, 1, -1, 0.5f, true);
		p.image("icon_amber", bx, by - 18, 14, 14, -1); p.text(World.amber + "", bx + 17, by - 15, 1, AMBER, 0, true);
		World.Row row = World.selfRow(); float ix = bx + 54; for (int i = 0; i < 6; i++) { p.rect(ix + 1, by - 19, 16, 16, 0xB0141319); if (row != null && i < row.items.size()) p.image("item/" + row.items.get(i), ix + 1, by - 19, 16, 16, -1); p.image("frame_item", ix, by - 20, 18, 18, -1); ix += 20; }
		p.image("icon_speed", bx + 176, by - 17, 12, 12, World.dodgeLeft > 0 ? 0xFF686868 : -1); if (World.dodgeLeft > 0) p.rect(bx + 176, by - 4, 12 * Math.max(0, 1 - World.dodgeLeft / 120f), 1.5f, CREAM);
		float sx = bx; for (int i = 0; i < SHOWN.length; i++) if (u.has(SHOWN[i])) { p.rect(sx, by - 40, 18, 18, 0xA0141319); p.image(Draw.tex(SHOWN_TEX[i]), sx + 1, by - 39, 16, 16, 0, 0, 1, 1, 0xFFFFD8C8); sx += 20; }
	}

	// ================================================================ abilities, bottom right

	private static void abilities(HudPen p, UnitView u, HeroDef def) {
		float ax = p.w - 8 - 4 * 40, by = p.h - 50;
		for (int i = 0; i < 4; i++) {
			World.AbilityState a = World.abilities[i]; float x = ax + i * 40 + 2; boolean ok = a.unlocked && a.charges > 0, on = a.active || World.aiming == i; p.rect(x + 2, by + 2, 32, 32, 0xE0141319); p.image("ability/" + def.id + "_" + def.abilities.get(i).id(), x + 3, by + 3, 30, 30, ok ? -1 : 0xFF6A6A72);
			if (!a.unlocked) p.text(I18n.get("niskowoda.hud.level", 5), x + 18, by + 14, 0.8f, CREAM, 0.5f, true);
			else if (a.share > 0) { if (a.charges == 0) { p.rect(x + 3, by + 3 + 30 * (1 - a.share), 30, 30 * a.share, 0xA0101018); p.text(a.left >= 20 ? (a.left + 19) / 20 + "" : "0." + a.left / 2, x + 18, by + 12, 1.4f, -1, 0.5f, true); } else p.rect(x + 3, by + 31, 30 * (1 - a.share), 2, CREAM); }
			p.image(i == 3 ? "frame_ability_ult" : "frame_ability", x, by, 36, 36, on ? 0xFFFFE08A : ok ? -1 : 0xFF8A8A8A); if (on) p.frame(x - 1, by - 1, 38, 38, 1, AMBER); if (def.abilities.get(i).charges() > 1) { p.rect(x + 25, by + 2, 9, 10, INK); p.text(a.charges + "", x + 29.5f, by + 3, 1, AMBER, 0.5f, true); }
			String k = Keys.name(Keys.ABILITIES[i]); float w = Math.max(12, p.width(k) + 5); p.rect(x + 18 - w / 2, by + 34, w, 11, 0xFF26222C); p.frame(x + 18 - w / 2, by + 34, w, 11, 1, 0xFF5A5058); p.text(k, x + 18, by + 36, 1, CREAM, 0.5f, false);
		}
		int n = 0; for (World.ItemState it : World.actives) { float x = ax - 30 - n * 30, y = by + 9; p.rect(x + 1, y + 1, 24, 24, 0xE0141319); p.image("item/" + it.id, x + 1, y + 1, 24, 24, it.left > 0 ? 0xFF6A6A72 : -1); if (it.left > 0) p.text((it.left + 19) / 20 + "", x + 13, y + 9, 1.1f, -1, 0.5f, true); p.image("frame_item", x, y); p.text(Keys.name(n == 0 ? Keys.ITEM1 : Keys.ITEM2), x + 13, y + 27, 0.9f, CREAM, 0.5f, true); n++; }
	}

	// ================================================================ top

	private static void top(HudPen p) {
		World.MatchInfo m = World.match; int a = World.team.ordinal(), b = 1 - a; int s = Math.max(0, m.time) / 20; float x = p.w / 2f - 80, y = 3; p.image("panel_top", x, y);
		p.text(m.phase == 0 ? (m.time + 19) / 20 + "" : String.format("%d:%02d", s / 60, s % 60), x + 80, y + 14, 1, m.time > 20 * 60 * 17 ? 0xFF9CE0E8 : CREAM, 0.5f, true);
		p.text(m.kills[a] + "", x + 21, y + 9, 1.2f, ALLY_TEXT, 0.5f, true); p.text(m.kills[b] + "", x + 139, y + 9, 1.2f, FOE_TEXT, 0.5f, true); p.text(m.levels[a] + "", x + 47, y + 10, 1, AMBER, 0.5f, true); p.text(m.levels[b] + "", x + 113, y + 10, 1, AMBER, 0.5f, true);
		p.rect(x + 12, y + 22, 44, 2, 0xC0141319); p.rect(x + 12, y + 22, 44 * m.xp[a], 2, ALLY); p.rect(x + 104, y + 22, 44, 2, 0xC0141319); p.rect(x + 148 - 44 * m.xp[b], y + 22, 44 * m.xp[b], 2, FOE);
		// who is alive
		int l = 0, r = 0; for (World.Row q : World.score) { boolean mine = q.team == World.team; float px = mine ? x - 22 - l++ * 21 : x + 163 + r++ * 21; p.rect(px, y + 5, 19, 19, mine ? ALLY : FOE); p.rect(px + 1, y + 6, 17, 17, 0xFF1C2230); p.image("portrait/" + q.hero, px + 1, y + 6, 17, 17, q.respawn > 0 ? 0xFF505058 : -1); if (q.respawn > 0) p.text((q.respawn + 19) / 20 + "", px + 9.5f, y + 11, 1, -1, 0.5f, true); else { UnitView u = World.unit(q.id); if (u != null) { p.rect(px, y + 25, 19, 2, 0xC0141319); p.rect(px, y + 25, 19 * u.hp / u.maxHp, 2, mine ? 0xFF7CC46A : FOE); } if (q.ult && mine) p.rect(px + 14, y + 4, 5, 5, AMBER); } }
	}

	// ================================================================ things in the world

	private static void bars(HudPen p, float pt) {
		double sight = Vision.range();
		for (UnitView u : World.all()) {
			if (u.mine() || u.dead() || u.kind == UnitKind.DEPLOYABLE && u.hp >= u.maxHp) continue; Vec3 at = u.at(pt).add(0, u.top() + (u.hero() ? 0.45 : 0.35), 0); double d = at.distanceTo(cam), max = u.hero() ? 60 : u.kind == UnitKind.STRUCTURE ? 70 : 32; if (d > max || u.kind == UnitKind.MINION && u.hp >= u.maxHp && d > 16) continue;
			if (u.enemy() && (u.has(Status.Type.UNSEEN) || d > sight || Vision.smoky(cam, u.center(pt)))) continue;
			if (World.tick >= u.visibleCheck) { u.visibleCheck = World.tick + 4; Minecraft mc = Minecraft.getInstance(); u.visible = mc.level.clip(new ClipContext(cam, u.center(1), ClipContext.Block.VISUAL, ClipContext.Fluid.NONE, mc.player)).getType() == HitResult.Type.MISS; } if (!u.visible && (u.enemy() || !u.hero()) && u.kind != UnitKind.STRUCTURE) continue;
			float[] s = project(at, p); if (s == null) continue; float k = (float) Math.clamp(14 / d, 0.45, 1.1), w = (u.hero() ? 46 : u.kind == UnitKind.STRUCTURE || u.isBig() ? 60 : 22) * k, h = (u.hero() ? 5 : 3) * Math.max(0.7f, k), x = s[0] - w / 2, y = s[1]; float hp = u.hp / u.maxHp; u.hpShown = u.hpShown < 0 ? hp : u.hpShown + (hp - u.hpShown) * 0.08f;
			p.rect(x - 1, y - 1, w + 2, h + 2, 0xC8141319); p.rect(x, y, w * u.hpShown, h, 0xFFF4EAD0); int c = u.team == Team.NEUTRAL ? 0xFFE0B050 : u.ally() ? ALLY : FOE; p.rect(x, y, w * hp, h, c); p.rect(x, y, w * hp, h * 0.35f, Draw.mix(c, 0xFFFFFFFF, 0.35f)); if (u.shield > 0) p.rect(x, y - 2, Math.min(w, w * u.shield / u.maxHp), 1.5f, 0xFFBFE6FF);
			if (!u.hero()) continue; for (float t = 200; t < u.maxHp; t += 200) p.rect(x + w * t / u.maxHp, y, 0.5f, h, 0x90141319); p.text(u.level + "", x - 3, y - 1, 0.8f * Math.max(0.8f, k), AMBER, 1, true); if (u.ally() || d < 30) p.text(u.name, s[0], y - 9 * k - 1, 0.8f * k + 0.1f, 0xE8FFFFFF, 0.5f, true);
		}
	}

	private static void numbers(HudPen p, float pt) {
		for (World.Number n : World.numbers) {
			float t = (World.tick - n.tick + pt) / 26f; UnitView u = World.unit(n.unit); Vec3 at = u == null ? n.at : u.at(pt).add(0, u.height * 0.8, 0); float[] s = project(at, p); if (s == null) continue;
			float x = s[0] + 14 + n.dx * 18, y = s[1] - n.dy * 10 - 18 * (1 - (1 - t) * (1 - t)), sc = (n.weak ? 1.35f : 1) * (t < 0.12f ? 1.5f - t * 4 : 1); p.text(Math.round(n.amount) + "", x, y, sc, Draw.alpha(n.kill ? 0xFFFF7060 : n.weak ? 0xFFFFE070 : n.type == 0 ? 0xFFFFFFFF : 0xFFE8C0FF, t > 0.6f ? (1 - t) / 0.4f : 1), 0.5f, true);
		}
	}

	private static void pings(HudPen p, float pt) { for (World.Ping q : World.pings) { float[] s = project(q.at().add(0, 0.6, 0), p); if (s == null) continue; float x = Math.clamp(s[0], 20, p.w - 20), y = Math.clamp(s[1], 40, p.h - 70) + (float) Math.sin((World.tick + pt) * 0.3) * 2; p.image("ping", x - 8, y - 18, 16, 16, q.kind() == 1 ? FOE : AMBER); p.text(Math.round(q.at().distanceTo(cam)) + " m", x, y, 0.8f, CREAM, 0.5f, true); } }

	// ================================================================ news

	private static void feed(HudPen p) {
		float y = 34; for (int i = Math.max(0, World.kills.size() - 5); i < World.kills.size(); i++) {
			World.Kill k = World.kills.get(i); float a = Math.clamp((140 - (World.tick - k.tick())) / 20f, 0, 1); String l = name(k.killer()), r = name(k.victim()); float w = p.width(l) + p.width(r) + 58, x = p.w - 8 - w; int white = Draw.alpha(-1, a); boolean me = k.killer() == World.selfId || k.victim() == World.selfId;
			p.rect(x, y, w, 15, Draw.alpha(me ? 0xE02C2830 : 0xB0141319, a)); if (me) p.rect(x, y, 2, 15, Draw.alpha(AMBER, a)); face(p, k.killer(), x + 4, y + 1, white); p.text(l, x + 20, y + 4, 1, Draw.alpha(color(k.killer()), a), 0, true); p.image("icon_kill", x + 24 + p.width(l), y + 1.5f, 12, 12, white); p.text(r, x + w - 20, y + 4, 1, Draw.alpha(color(k.victim()), a), 1, true); face(p, k.victim(), x + w - 17, y + 1, white); y += 17;
		}
	}

	private static void face(HudPen p, int id, float x, float y, int c) { UnitView u = World.unit(id); if (u != null && u.hero()) p.image("portrait/" + u.model, x, y, 13, 13, c); else p.image("map_tower", x + 0.5f, y + 0.5f, 12, 12, c); }
	private static int color(int id) { UnitView u = World.unit(id); return u == null || u.team == Team.NEUTRAL ? 0xFFE0D0B0 : u.ally() ? ALLY_TEXT : FOE_TEXT; }
	private static String name(int id) { UnitView u = World.unit(id); return u == null ? I18n.get("unit.niskowoda.sea") : u.hero() ? u.name : I18n.get("unit.niskowoda." + u.model); }

	private static void events(HudPen p, float pt) {
		if (World.events.isEmpty()) return; World.Event e = World.events.getLast(); float t = World.tick - e.tick() + pt, a = Math.clamp(Math.min(t / 6, (90 - t) / 14), 0, 1); if (a <= 0) return; List<String> keys = new ArrayList<>(); String base = "event.niskowoda." + e.id(), side = e.team() == Team.NEUTRAL ? "" : e.team() == World.team ? ".ally" : ".enemy"; keys.add(base + side + "." + e.arg()); keys.add(base + "." + e.arg()); keys.add(base + side); keys.add(base);
		String key = null; for (String k : keys) if (Language.getInstance().has(k)) { key = k; break; } if (key == null) return; String s = I18n.get(key, e.arg());
		if (e.id().equals("odliczanie") || e.id().equals("start")) { p.text(s, p.w / 2f, p.h * 0.26f, 3 * (1 + 0.4f * Math.max(0, 1 - t / 5)), Draw.alpha(AMBER, Math.min(a, (30 - t) / 8)), 0.5f, true); return; }
		p.push(); p.move(p.w / 2f, 44); float in = Math.min(1, t / 7); in = 1 - (1 - in) * (1 - in); g(p, in, a); float sc = Math.min(1.1f, 200f / p.width(s)); p.text(s, 0, 14 - 4 * sc, sc, Draw.alpha(side.isEmpty() ? 0xFFFFE8B8 : side.equals(".ally") ? 0xFFC4CCFF : 0xFFFFBCB0, a * in), 0.5f, true); p.pop();
	}
	private static void g(HudPen p, float in, float a) { p.image("panel_event", -144 * (0.7f + 0.3f * in), 0, 288 * (0.7f + 0.3f * in), 28, Draw.alpha(-1, a)); }
}

package niskowoda.client.hud;

import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.client.resources.language.I18n;
import net.minecraft.world.phys.Vec3;
import niskowoda.client.fx.Draw;
import niskowoda.client.input.Keys;
import niskowoda.client.screen.Screens;
import niskowoda.client.world.UnitView;
import niskowoda.client.world.World;
import niskowoda.core.UnitKind;
import niskowoda.hero.HeroDef;
import org.joml.Matrix4f;
import org.joml.Vector4f;

/** The match HUD. Drawn every frame above the world. */
public final class Hud {
	private Hud() {}

	public static final int ALLY = 0xFF5B6CFF, FOE = 0xFFFF5A4F; public static boolean hidden; private static final Matrix4f VP = new Matrix4f(); private static final Vector4f V = new Vector4f(); private static Vec3 cam = Vec3.ZERO;

	/** World point to GUI pixels: x, y, distance; null behind the camera. */
	public static float[] project(Vec3 p, HudPen pen) { V.set((float) (p.x - cam.x), (float) (p.y - cam.y), (float) (p.z - cam.z), 1).mul(VP); if (V.w <= 0.05f) return null; return new float[]{(V.x / V.w * 0.5f + 0.5f) * pen.w, (0.5f - V.y / V.w * 0.5f) * pen.h, V.w}; }

	public static void draw(GuiGraphicsExtractor g) {
		Minecraft mc = Minecraft.getInstance(); if (!World.joined || hidden || mc.level == null) return; float pt = World.partial; HudPen p = new HudPen(g, pt); var c = mc.gameRenderer.mainCamera(); c.getViewRotationProjectionMatrix(VP); cam = c.position();
		bars(p, pt); numbers(p, pt); UnitView u = World.self();
		if (u != null) { HeroDef def = World.def(); if (!u.dead() && mc.gui.screen() == null) { p.push(); p.move(p.w / 2f, p.h / 2f); boolean own = u.client() != null && u.client().hud(p, u); if (!own) crosshair(p); hitMarker(p, pt); p.pop(); } panel(p, u, def); if (u.dead()) { p.text(I18n.get("niskowoda.hud.dead"), p.w / 2f, p.h * 0.3f, 2, 0xFFFFE0C0, 0.5f, true); p.text((World.respawn + 19) / 20 + "", p.w / 2f, p.h * 0.3f + 22, 3, 0xFFFFD060, 0.5f, true); } }
		top(p); Minimap.draw(p, pt); feed(p); events(p, pt); if (Keys.SCORE.isDown() && mc.gui.screen() == null) Scoreboard.draw(p, 44);
	}

	private static void crosshair(HudPen p) { p.rect(-1, -1, 2, 2, 0xFFFFFFFF); for (int i = 0; i < 4; i++) { p.push(); p.rotate(i * 90); p.rect(-0.5f, 4, 1, 4, 0xE0FFFFFF); p.pop(); } if (World.ammo >= 0) p.text(World.ammo + "", 14, 6, 1, World.ammo == 0 ? 0xFFFF8070 : 0xE0FFFFFF, 0, true); if (World.charge > 0) p.arc(0, 0, 13, 1.6f, 0.6f, World.charge * 0.3f, 0xE0FFE0A0); }

	private static void hitMarker(HudPen p, float pt) { float t = World.tick + pt - World.hitTick; if (t < 0 || t > 6) return; int col = Draw.alpha(World.hitKind == 2 ? 0xFFFF7060 : World.hitKind == 1 ? 0xFFFFE070 : 0xFFFFFFFF, 1 - t / 6); float r = 5 + t * 0.5f; for (int i = 0; i < 4; i++) { p.push(); p.rotate(45 + i * 90); p.rect(-0.6f, r, 1.2f, World.hitKind == 2 ? 6 : 4, col); p.pop(); } }

	private static void panel(HudPen p, UnitView u, HeroDef def) {
		float x = 12, y = p.h - 40; p.image("portrait/" + def.id, x, y - 4, 34, 34, u.dead() ? 0xFF606060 : -1); p.frame(x, y - 4, 34, 34, 1, 0xC0FFF0D0); p.text(u.level + "", x + 32, y + 21, 1, 0xFFFFD060, 1, true); float hp = u.hp / u.maxHp; u.hpShown = u.hpShown < 0 ? hp : u.hpShown + (hp - u.hpShown) * 0.08f; p.rect(x + 39, y + 3, 142, 12, 0xB0101420); p.rect(x + 40, y + 4, 140 * u.hpShown, 10, 0xFFC05040); p.rect(x + 40, y + 4, 140 * hp, 10, hp < 0.3f ? 0xFFE07040 : 0xFF78C868); if (u.shield > 0) p.rect(x + 40, y + 4, Math.min(140, 140 * u.shield / u.maxHp), 3, 0xFFC8E8FF); p.text(Math.round(u.hp) + " / " + Math.round(u.maxHp), x + 110, y + 5, 1, -1, 0.5f, true); p.text(World.amber + "", x + 40, y + 19, 1, 0xFFFFC040, 0, true); if (World.dodgeLeft > 0) p.rect(x + 90, y + 20, 90 * (1 - World.dodgeLeft / 120f), 3, 0xA0FFFFFF); else p.rect(x + 90, y + 20, 90, 3, 0xFFFFF0D0);
		float s = 30, ax = p.w - 12 - 4 * (s + 5); for (int i = 0; i < 4; i++) { World.AbilityState a = World.abilities[i]; float bx = ax + i * (s + 5), by = p.h - 46; boolean ok = a.unlocked && a.charges > 0; p.rect(bx, by, s, s, 0xC0182030); p.image("ability/" + def.id + "_" + def.abilities.get(i).id(), bx + 1, by + 1, s - 2, s - 2, ok ? -1 : 0xFF707070); if (!a.unlocked) p.rect(bx, by, s, s, 0xA0101420); else if (a.share > 0) { if (a.charges == 0) { p.rect(bx, by + s * (1 - a.share), s, s * a.share, 0xA0101420); p.text(a.left >= 20 ? (a.left + 19) / 20 + "" : "." + a.left / 2, bx + s / 2, by + 11, 1, -1, 0.5f, true); } else p.rect(bx, by + s - 2, s * (1 - a.share), 2, 0xFFFFF0D0); } p.frame(bx, by, s, s, 1, a.active || World.aiming == i ? 0xFFFFD060 : ok ? 0xC0FFF0D0 : 0x50FFF0D0); if (def.abilities.get(i).charges() > 1) p.text(a.charges + "", bx + s - 2, by + 2, 1, 0xFFFFD060, 1, true); p.text(Keys.name(Keys.ABILITIES[i]), bx + s / 2, by + s + 3, 0.9f, 0xFFD8D0C0, 0.5f, true); }
		int k = 0; for (World.ItemState it : World.actives) { float bx = ax - 26 - k * 26, by = p.h - 40; p.rect(bx, by, 22, 22, 0xC0182030); p.image("item/" + it.id, bx + 1, by + 1, 20, 20, it.left > 0 ? 0xFF707070 : -1); if (it.left > 0) p.text((it.left + 19) / 20 + "", bx + 11, by + 7, 1, -1, 0.5f, true); p.text(Keys.name(k == 0 ? Keys.ITEM1 : Keys.ITEM2), bx + 11, by + 25, 0.9f, 0xFFD8D0C0, 0.5f, true); k++; }
		if (World.inShop && Minecraft.getInstance().gui.screen() == null) p.text(I18n.get("niskowoda.hud.shop", Keys.name(Keys.SHOP)), p.w / 2f, p.h - 70, 1, 0xFFFFD060, 0.5f, true);
	}

	private static void top(HudPen p) { World.MatchInfo m = World.match; int a = World.team.ordinal(), b = 1 - a; int s = Math.max(0, m.time) / 20; String t = m.phase == 0 ? I18n.get("niskowoda.hud.starts", (m.time + 19) / 20) : String.format("%d:%02d", s / 60, s % 60); p.rect(p.w / 2f - 60, 4, 120, 18, 0xB0101420); p.text(t, p.w / 2f, 9, 1, 0xFFFFF0D0, 0.5f, true); p.text(m.kills[a] + "", p.w / 2f - 30, 8, 1.2f, 0xFF9AA6FF, 0.5f, true); p.text(m.kills[b] + "", p.w / 2f + 30, 8, 1.2f, 0xFFFF9A90, 0.5f, true); p.text(m.levels[a] + "", p.w / 2f - 52, 9, 1, 0xFFFFD060, 0.5f, true); p.text(m.levels[b] + "", p.w / 2f + 52, 9, 1, 0xFFFFD060, 0.5f, true); p.rect(p.w / 2f - 60, 22, 58 * m.xp[a], 2, ALLY); p.rect(p.w / 2f + 2, 22, 58 * m.xp[b], 2, FOE); }

	private static void bars(HudPen p, float pt) {
		for (UnitView u : World.all()) {
			if (u.mine() || u.dead() || u.kind == UnitKind.DEPLOYABLE && u.hp >= u.maxHp) continue; Vec3 at = u.at(pt).add(0, u.height + (u.hero() ? 0.45 : 0.35), 0); double d = at.distanceTo(cam); double max = u.hero() ? 60 : u.kind == UnitKind.STRUCTURE ? 70 : 32; if (d > max) continue; if (u.kind == UnitKind.MINION && u.hp >= u.maxHp && d > 16) continue; if (u.has(niskowoda.core.Status.Type.UNSEEN) && u.enemy()) continue;
			if (World.tick >= u.visibleCheck) { u.visibleCheck = World.tick + 4; var l = Minecraft.getInstance().level; u.visible = l.clip(new net.minecraft.world.level.ClipContext(cam, u.center(1), net.minecraft.world.level.ClipContext.Block.VISUAL, net.minecraft.world.level.ClipContext.Fluid.NONE, Minecraft.getInstance().player)).getType() == net.minecraft.world.phys.HitResult.Type.MISS; } if (!u.visible && (u.enemy() || !u.hero()) && u.kind != UnitKind.STRUCTURE) continue;
			float[] s = project(at, p); if (s == null) continue; float k = (float) Math.clamp(14 / d, 0.45, 1.1), w = (u.hero() ? 46 : u.kind == UnitKind.STRUCTURE ? 60 : u.isBig() ? 60 : 22) * k, h = (u.hero() ? 5 : 3) * Math.max(0.7f, k), x = s[0] - w / 2, y = s[1]; float hp = u.hp / u.maxHp; u.hpShown = u.hpShown < 0 ? hp : u.hpShown + (hp - u.hpShown) * 0.08f; p.rect(x - 1, y - 1, w + 2, h + 2, 0xC0101420); p.rect(x, y, w * u.hpShown, h, 0xFFF8E8C8); p.rect(x, y, w * hp, h, u.team == niskowoda.core.Team.NEUTRAL ? 0xFFE0B050 : u.ally() ? ALLY : FOE); if (u.shield > 0) p.rect(x, y - 2, Math.min(w, w * u.shield / u.maxHp), 1.5f, 0xFFC8E8FF);
			if (u.hero()) { for (float t = 200; t < u.maxHp; t += 200) p.rect(x + w * t / u.maxHp, y, 0.5f, h, 0x80101420); p.text(u.level + "", x - 3, y - 1, 0.8f * Math.max(0.8f, k), 0xFFFFD060, 1, true); if (u.ally() || d < 30) p.text(u.name, s[0], y - 9 * k - 1, 0.8f * k + 0.1f, 0xE0FFFFFF, 0.5f, true); }
		}
	}

	private static void numbers(HudPen p, float pt) { for (World.Number n : World.numbers) { float t = (World.tick - n.tick + pt) / 26f; UnitView u = World.unit(n.unit); Vec3 at = u == null ? n.at : u.at(pt).add(0, u.height * 0.8, 0); float[] s = project(at, p); if (s == null) continue; float x = s[0] + 14 + n.dx * 18, y = s[1] - n.dy * 10 - 18 * (1 - (1 - t) * (1 - t)); float sc = (n.weak ? 1.35f : 1) * (t < 0.12f ? 1.5f - t * 4 : 1); p.text(Math.round(n.amount) + "", x, y, sc, Draw.alpha(n.kill ? 0xFFFF7060 : n.weak ? 0xFFFFE070 : n.type == 0 ? 0xFFFFFFFF : 0xFFE8C0FF, t > 0.6f ? (1 - t) / 0.4f : 1), 0.5f, true); } }

	private static void feed(HudPen p) { float y = 30; for (int i = Math.max(0, World.kills.size() - 5); i < World.kills.size(); i++) { World.Kill k = World.kills.get(i); float a = Math.min(1, (140 - (World.tick - k.tick())) / 20f); String l = name(k.killer()), r = name(k.victim()); float w = p.width(l) + p.width(r) + 24, x = p.w - 10 - w; p.rect(x, y, w, 12, Draw.alpha(0xB0101420, a)); p.text(l, x + 4, y + 2, 1, Draw.alpha(color(k.killer()), a), 0, true); p.text("»", x + 10 + p.width(l), y + 2, 1, Draw.alpha(0xFFFFF0D0, a), 0, true); p.text(r, x + w - 4, y + 2, 1, Draw.alpha(color(k.victim()), a), 1, true); y += 14; } }
	private static int color(int id) { UnitView u = World.unit(id); return u == null ? 0xFFE0D0B0 : u.ally() ? 0xFF9AA6FF : u.team == niskowoda.core.Team.NEUTRAL ? 0xFFE0D0B0 : 0xFFFF9A90; }
	private static String name(int id) { UnitView u = World.unit(id); return u == null ? "?" : u.hero() ? u.name : I18n.get("unit.niskowoda." + u.model); }

	private static void events(HudPen p, float pt) { if (World.events.isEmpty()) return; World.Event e = World.events.getLast(); float t = World.tick - e.tick() + pt, a = Math.min(1, Math.min(t / 6, (110 - t) / 20)); String side = e.team() == niskowoda.core.Team.NEUTRAL ? "" : e.team() == World.team ? ".ally" : ".enemy"; String key = "event.niskowoda." + e.id(); String s = net.minecraft.locale.Language.getInstance().has(key + side) ? I18n.get(key + side, e.arg()) : I18n.get(key, e.arg()); p.rect(p.w / 2f - 140, p.h * 0.17f - 5, 280, 20, Draw.alpha(0x80101420, a)); p.text(s, p.w / 2f, p.h * 0.17f, 1.2f, Draw.alpha(side.isEmpty() ? 0xFFFFE0A0 : side.equals(".ally") ? 0xFFB8C0FF : 0xFFFFB0A8, a), 0.5f, true); }
}

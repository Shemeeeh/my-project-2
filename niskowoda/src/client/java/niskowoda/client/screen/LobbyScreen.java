package niskowoda.client.screen;

import net.minecraft.client.Minecraft;
import net.minecraft.client.input.KeyEvent;
import niskowoda.client.hud.HudPen;
import niskowoda.client.input.Controls;
import niskowoda.client.world.LobbyStage;
import niskowoda.client.world.World;
import niskowoda.hero.AbilityDef;
import niskowoda.hero.HeroDef;
import niskowoda.hero.Heroes;
import niskowoda.net.Net;

/** Hero select. The heroes themselves stand in the world behind it. */
public final class LobbyScreen extends NkScreen {
	private String shown = "";

	public LobbyScreen() { super("niskowoda.lobby.title"); }

	public void show(String id) { shown = id; LobbyStage.shown = id; Controls.send(b -> { b.writeByte(Net.C_PICK); b.writeUtf(id); }); }

	@Override protected void draw(HudPen p) {
		World.Seat me = World.seat < 0 ? null : World.seats[World.seat]; if (shown.isEmpty()) { shown = me != null && !me.hero.isEmpty() ? me.hero : Heroes.IDS.getFirst(); LobbyStage.shown = shown; }
		HeroDef d = Heroes.def(shown); p.gradient(0, 0, p.w, 34, 0xB0101420, 0x00101420); p.text(tr("niskowoda.lobby.title"), 12, 10, 1.6f, 0xFFFFF0D0, 0, true);
		// kit of the shown hero
		float x = 12, y = 44; p.rect(x - 4, y - 4, 206, 176, 0x90101420); p.text(tr("hero.niskowoda." + d.id), x, y, 2, d.color, 0, true); p.text(tr("hero.niskowoda." + d.id + ".title"), x, y + 20, 1, 0xFFD8CFB8, 0, true); y += 36;
		for (AbilityDef a : d.abilities) { boolean o = over(x, y, 200, 30); if (o) p.rect(x - 2, y - 2, 202, 32, 0x40FFF0D0); p.image("ability/" + d.id + "_" + a.id(), x, y, 28, 28, -1); p.text(tr("hero.niskowoda." + d.id + "." + a.id()), x + 34, y + 2, 1, 0xFFFFF0D0, 0, true); int i = 0; for (var line : font.split(net.minecraft.network.chat.Component.literal(tr("hero.niskowoda." + d.id + "." + a.id() + ".desc")), 220)) { if (i >= 2) break; p.push(); p.move(x + 34, y + 13 + i * 7); p.scale(0.72f); p.g.text(font, line, 0, 0, 0xFFC8C0B0, false); p.pop(); i++; } y += 33; }
		// roster
		int n = Heroes.IDS.size(); float w = 40, gx = p.w / 2f - n * (w + 4) / 2; y = p.h - 78; for (String id : Heroes.IDS) { boolean taken = false; if (World.seat >= 0) for (int i = World.seat / 4 * 4; i < World.seat / 4 * 4 + 4; i++) if (i != World.seat && World.seats[i].human && World.seats[i].hero.equals(id)) taken = true; boolean o = spot(gx, y, w, w, () -> show(id)); p.rect(gx, y, w, w, 0xC0182030); p.image("portrait/" + id, gx + 1, y + 1, w - 2, w - 2, taken ? 0xFF606060 : -1); p.frame(gx, y, w, w, 1, id.equals(shown) ? 0xFFFFD060 : o ? 0xFFFFF0D0 : 0x60FFF0D0); gx += w + 4; }
		// seats
		for (int i = 0; i < 8; i++) { World.Seat s = World.seats[i]; int team = i / 4; float sx = p.w - 116, sy = 44 + i * 15 + team * 14; if (i % 4 == 0) p.text(tr(team == (World.seat < 0 ? 0 : World.seat / 4) ? "niskowoda.lobby.allies" : "niskowoda.lobby.enemies"), sx, sy - 10, 1, team == (World.seat < 0 ? 0 : World.seat / 4) ? 0xFF9AA6FF : 0xFFFF9A90, 0, true); p.rect(sx, sy, 108, 13, i == World.seat ? 0xC0384060 : 0x90101420); p.text(s.human ? s.name : tr("niskowoda.lobby.bot"), sx + 4, sy + 3, 1, s.human ? 0xFFFFF0D0 : 0xFF909090, 0, true); if (!s.hero.isEmpty()) p.text(tr("hero.niskowoda." + s.hero), sx + 104, sy + 3, 0.8f, 0xFFC8C0B0, 1, true); if (s.ready) p.rect(sx - 5, sy + 2, 3, 9, 0xFF80E080); }
		boolean ready = me != null && me.ready; button(p, World.countdown > 0 ? tr("niskowoda.lobby.starting", (World.countdown + 19) / 20) : tr(ready ? "niskowoda.lobby.cancel" : "niskowoda.lobby.ready"), p.w / 2f - 60, p.h - 30, 120, 22, ready ? 0x506048 : 0xB06A28, () -> Controls.send(b -> { b.writeByte(Net.C_READY); b.writeBoolean(!ready); }));
		button(p, tr("niskowoda.lobby.swap"), p.w / 2f + 66, p.h - 30, 70, 22, 0x384060, () -> Controls.send(Net.C_TEAM)); button(p, tr("niskowoda.lobby.bots." + World.skill), p.w / 2f - 136, p.h - 30, 70, 22, 0x384060, () -> Controls.send(b -> { b.writeByte(Net.C_LEVEL); b.writeByte((World.skill + 1) % 3); }));
	}

	@Override public boolean keyPressed(KeyEvent e) { if (e.isEscape()) { Minecraft.getInstance().pauseGame(false); return true; } return super.keyPressed(e); }
}

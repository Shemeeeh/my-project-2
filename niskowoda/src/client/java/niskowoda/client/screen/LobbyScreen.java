package niskowoda.client.screen;

import net.minecraft.client.Minecraft;
import net.minecraft.client.input.KeyEvent;
import niskowoda.client.fx.CommonLooks;
import niskowoda.client.hud.Hud;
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

	private static final String VERSION = net.fabricmc.loader.api.FabricLoader.getInstance().getModContainer("niskowoda").map(m -> m.getMetadata().getVersion().getFriendlyString()).orElse("");

	public LobbyScreen() { super("niskowoda.lobby.title"); }

	public void show(String id) { shown = id; LobbyStage.shown = id; CommonLooks.ui(id + ".select", 1, 0.9f); Controls.send(b -> { b.writeByte(Net.C_PICK); b.writeUtf(id); }); }

	@Override protected void draw(HudPen p) {
		World.Seat me = World.seat < 0 ? null : World.seats[World.seat]; if (shown.isEmpty()) { shown = me != null && !me.hero.isEmpty() ? me.hero : Heroes.IDS.getFirst(); LobbyStage.shown = shown; }
		p.gradient(0, 0, p.w, 40, 0xB0141319, 0x00141319); p.gradient(0, p.h - 110, p.w, 110, 0x00141319, 0xC0141319); p.text(tr("niskowoda.lobby.title"), p.w / 2f, 10, 1.6f, CREAM, 0.5f, true);
		p.text("Niskowoda " + VERSION, p.w - 10, 4, 0.7f, DIM, 1, true); kit(p, Heroes.def(shown)); roster(p); seats(p);
		boolean ready = me != null && me.ready; float y = p.h - 28; button(p, World.countdown > 0 ? tr("niskowoda.lobby.starting", (World.countdown + 19) / 20) : tr(ready ? "niskowoda.lobby.cancel" : "niskowoda.lobby.ready"), p.w / 2f - 60, y, true, ready, () -> { if (!ready && (me == null || me.hero.isEmpty())) show(shown); Controls.send(b -> { b.writeByte(Net.C_READY); b.writeBoolean(!ready); }); }); // whoever presses it without choosing plays the hero on the stage
		button(p, tr("niskowoda.lobby.bots." + World.skill), p.w / 2f - 134, y, false, false, () -> Controls.send(b -> { b.writeByte(Net.C_LEVEL); b.writeByte((World.skill + 1) % 3); })); button(p, tr("niskowoda.lobby.swap"), p.w / 2f + 64, y, false, false, () -> Controls.send(Net.C_TEAM));
		button(p, tr("niskowoda.lobby.help"), 10, y, false, false, () -> Minecraft.getInstance().gui.setScreen(new HelpScreen(this))); if (Minecraft.getInstance().hasSingleplayerServer()) { boolean o = button(p, tr("niskowoda.lobby.invite"), p.w - 80, y, false, Invite.open(), Invite::start); if (o || Invite.open()) tipInvite(p, o); }
	}

	private void tipInvite(HudPen p, boolean over) { if (over && !Invite.open()) tip(p, null, tr("niskowoda.lobby.invite"), AMBER, "", tr("niskowoda.lobby.invite.desc")); else if (Invite.open()) p.text(tr("niskowoda.lobby.invite.open", Invite.address()), p.w - 10, p.h - 40, 0.8f, CREAM, 1, true); }

	/** Name, story and abilities of the hero on the stage. */
	private void kit(HudPen p, HeroDef d) {
		float x = 8, y = 36; String k = "hero.niskowoda." + d.id; p.image("panel_wide", x, y); p.text(tr(k), x + 13, y + 9, 1.5f, d.color, 0, true); p.paragraph(tr(k + ".title"), x + 13, y + 23, 190, 0.75f, DIM, 1);
		for (int i = 0; i < 3; i++) p.rect(x + 176 + i * 9, y + 11, 7, 7, i < d.difficulty ? AMBER : 0xFF3C3640); if (over(x + 174, y + 8, 30, 14)) tip(p, null, tr("niskowoda.lobby.difficulty"), AMBER, "", tr("niskowoda.lobby.difficulty." + d.difficulty)); else if (over(x + 6, y + 6, 160, 28)) tip(p, "portrait/" + d.id, tr(k), d.color, roles(d), tr(k + ".story"));
		for (int i = 0; i < 4; i++) {
			AbilityDef a = d.abilities.get(i); float ay = y + 46 + i * 34; String ak = k + "." + a.id(); p.image("ability/" + d.id + "_" + a.id(), x + 10, ay, 28, 28, -1); p.text(tr(ak), x + 45, ay, 0.9f, i == 3 ? AMBER : CREAM, 0, true); p.paragraph(tr(ak + ".desc"), x + 45, ay + 10, 158, 0.66f, DIM, 3);
			if (over(x + 8, ay - 2, 196, 32)) tip(p, "ability/" + d.id + "_" + a.id(), tr(ak), i == 3 ? AMBER : CREAM, tr("niskowoda.cooldown", Math.round(a.cooldown())) + (a.duet() ? "  ·  " + tr("niskowoda.duet") : ""), tr(ak + ".desc"));
		}
		String[] extra = {"primary", "secondary", "passive"}; for (int i = 0; i < 3; i++) { float ex = x + 4 + i * 68; String ek = k + "." + extra[i]; board(p, ex, y + 186, 66, 38); p.image("ability/" + d.id + "_" + extra[i], ex + 7, y + 193, 24, 24, -1); p.paragraph(tr("niskowoda." + extra[i]), ex + 34, y + 199, 28, 0.6f, DIM, 2); if (over(ex, y + 186, 66, 38)) tip(p, "ability/" + d.id + "_" + extra[i], tr(ek), CREAM, tr("niskowoda." + extra[i]), tr(ek + ".desc")); }
	}

	private static String roles(HeroDef d) { StringBuilder b = new StringBuilder(); for (String r : d.roles) b.append(b.isEmpty() ? "" : ", ").append(tr("niskowoda.role." + r)); return b + "  ·  " + tr("niskowoda.lane." + d.lane); }

	private void roster(HudPen p) {
		float gx = p.w / 2f - Heroes.IDS.size() * 25 + 1, y = p.h - 94; int first = World.seat < 0 ? -1 : World.seat / 4 * 4;
		for (String id : Heroes.IDS) {
			boolean taken = false; if (first >= 0) for (int i = first; i < first + 4; i++) if (i != World.seat && World.seats[i].human && World.seats[i].hero.equals(id)) taken = true; float x = gx; boolean o = spot(x, y, 48, 60, taken ? null : () -> show(id)), mine = id.equals(shown); float up = mine ? -4 : o && !taken ? -2 : 0;
			p.rect(x + 3, y + 3 + up, 42, 42, 0xFF1C2230); p.image("portrait/" + id, x + 3, y + 3 + up, 42, 42, taken ? 0xFF585860 : -1); p.image("panel_card" + (taken ? "_taken" : mine ? "_picked" : o ? "_hover" : ""), x, y + up); String n = tr("hero.niskowoda." + id); p.text(n, x + 24, y + 49 + up, Math.min(0.85f, 42f / p.width(n)), mine ? AMBER : CREAM, 0.5f, true); gx += 50;
		}
	}

	private void seats(HudPen p) {
		int own = World.seat < 0 ? 0 : World.seat / 4; float x = p.w - 140;
		for (int t = 0; t < 2; t++) {
			int team = t == 0 ? own : 1 - own; float y = 36 + t * 92; board(p, x, y, 132, 88); p.text(tr(t == 0 ? "niskowoda.lobby.allies" : "niskowoda.lobby.enemies"), x + 66, y + 8, 0.9f, t == 0 ? Hud.ALLY_TEXT : Hud.FOE_TEXT, 0.5f, true);
			for (int i = 0; i < 4; i++) { World.Seat s = World.seats[team * 4 + i]; float sy = y + 19 + i * 16; boolean mine = team * 4 + i == World.seat; p.rect(x + 7, sy, 118, 15, mine ? 0xFF3A3444 : 0xFF17161C); if (!s.hero.isEmpty()) p.image("portrait/" + s.hero, x + 8, sy + 1, 13, 13, -1); p.text(s.human ? s.name : tr("niskowoda.lobby.bot"), x + 25, sy + 4, 0.85f, s.human ? CREAM : 0xFF80788A, 0, true); if (s.ready) p.rect(x + 117, sy + 5, 5, 5, 0xFF7CC46A); }
		}
	}

	@Override public boolean keyPressed(KeyEvent e) { if (e.isEscape()) { Minecraft.getInstance().pauseGame(false); return true; } return super.keyPressed(e); }
}

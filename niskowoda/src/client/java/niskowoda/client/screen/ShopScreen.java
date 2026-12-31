package niskowoda.client.screen;

import java.util.List;
import net.minecraft.client.input.KeyEvent;
import niskowoda.client.hud.HudPen;
import niskowoda.client.input.Controls;
import niskowoda.client.input.Keys;
import niskowoda.client.world.World;
import niskowoda.item.ItemDef;
import niskowoda.item.ItemList;
import niskowoda.net.Net;

/** Item shop: three shelves, one per price. */
public final class ShopScreen extends NkScreen {
	private static final int[] ROWS = {37, 68, 103, 134, 169, 200}, TINT = {0xFFE8894A, 0xFF9C8CF0, 0xFF7CC46A, 0xFF6CC8D8};

	public ShopScreen() { super("niskowoda.shop.title"); }

	@Override protected void draw(HudPen p) {
		p.rect(0, 0, p.w, p.h, 0x60141319); float x = (p.w - 380) / 2f, y = 46; p.image("panel_shop", x, y); World.Row me = World.selfRow(); List<String> own = me == null ? List.of() : me.items;
		p.text(tr("niskowoda.shop.title"), x + 16, y + 11, 1.4f, CREAM, 0, true); p.text(tr("niskowoda.shop.slots", own.size(), 6), x + 288, y + 13, 0.9f, DIM, 1, true); p.image("icon_amber", x + 302, y + 9, 16, 16, -1); p.text(World.amber + "", x + 359, y + 12, 1.2f, AMBER, 1, true);
		int i = 0; for (ItemDef d : ItemList.ALL.values()) {
			float sx = x + 11 + i % 4 * 90, sy = y + ROWS[Math.min(5, i / 4)]; boolean has = own.contains(d.id), can = World.amber >= d.price() && own.size() < 6; boolean o = spot(sx, sy, 88, 30, () -> Controls.send(b -> { b.writeByte(has ? Net.C_SELL : Net.C_BUY); b.writeUtf(d.id); }));
			p.image("slot_item" + (has ? "_owned" : o ? "_hover" : ""), sx, sy); p.image("item/" + d.id, sx + 3, sy + 3, 24, 24, has || can ? -1 : 0xFF77727C); p.rect(sx + 2, sy + 2, 2, 26, TINT[d.cat.ordinal()]); String n = tr("item.niskowoda." + d.id); p.paragraph(n, sx + 32, sy + 4, 54, 0.68f, has || can ? CREAM : DIM, 2);
			if (has) p.text(tr("niskowoda.shop.owned"), sx + 32, sy + 20, 0.7f, 0xFF9CD08A, 0, true); else { p.image("icon_amber", sx + 31, sy + 19, 9, 9, -1); p.text(d.price() + "", sx + 42, sy + 20.5f, 0.8f, can ? AMBER : 0xFF9A6A4A, 0, true); }
			if (o) tip(p, "item/" + d.id, n, TINT[d.cat.ordinal()], tr("niskowoda.shop.cat." + d.cat.name().toLowerCase(java.util.Locale.ROOT)) + (d.activeCooldown > 0 ? "  ·  " + tr("niskowoda.shop.active", Math.round(d.activeCooldown)) : ""), tr("item.niskowoda." + d.id + ".desc") + (has ? "\n" + tr("niskowoda.shop.sell", d.price() / 2) : "")); i++;
		}
		p.text(tr("niskowoda.shop.hint", Keys.name(Keys.SHOP)), p.w / 2f, y + 246, 0.85f, CREAM, 0.5f, true);
	}

	@Override public boolean keyPressed(KeyEvent e) { if (Keys.SHOP.matches(e)) { onClose(); return true; } return super.keyPressed(e); }
}

package niskowoda.client.screen;

import niskowoda.client.hud.HudPen;
import niskowoda.client.input.Controls;
import niskowoda.client.input.Keys;
import niskowoda.client.world.World;
import niskowoda.item.ItemDef;
import niskowoda.item.ItemList;
import niskowoda.net.Net;
import net.minecraft.client.input.KeyEvent;

/** Item shop. */
public final class ShopScreen extends NkScreen {
	public ShopScreen() { super("niskowoda.shop.title"); }

	@Override protected void draw(HudPen p) {
		p.rect(0, 0, p.w, p.h, 0x70101420); p.text(tr("niskowoda.shop.title"), 20, 14, 1.6f, 0xFFFFF0D0, 0, true); p.text(World.amber + "", p.w - 20, 16, 1.4f, 0xFFFFC040, 1, true); int i = 0; World.Row me = World.selfRow();
		for (ItemDef d : ItemList.ALL.values()) { float x = 20 + (i % 6) * 70, y = 40 + i / 6 * 50; boolean own = me != null && me.items.contains(d.id); boolean o = spot(x, y, 64, 44, () -> Controls.send(b -> { b.writeByte(own ? Net.C_SELL : Net.C_BUY); b.writeUtf(d.id); })); p.rect(x, y, 64, 44, own ? 0xC0405030 : 0xC0182030); p.frame(x, y, 64, 44, 1, o ? 0xFFFFF0D0 : 0x50FFF0D0); p.image("item/" + d.id, x + 4, y + 4, 24, 24, -1); p.text(tr("item.niskowoda." + d.id), x + 4, y + 32, 0.7f, 0xFFFFF0D0, 0, true); p.text(d.price() + "", x + 60, y + 6, 0.9f, World.amber >= d.price() ? 0xFFFFC040 : 0xFF806040, 1, true); i++; }
	}

	@Override public boolean keyPressed(KeyEvent e) { if (Keys.SHOP.matches(e)) { onClose(); return true; } return super.keyPressed(e); }
}

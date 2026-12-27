package niskowoda.item;

import java.util.LinkedHashMap;
import java.util.Map;
import java.util.function.Consumer;
import net.minecraft.world.phys.Vec3;
import niskowoda.core.Dmg;
import niskowoda.core.Status;
import niskowoda.core.Unit;
import niskowoda.core.UnitKind;
import niskowoda.hero.Hero;
import niskowoda.item.ItemDef.Cat;

/** All items in shop order: eight per tier. */
public final class ItemList {
	public static final Map<String, ItemDef> ALL = new LinkedHashMap<>();

	private ItemList() {}

	private static ItemDef add(String id, int tier, Cat cat, Consumer<niskowoda.hero.Stats> s) { ItemDef d = new ItemDef(id, tier, cat).stats(s); ALL.put(id, d); return d; }

	private static boolean foe(Dmg d) { return d.dst.kind == UnitKind.HERO || d.dst.isBoss(); }

	static {
		// ---- 600
		add("mokre_naboje", 1, Cat.WEAPON, s -> s.weapon += 0.14f);
		add("zardzewialy_spust", 1, Cat.WEAPON, s -> { s.attackSpeed += 0.10f; s.ammo += 0.20f; });
		add("sucharki", 1, Cat.BODY, s -> { s.maxHp += 110; s.regen += 1; });
		add("kamizelka_korkowa", 1, Cat.BODY, s -> s.resist += 0.08f);
		add("sol_trzezwiaca", 1, Cat.BODY, s -> { s.regen += 4; s.healTaken += 0.10f; });
		add("kalosze", 1, Cat.MOVE, s -> { s.speed += 0.07f; s.dodgeCd -= 0.10f; });
		add("muszla_szumiaca", 1, Cat.ABILITY, s -> s.power += 0.14f);
		add("klepsydra", 1, Cat.ABILITY, s -> s.cdr += 0.08f);
		// ---- 1500
		add("harpun", 2, Cat.WEAPON, s -> { s.weapon += 0.16f; s.structure += 0.15f; }).effect(h -> new ItemEffect(h) {
			// every hit opens the armour a little
			@Override public void afterDeal(Dmg d) { if (d.type == Dmg.Type.WEAPON && foe(d) && d.dst.alive()) d.dst.status.add(Status.Type.VULNERABLE, "harpun", 0.09f, 60, h); }
		});
		add("sieci", 2, Cat.WEAPON, s -> { s.weapon += 0.10f; s.maxHp += 80; }).effect(h -> new ItemEffect(h) {
			@Override public void afterDeal(Dmg d) { if (d.type == Dmg.Type.WEAPON && d.dst.kind != UnitKind.STRUCTURE && d.dst.alive() && ready(0.4f)) d.dst.status.add(Status.Type.SLOW, "sieci", 0.18f, 30, h); }
		});
		add("krew_meduzy", 2, Cat.WEAPON, s -> { s.weapon += 0.10f; s.lifesteal += 0.18f; });
		add("dzwonek_alarmowy", 2, Cat.BODY, s -> s.maxHp += 180).effect(h -> new ItemEffect(h) {
			@Override public void afterHurt(Dmg d) { if (h.alive() && h.hp < h.maxHp * 0.35f && ready(45)) { h.giveShield(h, "dzwonek", 260, 100); h.status.add(Status.Type.HASTE, "dzwonek", 0.2f, 50); h.match.fx("item.alarm", h, h.center()); h.sound("item.active"); } }
		});
		add("latarka_gornika", 2, Cat.ABILITY, s -> { s.power += 0.12f; s.maxHp += 60; }).effect(h -> new ItemEffect(h) {
			// ability hits light the enemy up and make it easier to hurt
			@Override public void afterDeal(Dmg d) { if (d.type == Dmg.Type.ABILITY && foe(d) && d.dst.alive()) { d.dst.status.add(Status.Type.REVEAL, "latarka", 1, 80, h); d.dst.status.add(Status.Type.VULNERABLE, "latarka", 0.08f, 80, h); } }
		});
		add("lina_abordazowa", 2, Cat.MOVE, s -> s.speed += 0.05f).active(18, h -> new ItemEffect(h) {
			@Override public boolean use() {
				if (h.rooted() || h.forced()) return false; Vec3 from = h.pos, to = h.aimPoint(16), d = to.subtract(h.eye()); double len = d.length(); if (len < 3) return false; Vec3 end = from.add(d.normalize().scale(len - 1)); int t = (int) Math.max(5, len / 1.4);
				h.match.fx("item.rope", h, to, end, t, 0); h.sound("item.active"); h.path(t, i -> from.lerp(end, (i + 1) / (double) t).add(0, Math.sin((i + 1) / (double) t * Math.PI) * 0.7, 0), 0.5f, null); return true;
			}
		});
		add("buklak", 2, Cat.BODY, s -> { s.maxHp += 120; s.healTaken += 0.12f; }).active(35, h -> new ItemEffect(h) {
			@Override public boolean use() { h.status.add(Status.Type.REGEN, "buklak", h.maxHp * 0.07f, 80, h); for (Hero a : h.match.combat.allyHeroesIn(h, h.pos, 6, false)) a.status.add(Status.Type.REGEN, "buklak", a.maxHp * 0.035f, 80, h); h.match.fx("item.drink", h, h.center()); h.sound("item.active"); return true; }
		});
		add("pas_nurka", 2, Cat.MOVE, s -> { s.tenacity += 0.35f; s.speed += 0.04f; s.maxHp += 100; });
		// ---- 3300
		add("serce_dzwonu", 3, Cat.WEAPON, s -> { s.attackSpeed += 0.22f; s.weapon += 0.18f; }).effect(h -> new ItemEffect(h) {
			private int hits;
			@Override public void afterDeal(Dmg d) {
				if (d.type != Dmg.Type.WEAPON || !d.dst.alive() || d.dst.kind == UnitKind.STRUCTURE || ++hits < 6 || !ready(0.8f)) return; hits = 0; Vec3 at = d.dst.center();
				h.match.fx("item.toll", d.dst, at, Vec3.ZERO, 3.5f, 0); h.match.sound("item.active", at, 0.7f, 0.8f); for (Unit u : h.match.combat.enemiesIn(h, at, 3.5)) h.match.combat.ability(h, u, 55, "serce_dzwonu");
			}
		});
		add("bursztynowe_oko", 3, Cat.WEAPON, s -> { s.weak += 0.35f; s.weapon += 0.22f; s.range += 0.1f; });
		add("czarna_bandera", 3, Cat.WEAPON, s -> { s.weapon += 0.15f; s.maxHp += 150; }).effect(h -> new ItemEffect(h) {
			@Override public void tick() { if (h.match.tick % 10 == 0 && h.alive()) for (Hero a : h.match.combat.allyHeroesIn(h, h.pos, 9, true)) { a.status.add(Status.Type.EMPOWER, "bandera", 0.10f, 15, h); a.status.add(Status.Type.HASTE, "bandera", 0.05f, 15, h); } }
		});
		add("skorupa_pustelnika", 3, Cat.BODY, s -> { s.maxHp += 380; s.resist += 0.10f; }).active(60, h -> new ItemEffect(h) {
			@Override public boolean use() { h.status.add(Status.Type.INVULNERABLE, "skorupa", 1, 40); h.status.add(Status.Type.SILENCE, "skorupa", 1, 40); h.hold(40); h.noWeapon(40); h.match.fx("item.shell", h, h.pos, Vec3.ZERO, 40, 0); h.sound("item.active"); return true; }
		});
		add("kotwica_kapitana", 3, Cat.BODY, s -> { s.maxHp += 250; s.resist += 0.08f; s.tenacity += 0.2f; }).active(28, h -> new ItemEffect(h) {
			@Override public boolean use() {
				Vec3 at = h.pos; h.match.fx("item.anchor", h, at, Vec3.ZERO, 5, 0); h.sound("dzwig.kotwica", 0.8f, 1.2f); for (Unit u : h.match.combat.enemiesIn(h, at.add(0, 0.8, 0), 5)) { h.match.combat.ability(h, u, 60, "kotwica_kapitana"); u.status.add(Status.Type.ROOT, "kotwica", 1, 20, h); } return true;
			}
		});
		add("pletwy_manty", 3, Cat.MOVE, s -> { s.speed += 0.14f; s.dodgeCd -= 0.35f; s.maxHp += 100; });
		add("oko_sztormu", 3, Cat.ABILITY, s -> { s.power += 0.32f; s.cdr += 0.06f; }).effect(h -> new ItemEffect(h) {
			// a hard ability hit calls lightning
			@Override public void afterDeal(Dmg d) { if (d.type == Dmg.Type.ABILITY && foe(d) && d.dst.alive() && !d.tag.equals("oko_sztormu") && d.dealt >= 30 && ready(5)) { Unit t = d.dst; h.match.fx("item.lightning", t, t.pos); h.after(6, () -> h.match.combat.ability(h, t, 70, "oko_sztormu")); } }
		});
		add("perla_przyplywu", 3, Cat.ABILITY, s -> { s.power += 0.18f; s.cdr += 0.16f; s.abilityLifesteal += 0.16f; }).effect(h -> new ItemEffect(h) {
			@Override public void onCast(int slot) { h.status.add(Status.Type.REGEN, "perla", h.maxHp * 0.02f, 60, h); h.status.add(Status.Type.HASTE, "perla", 0.12f, 40); }
		});
	}
}

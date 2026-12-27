package niskowoda.client.fx;

import net.minecraft.client.Minecraft;
import net.minecraft.client.resources.sounds.SimpleSoundInstance;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.world.phys.Vec3;
import niskowoda.Niskowoda;

/** Looks of everything that does not belong to one hero: match events, minions, structures, items, UI signals. */
public final class CommonLooks {
	private CommonLooks() {}

	/** Interface sound {@code niskowoda:<id>}, heard only here. */
	public static void ui(String id, float pitch, float volume) { Minecraft.getInstance().getSoundManager().play(SimpleSoundInstance.forUI(net.minecraft.core.Holder.direct(SoundEvent.createVariableRangeEvent(Niskowoda.id(id))), pitch, volume)); }

	public static void register() {
		WorldLooks.register();
		Looks.onFx("cast", e -> {});
		Looks.onFx("ui.ready", e -> ui("ui.ready", 1, 0.5f)); Looks.onFx("ui.buy", e -> ui("ui.buy", 1, 0.8f)); Looks.onFx("ui.deny", e -> ui("ui.deny", 1, 0.7f)); Looks.onFx("ui.kill", e -> ui("ui.kill", 1, 1)); Looks.onFx("ui.ping", e -> { ui("ui.ping", 1, 0.8f); Fx.paint(80, (d, t) -> { d.ground(Mat.GLOW, "ring", e.at(), 0.6f + (t * 4 % 1) * 1.2f, 0, Draw.alpha(0xF0FFE070, 1 - t * 4 % 1)); d.beam(Mat.GLOW, "streak", e.at(), e.at().add(0, 5, 0), 0.18f, 1, 0, Draw.alpha(0xB0FFE070, 1 - t)); }); });
		Looks.onFx("ui.hit", e -> { ui(e.b() == 2 ? "ui.hit_kill" : e.b() == 1 ? "ui.hit_weak" : "ui.hit", 1, 0.45f); }); Looks.onFx("ui.hurt", e -> { if (e.a() > 60) Fx.shake(e.at(), 0.3f); });
		Looks.onFx("hero.levelup", e -> { if (e.on() == null) return; Fx.ring("ring", e.at(), 0.4f, 2.4f, 16, 0xE0FFE070); Fx.p("dot").at(e.at().add(0, 0.4, 0)).spread(0.7).vel(0, 0.12, 0).size(0.2f, 0).glow().color(0xFFFFE890).life(18, 8).spawn(22); });
		Looks.onFx("hero.spawn", e -> { Fx.ring("ring", e.at(), 1.8f, 0.3f, 14, 0xD0C8F0FF); Fx.p("bubble").at(e.at().add(0, 0.5, 0)).spread(0.8).vel(0, 0.08, 0).size(0.18f).life(20, 10).color(0xD0D8F4FF).spawn(24); });
	}

	public static void tick() { Ambience.tick(); }

	/** Hit spark in one colour family; handy for weapons. */
	public static void impact(Vec3 at, int bright, int dark, float size) { Fx.p("spark").at(at).jitter(0.16 * size).size(0.22f * size, 0).life(6, 4).glow().color(bright, dark).stretch(2.2f).spawn(6); Fx.p("flash").at(at).size(0.5f * size, 0.9f * size).life(3).glow().color(bright).spawn(); }
}

package niskowoda.client.fx;

import net.minecraft.client.Minecraft;
import net.minecraft.client.resources.sounds.AbstractTickableSoundInstance;
import net.minecraft.client.resources.sounds.SoundInstance;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundSource;
import niskowoda.Niskowoda;
import niskowoda.client.world.World;
import niskowoda.core.Team;

/** Music, the sound of each part of the town, and the signals of match events. */
public final class Soundscape {
	private Soundscape() {}

	/** Endless sound that fades in, and fades out when something else takes its place. */
	private static final class Loop extends AbstractTickableSoundInstance {
		final String id; final float loud; boolean leaving;
		Loop(String id, SoundSource source, float loud) { super(SoundEvent.createVariableRangeEvent(Niskowoda.id(id)), source, SoundInstance.createUnseededRandom()); this.id = id; this.loud = loud; looping = true; relative = true; attenuation = Attenuation.NONE; volume = 0.001f; }
		@Override public boolean canStartSilent() { return true; }
		@Override public void tick() { volume = Math.clamp(volume + (leaving ? -loud / 40 : loud / 60), 0.001f, loud); if (leaving && volume <= 0.002f) stop(); }
	}

	private static Loop music, place;

	private static Loop swap(Loop now, String id, SoundSource source, float loud) {
		if (now != null && now.id.equals(id) && !now.isStopped()) return now;
		if (now != null) now.leaving = true; if (id.isEmpty()) return null;
		Loop l = new Loop(id, source, loud); Minecraft.getInstance().getSoundManager().play(l); return l;
	}

	public static void tick(Minecraft mc) {
		if (mc.level == null || !World.arena) { music = swap(music, "", SoundSource.MUSIC, 0); place = swap(place, "", SoundSource.AMBIENT, 0); return; }
		if (World.tick % 20 == 0) mc.getMusicManager().stopPlaying();
		boolean over = World.winner != null, late = World.match.time > 20 * 60 * 17; music = swap(music, over ? "" : World.lobby || !World.joined ? "music.menu" : late || World.match.ringing ? "music.battle" : "music.match", SoundSource.MUSIC, World.lobby ? 0.7f : 0.45f);
		place = swap(place, switch (Ambience.here()) { case "krypta" -> "ambient.krypta"; case "kanal", "polka" -> "ambient.kanal"; default -> "ambient.port"; }, SoundSource.AMBIENT, 0.5f);
	}

	static void event(World.Event e) {
		boolean ours = e.team() == World.team; String id = switch (e.id()) {
			case "odliczanie" -> "ui.countdown"; case "start" -> "ui.start"; case "cofka", "morze_wraca", "morze" -> "event.sea"; case "pustelnik", "pustelnik_wezwany" -> "event.boss"; case "slimak" -> "event.snail"; case "poziom" -> ours ? "ui.levelup" : "";
			case "koniec" -> ours ? "match.win" : "match.lose"; case "dzwon_peka", "brama_padla", "wielka_padla", "mala_padla" -> ours ? "event.bad" : "event.good"; case "wezwany_pokonany" -> ours ? "event.bad" : "event.good"; case "slimak_koniec", "pustelnik_pokonany" -> ours ? "event.good" : "event.bad"; default -> ""; };
		if (!id.isEmpty() && (e.team() == Team.NEUTRAL || e.team() == World.team || !World.spectator)) CommonLooks.ui(id, 1, 0.8f);
	}
}

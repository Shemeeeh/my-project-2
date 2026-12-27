package niskowoda.hero;

/** Magazine with a reload, for kits that need one. Show it through Kit.ammo()/ammoMax(). */
public final class Clip {
	private final Hero h;
	public final int baseSize; private final int reloadTicks;
	public int left; private int doneAt = -1;

	public Clip(Hero h, int size, int reloadTicks) { this.h = h; baseSize = size; this.reloadTicks = reloadTicks; left = size; }

	public int size() { return Math.max(1, Math.round(baseSize * h.stats.ammo)); }
	public boolean reloading() { return doneAt >= 0; }
	public boolean has() { return left > 0 && !reloading(); }
	/** Takes one round. Starts a reload by itself when that was the last one. */
	public void use() { if (--left <= 0) { left = 0; start(); } }
	public boolean start() {
		if (reloading() || left >= size()) return false;
		doneAt = h.match.tick + Math.max(4, Math.round(reloadTicks / h.stats.reload));
		h.play("reload", reloadTicks / (float) (doneAt - h.match.tick)); h.sound(h.def.id + ".reload"); return true;
	}
	/** Call every tick. Returns true on the tick the reload finishes. */
	public boolean tick() {
		if (reloading() && h.match.tick >= doneAt) { doneAt = -1; left = size(); return true; }
		if (!reloading() && h.in.pressed(Input.RELOAD)) start();
		return false;
	}
	public void cancel() { doneAt = -1; }
	public void fill() { left = size(); doneAt = -1; }
	public float progress() { return reloading() ? 1 - (doneAt - h.match.tick) / Math.max(4f, reloadTicks / h.stats.reload) : 0; }
}

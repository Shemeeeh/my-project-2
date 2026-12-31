package niskowoda.hero;

import net.minecraft.world.phys.Vec3;

/** What the player (or bot) holds. Bots fill the same fields, so kits never need to know who is in control. */
public final class Input {
	public static final int PRIMARY = 1, SECONDARY = 1 << 1, A1 = 1 << 2, A2 = 1 << 3, A3 = 1 << 4, ULT = 1 << 5, DODGE = 1 << 6, RELOAD = 1 << 7,
		ITEM1 = 1 << 8, ITEM2 = 1 << 9, JUMP = 1 << 10, SNEAK = 1 << 11, USE = 1 << 12, CANCEL = 1 << 13;

	private int held, downLatch, upLatch;
	private int down, up;
	/** Wanted walk direction in the world, length 0..1. */
	public Vec3 move = Vec3.ZERO;
	public int heldTicks1, heldTicks2;
	/** Ticks of the sender since the fire button went down, up to its release. Counted in packets, so a late packet does not change it. */
	public int firePackets;

	/** Called for every input packet. Short taps between two ticks are not lost. */
	public void receive(int bits) { if (((bits | held) & PRIMARY) != 0) firePackets = (held & PRIMARY) == 0 ? 0 : firePackets + 1; downLatch |= bits & ~held; upLatch |= held & ~bits; held = bits; }

	/** Called once at the start of a hero tick. */
	void next() {
		down = downLatch; up = upLatch; downLatch = upLatch = 0;
		heldTicks1 = held(PRIMARY) ? heldTicks1 + 1 : 0; heldTicks2 = held(SECONDARY) ? heldTicks2 + 1 : 0;
	}

	public boolean held(int b) { return ((held | down) & b) != 0; }
	public boolean pressed(int b) { return (down & b) != 0; }
	public boolean released(int b) { return (up & b) != 0; }
	public void consume(int b) { down &= ~b; up &= ~b; }
	public void clear() { held = down = up = downLatch = upLatch = 0; move = Vec3.ZERO; }
	public int bits() { return held; }

	public static int ability(int slot) { return A1 << slot; }
}

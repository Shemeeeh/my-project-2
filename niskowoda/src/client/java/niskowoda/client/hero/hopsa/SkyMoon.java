package niskowoda.client.hero.hopsa;

import com.mojang.blaze3d.platform.NativeImage;
import com.mojang.blaze3d.systems.RenderSystem;
import com.mojang.renderpearl.api.textures.GpuTexture;
import java.io.IOException;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.texture.TextureAtlas;
import net.minecraft.client.renderer.texture.TextureAtlasSprite;
import net.minecraft.data.AtlasIds;
import net.minecraft.resources.Identifier;
import net.minecraft.world.attribute.EnvironmentAttributes;
import net.minecraft.world.phys.Vec3;
import niskowoda.Niskowoda;
import niskowoda.client.fx.Draw;
import niskowoda.client.fx.Fx;
import niskowoda.client.fx.Mat;
import niskowoda.client.world.World;

/** The moon of the sky keeps every hole of the match: they are cut into the texture that vanilla draws it from, so sky shaders and Sodium see nothing new. */
final class SkyMoon {
	private static final Identifier SPRITE = Identifier.withDefaultNamespace("moon/full_moon"), FILE = Identifier.withDefaultNamespace("textures/environment/celestial/moon/full_moon.png");
	/** The moon itself is an 8 x 8 square from this pixel on, the rest of the 32 x 32 picture is its glow. */
	private static final int BODY = 12, SIZE = 32;
	/** Which hit takes which pixel: a is the first one. Dots stay for ever. */
	private static final String[] HOLES = {
		"aah..dd.",
		"aahh..d.",
		"a..h..jj",
		".llff.nj",
		"g.l.fnnb",
		"g.eee.bb",
		"mm.e..kb",
		"mcci.ikk"};

	private TextureAtlasSprite sprite; private int shown;

	/** Every tick: repaints the moon when the number of holes changed, or when a resource reload brought back a whole one. */
	void sync() {
		Minecraft mc = Minecraft.getInstance(); if (mc.level == null || mc.gui.overlay() != null) return; // on the title screen and during a reload the atlas is not there yet
		TextureAtlas atlas = mc.getAtlasManager().getAtlasOrThrow(AtlasIds.CELESTIALS); TextureAtlasSprite now = atlas.getSprite(SPRITE);
		if (now != sprite) { sprite = now; shown = 0; }
		if (shown == World.moonBites) return;
		shown = World.moonBites; GpuTexture to = atlas.getTexture().texture();
		try (var in = mc.getResourceManager().open(FILE); NativeImage img = NativeImage.read(in)) {
			cut(img, shown); img.writeToGpuTexture(RenderSystem.getDevice().createCommandEncoder(), to, 0, 0, Math.round(sprite.getU0() * to.getWidth(0)), Math.round(sprite.getV0() * to.getHeight(0)));
		} catch (IOException e) { Niskowoda.LOG.warn("the moon stays whole", e); }
	}

	private static boolean hole(int x, int y, int hits) { if (x < 0 || y < 0 || x > 7 || y > 7) return false; char c = HOLES[y].charAt(x); return c != '.' && c - 'a' < hits; }

	private static void cut(NativeImage img, int hits) {
		int k = img.getWidth() / SIZE; // other resource packs may have a finer moon
		for (int y = 0; y < 8; y++) for (int x = 0; x < 8; x++) {
			boolean gone = hole(x, y, hits), lip = hole(x, y - 1, hits) || hole(x - 1, y, hits); if (!gone && !lip) continue;
			for (int i = 0; i < k * k; i++) { int px = (BODY + x) * k + i % k, py = (BODY + y) * k + i / k, c = img.getPixel(px, py); img.setPixel(px, py, gone ? 0xFF05050A : c & 0xFF000000 | (c >> 1 & 0x7F7F7F)); }
		}
	}

	/** The hit as seen from everywhere: a flash on the moon and crumbs flying off. */
	static void flash() {
		float angle = (float) Math.toRadians(Minecraft.getInstance().gameRenderer.mainCamera().attributeProbe().getValue(EnvironmentAttributes.MOON_ANGLE, 1));
		Vec3 dir = new Vec3(-Math.sin(angle), Math.cos(angle), 0), side = new Vec3(0, 0, 1), up = dir.cross(side); double far = 150; Vec3[] way = new Vec3[14];
		for (int i = 0; i < way.length; i++) { double a = Fx.random.nextDouble() * Math.PI * 2, v = 6 + Fx.random.nextDouble() * 20; way[i] = side.scale(Math.cos(a) * v).add(up.scale(Math.sin(a) * v)); }
		Fx.paint(46, (d, t) -> {
			Vec3 at = d.cam.add(dir.scale(far)); float out = 1 - (1 - t) * (1 - t), white = Math.max(0, 1 - t * 3.2f);
			d.sprite(Mat.LIGHT, "flash", at, 22 + 70 * out, t * 40, Draw.alpha(0xFFFFFBE8, white)); d.sprite(Mat.LIGHT, "ring", at, 12 + 74 * out, 0, Draw.alpha(0xA0E8ECFF, (1 - t) * (1 - t)));
			for (int i = 0; i < way.length; i++) d.sprite(Mat.GLOW, "moon_dust", at.add(way[i].scale(out)).add(0, -16 * t * t, 0), 4.6f * (1 - t * 0.6f), t * 400 + i * 50, Draw.alpha(i % 3 == 0 ? 0xFFB9B6C8 : 0xFFF4F0DC, Math.min(1, (1 - t) * 3)));
		});
	}
}

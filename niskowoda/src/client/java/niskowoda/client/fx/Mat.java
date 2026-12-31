package niskowoda.client.fx;

import com.mojang.blaze3d.systems.RenderSystem;
import com.mojang.renderpearl.api.pipeline.BlendFunction;
import com.mojang.renderpearl.api.pipeline.ColorTargetState;
import com.mojang.renderpearl.api.pipeline.CompareOp;
import com.mojang.renderpearl.api.pipeline.DepthStencilState;
import com.mojang.renderpearl.api.textures.FilterMode;
import java.util.HashMap;
import java.util.Map;
import net.minecraft.client.renderer.pipeline.RenderPipelines;
import net.minecraft.client.renderer.pipeline.variant.EntityRenderPipelineVariant;
import net.minecraft.client.renderer.rendertype.RenderSetup;
import net.minecraft.client.renderer.rendertype.RenderType;
import net.minecraft.client.renderer.rendertype.RenderTypes;
import net.minecraft.resources.Identifier;

/** Ways to put a texture into the world. All are vanilla entity pipelines, so Sodium and shader packs see nothing unusual. */
public enum Mat {
	/** Lit by the world, hard-edged alpha. */
	CUTOUT,
	/** Lit by the world, soft alpha. */
	SOFT,
	/** Full brightness, soft alpha, no depth write. */
	GLOW,
	/** Full brightness, adds light. For sparks and flashes; keep it rare. */
	ADD,
	/** Like ADD, but the alpha counts, so light can be faint and can fade out. */
	LIGHT;

	private record Key(Identifier t, Mat m) {}
	private static final Map<Key, RenderType> CACHE = new HashMap<>();
	private static final EntityRenderPipelineVariant ADDITIVE = new EntityRenderPipelineVariant("nk_additive", new ColorTargetState(BlendFunction.ADDITIVE), new DepthStencilState(CompareOp.GREATER_THAN_OR_EQUAL, false), EntityRenderPipelineVariant.Lighting.NONE, false, false, true, false, false, true, false, false, true);
	private static final EntityRenderPipelineVariant FADING = new EntityRenderPipelineVariant("nk_light", new ColorTargetState(BlendFunction.LIGHTNING), new DepthStencilState(CompareOp.GREATER_THAN_OR_EQUAL, false), EntityRenderPipelineVariant.Lighting.NONE, false, false, true, false, false, true, false, false, true);

	public RenderType type(Identifier t) { return CACHE.computeIfAbsent(new Key(t, this), k -> switch (this) {
		case CUTOUT -> RenderTypes.entityCutout(t);
		case SOFT -> RenderTypes.entityTranslucent(t);
		case GLOW -> RenderType.create("nk_glow", RenderSetup.builder(s -> RenderPipelines.entity(new RenderPipelines.EntityParameters(EntityRenderPipelineVariant.EYES, s))).withTexture("Sampler0", t, () -> RenderSystem.getSamplerCache().getClampToEdge(FilterMode.NEAREST)).sortOnUpload().createRenderSetup());
		case ADD -> RenderType.create("nk_add", RenderSetup.nonOitBuilder(RenderPipelines.entity(new RenderPipelines.EntityParameters(ADDITIVE, null))).withTexture("Sampler0", t, () -> RenderSystem.getSamplerCache().getClampToEdge(FilterMode.NEAREST)).createRenderSetup());
		case LIGHT -> RenderType.create("nk_light", RenderSetup.nonOitBuilder(RenderPipelines.entity(new RenderPipelines.EntityParameters(FADING, null))).withTexture("Sampler0", t, () -> RenderSystem.getSamplerCache().getClampToEdge(FilterMode.NEAREST)).createRenderSetup());
	}); }

	public static void clear() { CACHE.clear(); }
}

package niskowoda.client.mixin;

import net.minecraft.client.renderer.fog.FogData;
import net.minecraft.client.renderer.fog.FogRenderer;
import niskowoda.client.world.Vision;
import niskowoda.client.world.World;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/** Smoke and darkness as normal fog. */
@Mixin(FogRenderer.class)
abstract class FogMixin {
	@Inject(method = "setupFog", at = @At("RETURN"))
	private void niskowoda$veil(CallbackInfoReturnable<FogData> cir) { if (World.arena) Vision.apply(cir.getReturnValue()); }
}

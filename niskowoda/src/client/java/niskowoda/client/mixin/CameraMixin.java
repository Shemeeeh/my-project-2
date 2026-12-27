package niskowoda.client.mixin;

import net.minecraft.client.Camera;
import net.minecraft.client.DeltaTracker;
import net.minecraft.client.renderer.state.level.CameraRenderState;
import net.minecraft.world.phys.Vec3;
import niskowoda.client.world.CameraRig;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

@Mixin(Camera.class)
abstract class CameraMixin {
	@Shadow private boolean detached;
	@Shadow protected abstract void setRotation(float yRot, float xRot);
	@Shadow protected abstract void setPosition(Vec3 position);

	@Inject(method = "alignWithEntity", at = @At("TAIL"))
	private void niskowoda$place(float partialTicks, CallbackInfo ci) { if (!CameraRig.active()) return; CameraRig.update(partialTicks); setRotation(CameraRig.yaw, CameraRig.pitch); setPosition(CameraRig.pos); detached = true; }

	@Inject(method = "calculateFov", at = @At("HEAD"), cancellable = true)
	private void niskowoda$fov(float partialTicks, CallbackInfoReturnable<Float> cir) { if (CameraRig.active()) cir.setReturnValue(CameraRig.fov(net.minecraft.client.Minecraft.getInstance().options.fov().get())); }

	@Inject(method = "extractRenderState", at = @At("TAIL"))
	private void niskowoda$noBob(CameraRenderState state, DeltaTracker tracker, CallbackInfo ci) { if (!CameraRig.active()) return; state.entityRenderState.bob = 0; state.entityRenderState.hurtTime = 0; state.isFirstPerson = false; }
}

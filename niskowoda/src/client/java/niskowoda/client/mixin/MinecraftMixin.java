package niskowoda.client.mixin;

import net.minecraft.client.Minecraft;
import niskowoda.client.input.Keys;
import niskowoda.client.world.World;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/** On the arena the vanilla attack, use, inventory and hotbar keys belong to the hero. */
@Mixin(Minecraft.class)
abstract class MinecraftMixin {
	@Inject(method = "handleKeybinds", at = @At("HEAD"))
	private void niskowoda$keys(CallbackInfo ci) { if (World.arena) Keys.swallow((Minecraft) (Object) this); }
	@Inject(method = "startAttack", at = @At("HEAD"), cancellable = true)
	private void niskowoda$attack(CallbackInfoReturnable<Boolean> cir) { if (World.arena) cir.setReturnValue(false); }
	@Inject(method = "continueAttack", at = @At("HEAD"), cancellable = true)
	private void niskowoda$mine(boolean down, CallbackInfo ci) { if (World.arena) ci.cancel(); }
	@Inject(method = "startUseItem", at = @At("HEAD"), cancellable = true)
	private void niskowoda$use(CallbackInfo ci) { if (World.arena) ci.cancel(); }
}

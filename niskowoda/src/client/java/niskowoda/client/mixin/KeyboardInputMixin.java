package niskowoda.client.mixin;

import net.minecraft.client.Minecraft;
import net.minecraft.client.player.ClientInput;
import net.minecraft.client.player.KeyboardInput;
import net.minecraft.world.entity.player.Input;
import net.minecraft.world.phys.Vec2;
import niskowoda.client.input.Controls;
import niskowoda.client.world.UnitView;
import niskowoda.client.world.World;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

@Mixin(KeyboardInput.class)
abstract class KeyboardInputMixin extends ClientInput {
	@Inject(method = "tick", at = @At("TAIL"))
	private void niskowoda$match(CallbackInfo ci) {
		if (!World.arena || !World.playing()) { if (World.arena && World.lobby) { keyPresses = Input.EMPTY; moveVector = Vec2.ZERO; } return; } Input k = keyPresses; UnitView u = World.self(); boolean stop = World.rooted || u != null && u.dead() || World.match.phase == 2;
		boolean f = k.forward(), b = k.backward(), l = k.left(), r = k.right(), j = k.jump(); if (Controls.scriptMove) { f = Controls.scriptForward > 0; b = Controls.scriptForward < 0; l = Controls.scriptLeft > 0; r = Controls.scriptLeft < 0; } if ((Controls.scripted & niskowoda.hero.Input.JUMP) != 0) j = true; var p = Minecraft.getInstance().player; var def = World.def(); if (def != null && def.autoHop && p != null && p.onGround()) j = true; if (World.freezeJump || stop) j = false; if (stop) f = b = l = r = false;
		// no vanilla sneaking or sprinting: speed comes from the hero
		keyPresses = new Input(f, b, l, r, j, false, false); moveVector = new Vec2((l ? 1 : 0) - (r ? 1 : 0), (f ? 1 : 0) - (b ? 1 : 0)).normalized();
	}
}

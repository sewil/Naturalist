package com.starfish_studios.naturalist.mixin;

import com.starfish_studios.naturalist.client.sound.DragonflySoundInstance;
import com.starfish_studios.naturalist.common.entity.Dragonfly;
import net.minecraft.client.Minecraft;
import net.minecraft.client.multiplayer.ClientPacketListener;
import net.minecraft.world.entity.Entity;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import net.minecraft.client.multiplayer.ClientLevel;
import net.minecraft.network.protocol.game.ClientboundAddMobPacket;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

@Mixin(ClientPacketListener.class)
public class ClientPacketListenerMixin {
    @Shadow
    private ClientLevel level;

    // 1.16 has no postAddEntitySoundInstance: start the buzzing once the mob is added (as vanilla does for bees).
    @Inject(at = @At(value = "TAIL"), method = "handleAddMob")
    private void handleAddMob(ClientboundAddMobPacket packet, CallbackInfo ci) {
        Entity entity = this.level.getEntity(packet.getId());
        if (entity instanceof Dragonfly) {
            Dragonfly dragonfly = ((Dragonfly) entity);
            Minecraft.getInstance().getSoundManager().queueTickingSound(new DragonflySoundInstance(dragonfly));
        }
    }
}
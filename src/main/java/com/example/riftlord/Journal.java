package com.example.riftlord;

import net.minecraft.core.BlockPos;
import net.minecraft.core.HolderLookup;
import net.minecraft.core.registries.Registries;
import net.minecraft.nbt.*;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.saveddata.SavedData;
import java.util.*;

/** Журнал временно изменённых блоков. Сохраняется вместе с миром, поэтому переживает вылет. */
final class Journal extends SavedData {
    private record Change(BlockState original, BlockState temporary) {}
    private final Map<Long, Change> changes = new HashMap<>();
    private final ArrayDeque<Long> queue = new ArrayDeque<>();

    static Journal of(ServerLevel level) {
        return level.getDataStorage().computeIfAbsent(
                new SavedData.Factory<>(Journal::new, Journal::load, null), "riftlord_journal");
    }

    boolean contains(BlockPos pos) { return changes.containsKey(pos.asLong()); }

    void record(BlockPos pos, BlockState original, BlockState temporary) {
        changes.putIfAbsent(pos.asLong(), new Change(original, temporary));
        setDirty();
    }

    /** Поставить блоки в очередь на постепенное восстановление. */
    void restoreLater(Collection<Long> positions) { queue.addAll(positions); }

    void restoreStep(ServerLevel level, int budget) {
        while (budget-- > 0 && !queue.isEmpty()) restore(level, queue.poll(), false);
    }

    /** load = true: догрузить чанк (используется после вылета и при остановке сервера). */
    private void restore(ServerLevel level, long key, boolean load) {
        Change c = changes.get(key);
        BlockPos pos = BlockPos.of(key);
        if (c == null || (!load && !level.isLoaded(pos))) return;
        if (level.getBlockState(pos) == c.temporary()) level.setBlock(pos, c.original(), Block.UPDATE_CLIENTS);
        changes.remove(key);
        setDirty();
    }

    void restoreAll(ServerLevel level) {
        queue.clear();
        for (long key : new ArrayList<>(changes.keySet())) restore(level, key, true);
    }

    private static Journal load(CompoundTag tag, HolderLookup.Provider registries) {
        Journal journal = new Journal();
        var blocks = registries.lookupOrThrow(Registries.BLOCK);
        for (Tag entry : tag.getList("changes", Tag.TAG_COMPOUND)) {
            CompoundTag t = (CompoundTag) entry;
            journal.changes.put(t.getLong("pos"), new Change(
                    NbtUtils.readBlockState(blocks, t.getCompound("from")),
                    NbtUtils.readBlockState(blocks, t.getCompound("to"))));
        }
        return journal;
    }

    @Override
    public CompoundTag save(CompoundTag tag, HolderLookup.Provider registries) {
        ListTag list = new ListTag();
        changes.forEach((pos, c) -> {
            CompoundTag t = new CompoundTag();
            t.putLong("pos", pos);
            t.put("from", NbtUtils.writeBlockState(c.original()));
            t.put("to", NbtUtils.writeBlockState(c.temporary()));
            list.add(t);
        });
        tag.put("changes", list);
        return tag;
    }
}

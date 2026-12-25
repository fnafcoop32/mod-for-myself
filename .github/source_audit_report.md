# RiftLord final-source audit

Java files: 75

## Entity and renderer inventory

### Entity / registration candidates
- Client.java (44551 bytes)
- Devourer.java (6107 bytes)
- RiftArenaManager.java (52846 bytes)
- RiftCacheBlockEntity.java (1366 bytes)
- RiftEchoEntity.java (1603 bytes)
- RiftKunaiProjectile.java (8107 bytes)
- RiftLord.java (28235 bytes)
- RiftMobClientModels.java (32945 bytes)
- RiftMobs.java (27063 bytes)
- RiftMonster.java (3379 bytes)
- RiftPortalBlockEntity.java (466 bytes)
- RiftRefineryBlock.java (3763 bytes)
- RiftRefineryBlockEntity.java (1046 bytes)
- RiftSounds.java (7866 bytes)
- RiftStalkerManager.java (6193 bytes)
- RiftWolf.java (10942 bytes)
- RiftWolfJumpPayload.java (896 bytes)
- RiftWolfModel.java (12343 bytes)
- RiftWolfRift.java (3933 bytes)
- RiftWolfRiftRenderer.java (7466 bytes)
- RiftWolfSummonItem.java (2581 bytes)
- RiftWolfSummoning.java (8656 bytes)
- WolfGravestoneItem.java (392 bytes)
- herald/HeraldArrival.java (3160 bytes)
- herald/HeraldMove.java (2599 bytes)
- herald/RiftHerald.java (14060 bytes)
- herald/client/HeraldModel.java (7173 bytes)
- herald/client/HeraldRenderer.java (6967 bytes)

### Renderer / model candidates
- RiftEchoRenderer.java (1155 bytes)
- RiftKunaiProjectileRenderer.java (3082 bytes)
- RiftMobClientModels.java (32945 bytes)
- RiftWolfModel.java (12343 bytes)
- RiftWolfRiftRenderer.java (7466 bytes)
- herald/client/HeraldModel.java (7173 bytes)
- herald/client/HeraldRenderer.java (6967 bytes)

## RiftLord.java entity/client registration excerpts


[65]
63:     // Keep this order stable: Abilities.fullSet uses chestplate, leggings, boots.
64:     static final List<DeferredHolder<Item, ArmorItem>> ARMOR = List.of(
65:             armor("rift_chestplate", ArmorItem.Type.CHESTPLATE),
66:             armor("rift_leggings", ArmorItem.Type.LEGGINGS),
67:             armor("rift_boots", ArmorItem.Type.BOOTS));

[66]
64:     static final List<DeferredHolder<Item, ArmorItem>> ARMOR = List.of(
65:             armor("rift_chestplate", ArmorItem.Type.CHESTPLATE),
66:             armor("rift_leggings", ArmorItem.Type.LEGGINGS),
67:             armor("rift_boots", ArmorItem.Type.BOOTS));
68:     static final DeferredHolder<Item, ArmorItem> HELMET =

[67]
65:             armor("rift_chestplate", ArmorItem.Type.CHESTPLATE),
66:             armor("rift_leggings", ArmorItem.Type.LEGGINGS),
67:             armor("rift_boots", ArmorItem.Type.BOOTS));
68:     static final DeferredHolder<Item, ArmorItem> HELMET =
69:             armor("rift_helmet", ArmorItem.Type.HELMET);

[69]
67:             armor("rift_boots", ArmorItem.Type.BOOTS));
68:     static final DeferredHolder<Item, ArmorItem> HELMET =
69:             armor("rift_helmet", ArmorItem.Type.HELMET);
70: 
71:     static DeferredHolder<Item, ArmorItem> abyssalArmor(String name, ArmorItem.Type type) {

[93]
91:     static final DeferredHolder<Item, Item> CRIMSON_SHARD = ITEMS.register("crimson_shard",
92:             () -> new Item(new Item.Properties().fireResistant().rarity(Rarity.RARE)));
93:     static final DeferredHolder<Item, Item> RIFT_THREAD = ITEMS.register("rift_thread",
94:             () -> new Item(new Item.Properties()));
95:     static final DeferredHolder<Item, Item> EXECUTIONER_BRAND = ITEMS.register("executioner_brand",

[101]
99:     static final DeferredHolder<Item, Item> BLADE_SHARD = ITEMS.register("blade_shard",
100:             () -> new Item(new Item.Properties()));
101:     static final DeferredHolder<Item, Item> RIFT_WEAVE = ITEMS.register("rift_weave",
102:             () -> new Item(new Item.Properties().stacksTo(1)));
103:     static final DeferredHolder<Item, Item> CLEAVER = ITEMS.register("executioner_cleaver",

[109]
107:     static final DeferredHolder<Item, Item> DUSK_BLADE = ITEMS.register("dusk_blade",
108:             () -> new RiftGear.DuskBlade());
109:     static final DeferredHolder<Item, Item> RIFT_SEAL = ITEMS.register("rift_seal",
110:             () -> new RiftGear.Seal());
111:     static final DeferredHolder<EntityType<?>, EntityType<Devourer>> DEVOURER = ENTITY_TYPES.register("devourer",

[114]
112:             () -> EntityType.Builder.of(Devourer::new, MobCategory.MONSTER)
113:                     .sized(2.2F, 4.0F).clientTrackingRange(12).build("riftlord:devourer"));
114:     static final DeferredHolder<Item, Item> RIFT_STAFF = ITEMS.register("rift_staff", () -> new RiftStaff());
115:     static final DeferredHolder<Item, Item> DEVOURER_SPAWN_EGG = ITEMS.register("devourer_spawn_egg",
116:             () -> new net.neoforged.neoforge.common.DeferredSpawnEggItem(DEVOURER, 0x180C22, 0xCD78FF, new Item.Properties()));

[123]
121:     static final DeferredHolder<Item, Item> MONARCH_METAL = ITEMS.register("monarch_metal",
122:             () -> new Item(new Item.Properties().fireResistant().rarity(Rarity.EPIC)));
123:     static final DeferredHolder<Item, Item> RIFT_CORE = ITEMS.register("rift_core",
124:             () -> new Item(new Item.Properties().fireResistant().stacksTo(1).rarity(Rarity.EPIC)));
125:     static final DeferredHolder<Item, RiftKunaiItem> RIFT_KUNAI = ITEMS.register("rift_kunai",

[125]
123:     static final DeferredHolder<Item, Item> RIFT_CORE = ITEMS.register("rift_core",
124:             () -> new Item(new Item.Properties().fireResistant().stacksTo(1).rarity(Rarity.EPIC)));
125:     static final DeferredHolder<Item, RiftKunaiItem> RIFT_KUNAI = ITEMS.register("rift_kunai",
126:             () -> new RiftKunaiItem(new Item.Properties().fireResistant().stacksTo(1).rarity(Rarity.EPIC)));
127:     static final DeferredHolder<Item, RiftScytheItem> RIFT_SCYTHE = ITEMS.register("rift_scythe",

[127]
125:     static final DeferredHolder<Item, RiftKunaiItem> RIFT_KUNAI = ITEMS.register("rift_kunai",
126:             () -> new RiftKunaiItem(new Item.Properties().fireResistant().stacksTo(1).rarity(Rarity.EPIC)));
127:     static final DeferredHolder<Item, RiftScytheItem> RIFT_SCYTHE = ITEMS.register("rift_scythe",
128:             () -> new RiftScytheItem(new Item.Properties().fireResistant().stacksTo(1).rarity(Rarity.EPIC)));
129: 

[142]
140: 
141:     // Custom black/crimson decorative blocks shared by rift arenas and Crimson Bounds.
142:     static final DeferredHolder<Block, Block> RIFT_BRICK = BLOCKS.register("rift_brick",
143:             () -> new Block(BlockBehaviour.Properties.of().strength(4.5F, 12.0F).sound(SoundType.DEEPSLATE)));
144:     static final DeferredHolder<Block, Block> RIFT_RUNE = BLOCKS.register("rift_rune",

[144]
142:     static final DeferredHolder<Block, Block> RIFT_BRICK = BLOCKS.register("rift_brick",
143:             () -> new Block(BlockBehaviour.Properties.of().strength(4.5F, 12.0F).sound(SoundType.DEEPSLATE)));
144:     static final DeferredHolder<Block, Block> RIFT_RUNE = BLOCKS.register("rift_rune",
145:             () -> new Block(BlockBehaviour.Properties.of().strength(5.0F, 18.0F)
146:                     .lightLevel(state -> 6).sound(SoundType.DEEPSLATE)));

[147]
145:             () -> new Block(BlockBehaviour.Properties.of().strength(5.0F, 18.0F)
146:                     .lightLevel(state -> 6).sound(SoundType.DEEPSLATE)));
147:     static final DeferredHolder<Block, Block> RIFT_CRYSTAL = BLOCKS.register("rift_crystal",
148:             () -> new Block(BlockBehaviour.Properties.of().strength(3.0F, 10.0F)
149:                     .lightLevel(state -> 11).sound(SoundType.AMETHYST)));

[151]
149:                     .lightLevel(state -> 11).sound(SoundType.AMETHYST)));
150: 
151:     static final DeferredHolder<Item, Item> RIFT_BRICK_ITEM = ITEMS.register("rift_brick",
152:             () -> new BlockItem(RIFT_BRICK.get(), new Item.Properties()));
153:     static final DeferredHolder<Item, Item> RIFT_RUNE_ITEM = ITEMS.register("rift_rune",

[152]
150: 
151:     static final DeferredHolder<Item, Item> RIFT_BRICK_ITEM = ITEMS.register("rift_brick",
152:             () -> new BlockItem(RIFT_BRICK.get(), new Item.Properties()));
153:     static final DeferredHolder<Item, Item> RIFT_RUNE_ITEM = ITEMS.register("rift_rune",
154:             () -> new BlockItem(RIFT_RUNE.get(), new Item.Properties()));

[153]
151:     static final DeferredHolder<Item, Item> RIFT_BRICK_ITEM = ITEMS.register("rift_brick",
152:             () -> new BlockItem(RIFT_BRICK.get(), new Item.Properties()));
153:     static final DeferredHolder<Item, Item> RIFT_RUNE_ITEM = ITEMS.register("rift_rune",
154:             () -> new BlockItem(RIFT_RUNE.get(), new Item.Properties()));
155:     static final DeferredHolder<Item, Item> RIFT_CRYSTAL_ITEM = ITEMS.register("rift_crystal",

[154]
152:             () -> new BlockItem(RIFT_BRICK.get(), new Item.Properties()));
153:     static final DeferredHolder<Item, Item> RIFT_RUNE_ITEM = ITEMS.register("rift_rune",
154:             () -> new BlockItem(RIFT_RUNE.get(), new Item.Properties()));
155:     static final DeferredHolder<Item, Item> RIFT_CRYSTAL_ITEM = ITEMS.register("rift_crystal",
156:             () -> new BlockItem(RIFT_CRYSTAL.get(), new Item.Properties()));

[155]
153:     static final DeferredHolder<Item, Item> RIFT_RUNE_ITEM = ITEMS.register("rift_rune",
154:             () -> new BlockItem(RIFT_RUNE.get(), new Item.Properties()));
155:     static final DeferredHolder<Item, Item> RIFT_CRYSTAL_ITEM = ITEMS.register("rift_crystal",
156:             () -> new BlockItem(RIFT_CRYSTAL.get(), new Item.Properties()));
157: 

[156]
154:             () -> new BlockItem(RIFT_RUNE.get(), new Item.Properties()));
155:     static final DeferredHolder<Item, Item> RIFT_CRYSTAL_ITEM = ITEMS.register("rift_crystal",
156:             () -> new BlockItem(RIFT_CRYSTAL.get(), new Item.Properties()));
157: 
158:     static final DeferredHolder<Block, Block> RIFT_PORTAL = BLOCKS.register("rift_portal",

[158]
156:             () -> new BlockItem(RIFT_CRYSTAL.get(), new Item.Properties()));
157: 
158:     static final DeferredHolder<Block, Block> RIFT_PORTAL = BLOCKS.register("rift_portal",
159:             () -> new RiftPortalBlock(BlockBehaviour.Properties.of()
160:                     .noCollission().noOcclusion().strength(-1.0F, 3_600_000.0F)

[162]
160:                     .noCollission().noOcclusion().strength(-1.0F, 3_600_000.0F)
161:                     .lightLevel(state -> state.getValue(RiftPortalBlock.CORE) ? 12 : 0).sound(SoundType.GLASS)));
162:     static final DeferredHolder<Item, Item> RIFT_PORTAL_ITEM = ITEMS.register("rift_portal",
163:             () -> new BlockItem(RIFT_PORTAL.get(), new Item.Properties()));
164:     static final DeferredHolder<BlockEntityType<?>, BlockEntityType<RiftPortalBlockEntity>> RIFT_PORTAL_ENTITY =

[163]
161:                     .lightLevel(state -> state.getValue(RiftPortalBlock.CORE) ? 12 : 0).sound(SoundType.GLASS)));
162:     static final DeferredHolder<Item, Item> RIFT_PORTAL_ITEM = ITEMS.register("rift_portal",
163:             () -> new BlockItem(RIFT_PORTAL.get(), new Item.Properties()));
164:     static final DeferredHolder<BlockEntityType<?>, BlockEntityType<RiftPortalBlockEntity>> RIFT_PORTAL_ENTITY =
165:             BLOCK_ENTITY_TYPES.register("rift_portal", () -> BlockEntityType.Builder

[164]
162:     static final DeferredHolder<Item, Item> RIFT_PORTAL_ITEM = ITEMS.register("rift_portal",
163:             () -> new BlockItem(RIFT_PORTAL.get(), new Item.Properties()));
164:     static final DeferredHolder<BlockEntityType<?>, BlockEntityType<RiftPortalBlockEntity>> RIFT_PORTAL_ENTITY =
165:             BLOCK_ENTITY_TYPES.register("rift_portal", () -> BlockEntityType.Builder
166:                     .of(RiftPortalBlockEntity::new, RIFT_PORTAL.get()).build(null));

[165]
163:             () -> new BlockItem(RIFT_PORTAL.get(), new Item.Properties()));
164:     static final DeferredHolder<BlockEntityType<?>, BlockEntityType<RiftPortalBlockEntity>> RIFT_PORTAL_ENTITY =
165:             BLOCK_ENTITY_TYPES.register("rift_portal", () -> BlockEntityType.Builder
166:                     .of(RiftPortalBlockEntity::new, RIFT_PORTAL.get()).build(null));
167: 

[166]
164:     static final DeferredHolder<BlockEntityType<?>, BlockEntityType<RiftPortalBlockEntity>> RIFT_PORTAL_ENTITY =
165:             BLOCK_ENTITY_TYPES.register("rift_portal", () -> BlockEntityType.Builder
166:                     .of(RiftPortalBlockEntity::new, RIFT_PORTAL.get()).build(null));
167: 
168:     static final DeferredHolder<Block, Block> RIFT_CACHE = BLOCKS.register("rift_cache",

[168]
166:                     .of(RiftPortalBlockEntity::new, RIFT_PORTAL.get()).build(null));
167: 
168:     static final DeferredHolder<Block, Block> RIFT_CACHE = BLOCKS.register("rift_cache",
169:             () -> new RiftCacheBlock(BlockBehaviour.Properties.of().strength(7.0F, 1_200.0F)
170:                     .requiresCorrectToolForDrops().sound(SoundType.NETHERITE_BLOCK).lightLevel(state -> 5)));

[171]
169:             () -> new RiftCacheBlock(BlockBehaviour.Properties.of().strength(7.0F, 1_200.0F)
170:                     .requiresCorrectToolForDrops().sound(SoundType.NETHERITE_BLOCK).lightLevel(state -> 5)));
171:     static final DeferredHolder<Item, Item> RIFT_CACHE_ITEM = ITEMS.register("rift_cache",
172:             () -> new BlockItem(RIFT_CACHE.get(), new Item.Properties().stacksTo(1)));
173:     static final DeferredHolder<BlockEntityType<?>, BlockEntityType<RiftCacheBlockEntity>> RIFT_CACHE_ENTITY =

[172]
170:                     .requiresCorrectToolForDrops().sound(SoundType.NETHERITE_BLOCK).lightLevel(state -> 5)));
171:     static final DeferredHolder<Item, Item> RIFT_CACHE_ITEM = ITEMS.register("rift_cache",
172:             () -> new BlockItem(RIFT_CACHE.get(), new Item.Properties().stacksTo(1)));
173:     static final DeferredHolder<BlockEntityType<?>, BlockEntityType<RiftCacheBlockEntity>> RIFT_CACHE_ENTITY =
174:             BLOCK_ENTITY_TYPES.register("rift_cache", () -> BlockEntityType.Builder

[173]
171:     static final DeferredHolder<Item, Item> RIFT_CACHE_ITEM = ITEMS.register("rift_cache",
172:             () -> new BlockItem(RIFT_CACHE.get(), new Item.Properties().stacksTo(1)));
173:     static final DeferredHolder<BlockEntityType<?>, BlockEntityType<RiftCacheBlockEntity>> RIFT_CACHE_ENTITY =
174:             BLOCK_ENTITY_TYPES.register("rift_cache", () -> BlockEntityType.Builder
175:                     .of(RiftCacheBlockEntity::new, RIFT_CACHE.get()).build(null));

[174]
172:             () -> new BlockItem(RIFT_CACHE.get(), new Item.Properties().stacksTo(1)));
173:     static final DeferredHolder<BlockEntityType<?>, BlockEntityType<RiftCacheBlockEntity>> RIFT_CACHE_ENTITY =
174:             BLOCK_ENTITY_TYPES.register("rift_cache", () -> BlockEntityType.Builder
175:                     .of(RiftCacheBlockEntity::new, RIFT_CACHE.get()).build(null));
176: 

[175]
173:     static final DeferredHolder<BlockEntityType<?>, BlockEntityType<RiftCacheBlockEntity>> RIFT_CACHE_ENTITY =
174:             BLOCK_ENTITY_TYPES.register("rift_cache", () -> BlockEntityType.Builder
175:                     .of(RiftCacheBlockEntity::new, RIFT_CACHE.get()).build(null));
176: 
177:     static final DeferredHolder<EntityType<?>, EntityType<RiftWolfRift>> RIFT_WOLF_RIFT = ENTITY_TYPES.register("rift_wolf_rift",

[177]
175:                     .of(RiftCacheBlockEntity::new, RIFT_CACHE.get()).build(null));
176: 
177:     static final DeferredHolder<EntityType<?>, EntityType<RiftWolfRift>> RIFT_WOLF_RIFT = ENTITY_TYPES.register("rift_wolf_rift",
178:             () -> EntityType.Builder.of(RiftWolfRift::new, MobCategory.MISC)
179:                     .sized(2.5F, 3.3F).clientTrackingRange(12).updateInterval(1).build("riftlord:rift_wolf_rift"));

[178]
176: 
177:     static final DeferredHolder<EntityType<?>, EntityType<RiftWolfRift>> RIFT_WOLF_RIFT = ENTITY_TYPES.register("rift_wolf_rift",
178:             () -> EntityType.Builder.of(RiftWolfRift::new, MobCategory.MISC)
179:                     .sized(2.5F, 3.3F).clientTrackingRange(12).updateInterval(1).build("riftlord:rift_wolf_rift"));
180: 

[179]
177:     static final DeferredHolder<EntityType<?>, EntityType<RiftWolfRift>> RIFT_WOLF_RIFT = ENTITY_TYPES.register("rift_wolf_rift",
178:             () -> EntityType.Builder.of(RiftWolfRift::new, MobCategory.MISC)
179:                     .sized(2.5F, 3.3F).clientTrackingRange(12).updateInterval(1).build("riftlord:rift_wolf_rift"));
180: 
181:     static final DeferredHolder<EntityType<?>, EntityType<RiftWolf>> RIFT_WOLF = ENTITY_TYPES.register("rift_wolf",

[181]
179:                     .sized(2.5F, 3.3F).clientTrackingRange(12).updateInterval(1).build("riftlord:rift_wolf_rift"));
180: 
181:     static final DeferredHolder<EntityType<?>, EntityType<RiftWolf>> RIFT_WOLF = ENTITY_TYPES.register("rift_wolf",
182:             () -> EntityType.Builder.of(RiftWolf::new, MobCategory.CREATURE)
183:                     .sized(0.80F, 1.35F).clientTrackingRange(12).build("riftlord:rift_wolf"));

[182]
180: 
181:     static final DeferredHolder<EntityType<?>, EntityType<RiftWolf>> RIFT_WOLF = ENTITY_TYPES.register("rift_wolf",
182:             () -> EntityType.Builder.of(RiftWolf::new, MobCategory.CREATURE)
183:                     .sized(0.80F, 1.35F).clientTrackingRange(12).build("riftlord:rift_wolf"));
184:     static final DeferredHolder<EntityType<?>, EntityType<RiftEchoEntity>> RIFT_ECHO = ENTITY_TYPES.register("rift_echo",

[183]
181:     static final DeferredHolder<EntityType<?>, EntityType<RiftWolf>> RIFT_WOLF = ENTITY_TYPES.register("rift_wolf",
182:             () -> EntityType.Builder.of(RiftWolf::new, MobCategory.CREATURE)
183:                     .sized(0.80F, 1.35F).clientTrackingRange(12).build("riftlord:rift_wolf"));
184:     static final DeferredHolder<EntityType<?>, EntityType<RiftEchoEntity>> RIFT_ECHO = ENTITY_TYPES.register("rift_echo",
185:             () -> EntityType.Builder.of(RiftEchoEntity::new, MobCategory.MISC)

[184]
182:             () -> EntityType.Builder.of(RiftWolf::new, MobCategory.CREATURE)
183:                     .sized(0.80F, 1.35F).clientTrackingRange(12).build("riftlord:rift_wolf"));
184:     static final DeferredHolder<EntityType<?>, EntityType<RiftEchoEntity>> RIFT_ECHO = ENTITY_TYPES.register("rift_echo",
185:             () -> EntityType.Builder.of(RiftEchoEntity::new, MobCategory.MISC)
186:                     .sized(0.62F, 1.82F).clientTrackingRange(12).updateInterval(1)

[187]
185:             () -> EntityType.Builder.of(RiftEchoEntity::new, MobCategory.MISC)
186:                     .sized(0.62F, 1.82F).clientTrackingRange(12).updateInterval(1)
187:                     .build("riftlord:rift_echo"));
188: 
189:     static final DeferredHolder<Item, WolfGravestoneItem> WOLF_GRAVESTONE = ITEMS.register("wolf_gravestone",

[192]
190:             () -> new WolfGravestoneItem(new Item.Properties().fireResistant().stacksTo(1).rarity(Rarity.EPIC)));
191: 
192:     static final DeferredHolder<Item, Item> RIFT_WOLF_CALL = ITEMS.register("rift_wolf_call",
193:             () -> new RiftWolfSummonItem(new Item.Properties().fireResistant().stacksTo(1).rarity(Rarity.EPIC)));
194:     static final DeferredHolder<Item, SpawnEggItem> RIFT_WOLF_SPAWN_EGG = ITEMS.register("rift_wolf_spawn_egg",

[193]
191: 
192:     static final DeferredHolder<Item, Item> RIFT_WOLF_CALL = ITEMS.register("rift_wolf_call",
193:             () -> new RiftWolfSummonItem(new Item.Properties().fireResistant().stacksTo(1).rarity(Rarity.EPIC)));
194:     static final DeferredHolder<Item, SpawnEggItem> RIFT_WOLF_SPAWN_EGG = ITEMS.register("rift_wolf_spawn_egg",
195:             () -> new SpawnEggItem(RIFT_WOLF.get(), 0x170D18, 0xD51B3B, new Item.Properties()));

[194]
192:     static final DeferredHolder<Item, Item> RIFT_WOLF_CALL = ITEMS.register("rift_wolf_call",
193:             () -> new RiftWolfSummonItem(new Item.Properties().fireResistant().stacksTo(1).rarity(Rarity.EPIC)));
194:     static final DeferredHolder<Item, SpawnEggItem> RIFT_WOLF_SPAWN_EGG = ITEMS.register("rift_wolf_spawn_egg",
195:             () -> new SpawnEggItem(RIFT_WOLF.get(), 0x170D18, 0xD51B3B, new Item.Properties()));
196: 

[195]
193:             () -> new RiftWolfSummonItem(new Item.Properties().fireResistant().stacksTo(1).rarity(Rarity.EPIC)));
194:     static final DeferredHolder<Item, SpawnEggItem> RIFT_WOLF_SPAWN_EGG = ITEMS.register("rift_wolf_spawn_egg",
195:             () -> new SpawnEggItem(RIFT_WOLF.get(), 0x170D18, 0xD51B3B, new Item.Properties()));
196: 
197:     static final DeferredHolder<EntityType<?>, EntityType<RiftMobs.RiftMage>> RIFT_MAGE = ENTITY_TYPES.register("rift_mage",

[197]
195:             () -> new SpawnEggItem(RIFT_WOLF.get(), 0x170D18, 0xD51B3B, new Item.Properties()));
196: 
197:     static final DeferredHolder<EntityType<?>, EntityType<RiftMobs.RiftMage>> RIFT_MAGE = ENTITY_TYPES.register("rift_mage",
198:             () -> EntityType.Builder.of(RiftMobs.RiftMage::new, MobCategory.MONSTER)
199:                     .sized(0.82F, 2.10F).clientTrackingRange(10).build("riftlord:rift_mage"));

[198]
196: 
197:     static final DeferredHolder<EntityType<?>, EntityType<RiftMobs.RiftMage>> RIFT_MAGE = ENTITY_TYPES.register("rift_mage",
198:             () -> EntityType.Builder.of(RiftMobs.RiftMage::new, MobCategory.MONSTER)
199:                     .sized(0.82F, 2.10F).clientTrackingRange(10).build("riftlord:rift_mage"));
200:     static final DeferredHolder<EntityType<?>, EntityType<RiftMobs.RiftExecutioner>> RIFT_EXECUTIONER = ENTITY_TYPES.register("rift_executioner",

[199]
197:     static final DeferredHolder<EntityType<?>, EntityType<RiftMobs.RiftMage>> RIFT_MAGE = ENTITY_TYPES.register("rift_mage",
198:             () -> EntityType.Builder.of(RiftMobs.RiftMage::new, MobCategory.MONSTER)
199:                     .sized(0.82F, 2.10F).clientTrackingRange(10).build("riftlord:rift_mage"));
200:     static final DeferredHolder<EntityType<?>, EntityType<RiftMobs.RiftExecutioner>> RIFT_EXECUTIONER = ENTITY_TYPES.register("rift_executioner",
201:             () -> EntityType.Builder.of(RiftMobs.RiftExecutioner::new, MobCategory.MONSTER)

[200]
198:             () -> EntityType.Builder.of(RiftMobs.RiftMage::new, MobCategory.MONSTER)
199:                     .sized(0.82F, 2.10F).clientTrackingRange(10).build("riftlord:rift_mage"));
200:     static final DeferredHolder<EntityType<?>, EntityType<RiftMobs.RiftExecutioner>> RIFT_EXECUTIONER = ENTITY_TYPES.register("rift_executioner",
201:             () -> EntityType.Builder.of(RiftMobs.RiftExecutioner::new, MobCategory.MONSTER)
202:                     .sized(1.18F, 2.90F).clientTrackingRange(12).build("riftlord:rift_executioner"));

[202]
200:     static final DeferredHolder<EntityType<?>, EntityType<RiftMobs.RiftExecutioner>> RIFT_EXECUTIONER = ENTITY_TYPES.register("rift_executioner",
201:             () -> EntityType.Builder.of(RiftMobs.RiftExecutioner::new, MobCategory.MONSTER)
202:                     .sized(1.18F, 2.90F).clientTrackingRange(12).build("riftlord:rift_executioner"));
203:     static final DeferredHolder<EntityType<?>, EntityType<RiftMobs.RiftSentinel>> RIFT_SENTINEL = ENTITY_TYPES.register("rift_sentinel",
204:             () -> EntityType.Builder.of(RiftMobs.RiftSentinel::new, MobCategory.MONSTER)

[203]
201:             () -> EntityType.Builder.of(RiftMobs.RiftExecutioner::new, MobCategory.MONSTER)
202:                     .sized(1.18F, 2.90F).clientTrackingRange(12).build("riftlord:rift_executioner"));
203:     static final DeferredHolder<EntityType<?>, EntityType<RiftMobs.RiftSentinel>> RIFT_SENTINEL = ENTITY_TYPES.register("rift_sentinel",
204:             () -> EntityType.Builder.of(RiftMobs.RiftSentinel::new, MobCategory.MONSTER)
205:                     .sized(0.95F, 2.85F).clientTrackingRange(12).build("riftlord:rift_sentinel"));

[205]
203:     static final DeferredHolder<EntityType<?>, EntityType<RiftMobs.RiftSentinel>> RIFT_SENTINEL = ENTITY_TYPES.register("rift_sentinel",
204:             () -> EntityType.Builder.of(RiftMobs.RiftSentinel::new, MobCategory.MONSTER)
205:                     .sized(0.95F, 2.85F).clientTrackingRange(12).build("riftlord:rift_sentinel"));
206:     static final DeferredHolder<EntityType<?>, EntityType<RiftMobs.FallenBlade>> FALLEN_BLADE = ENTITY_TYPES.register("fallen_blade",
207:             () -> EntityType.Builder.of(RiftMobs.FallenBlade::new, MobCategory.MONSTER)

[209]
207:             () -> EntityType.Builder.of(RiftMobs.FallenBlade::new, MobCategory.MONSTER)
208:                     .sized(0.7F, 1.95F).clientTrackingRange(12).build("riftlord:fallen_blade"));
209:     static final DeferredHolder<EntityType<?>, EntityType<RiftMobs.RiftStalker>> RIFT_STALKER = ENTITY_TYPES.register("rift_stalker",
210:             () -> EntityType.Builder.of(RiftMobs.RiftStalker::new, MobCategory.MONSTER)
211:                     .sized(0.92F, 3.1F).clientTrackingRange(16).build("riftlord:rift_stalker"));

[210]
208:                     .sized(0.7F, 1.95F).clientTrackingRange(12).build("riftlord:fallen_blade"));
209:     static final DeferredHolder<EntityType<?>, EntityType<RiftMobs.RiftStalker>> RIFT_STALKER = ENTITY_TYPES.register("rift_stalker",
210:             () -> EntityType.Builder.of(RiftMobs.RiftStalker::new, MobCategory.MONSTER)
211:                     .sized(0.92F, 3.1F).clientTrackingRange(16).build("riftlord:rift_stalker"));
212:     static final DeferredHolder<EntityType<?>, EntityType<RiftKunaiProjectile>> RIFT_KUNAI_PROJECTILE = ENTITY_TYPES.register("rift_kunai_projectile",

[211]
209:     static final DeferredHolder<EntityType<?>, EntityType<RiftMobs.RiftStalker>> RIFT_STALKER = ENTITY_TYPES.register("rift_stalker",
210:             () -> EntityType.Builder.of(RiftMobs.RiftStalker::new, MobCategory.MONSTER)
211:                     .sized(0.92F, 3.1F).clientTrackingRange(16).build("riftlord:rift_stalker"));
212:     static final DeferredHolder<EntityType<?>, EntityType<RiftKunaiProjectile>> RIFT_KUNAI_PROJECTILE = ENTITY_TYPES.register("rift_kunai_projectile",
213:             () -> EntityType.Builder.<RiftKunaiProjectile>of(RiftKunaiProjectile::new, MobCategory.MISC)

[212]
210:             () -> EntityType.Builder.of(RiftMobs.RiftStalker::new, MobCategory.MONSTER)
211:                     .sized(0.92F, 3.1F).clientTrackingRange(16).build("riftlord:rift_stalker"));
212:     static final DeferredHolder<EntityType<?>, EntityType<RiftKunaiProjectile>> RIFT_KUNAI_PROJECTILE = ENTITY_TYPES.register("rift_kunai_projectile",
213:             () -> EntityType.Builder.<RiftKunaiProjectile>of(RiftKunaiProjectile::new, MobCategory.MISC)
214:                     .sized(0.22F, 0.22F).clientTrackingRange(8).updateInterval(1).build("riftlord:rift_kunai_projectile"));

[214]
212:     static final DeferredHolder<EntityType<?>, EntityType<RiftKunaiProjectile>> RIFT_KUNAI_PROJECTILE = ENTITY_TYPES.register("rift_kunai_projectile",
213:             () -> EntityType.Builder.<RiftKunaiProjectile>of(RiftKunaiProjectile::new, MobCategory.MISC)
214:                     .sized(0.22F, 0.22F).clientTrackingRange(8).updateInterval(1).build("riftlord:rift_kunai_projectile"));
215: 
216:     static final DeferredHolder<Item, Item> RIFT_MAGE_SPAWN_EGG = ITEMS.register("rift_mage_spawn_egg",

[216]
214:                     .sized(0.22F, 0.22F).clientTrackingRange(8).updateInterval(1).build("riftlord:rift_kunai_projectile"));
215: 
216:     static final DeferredHolder<Item, Item> RIFT_MAGE_SPAWN_EGG = ITEMS.register("rift_mage_spawn_egg",
217:             () -> new SpawnEggItem(RIFT_MAGE.get(), 0x4A0A12, 0xE02040, new Item.Properties()));
218:     static final DeferredHolder<Item, Item> RIFT_EXECUTIONER_SPAWN_EGG = ITEMS.register("rift_executioner_spawn_egg",

[217]
215: 
216:     static final DeferredHolder<Item, Item> RIFT_MAGE_SPAWN_EGG = ITEMS.register("rift_mage_spawn_egg",
217:             () -> new SpawnEggItem(RIFT_MAGE.get(), 0x4A0A12, 0xE02040, new Item.Properties()));
218:     static final DeferredHolder<Item, Item> RIFT_EXECUTIONER_SPAWN_EGG = ITEMS.register("rift_executioner_spawn_egg",
219:             () -> new SpawnEggItem(RIFT_EXECUTIONER.get(), 0x1A0508, 0xC01830, new Item.Properties()));

[218]
216:     static final DeferredHolder<Item, Item> RIFT_MAGE_SPAWN_EGG = ITEMS.register("rift_mage_spawn_egg",
217:             () -> new SpawnEggItem(RIFT_MAGE.get(), 0x4A0A12, 0xE02040, new Item.Properties()));
218:     static final DeferredHolder<Item, Item> RIFT_EXECUTIONER_SPAWN_EGG = ITEMS.register("rift_executioner_spawn_egg",
219:             () -> new SpawnEggItem(RIFT_EXECUTIONER.get(), 0x1A0508, 0xC01830, new Item.Properties()));
220:     static final DeferredHolder<Item, Item> RIFT_SENTINEL_SPAWN_EGG = ITEMS.register("rift_sentinel_spawn_egg",

[219]
217:             () -> new SpawnEggItem(RIFT_MAGE.get(), 0x4A0A12, 0xE02040, new Item.Properties()));
218:     static final DeferredHolder<Item, Item> RIFT_EXECUTIONER_SPAWN_EGG = ITEMS.register("rift_executioner_spawn_egg",
219:             () -> new SpawnEggItem(RIFT_EXECUTIONER.get(), 0x1A0508, 0xC01830, new Item.Properties()));
220:     static final DeferredHolder<Item, Item> RIFT_SENTINEL_SPAWN_EGG = ITEMS.register("rift_sentinel_spawn_egg",
221:             () -> new SpawnEggItem(RIFT_SENTINEL.get(), 0x2A1018, 0xFF3040, new Item.Properties()));

[220]
218:     static final DeferredHolder<Item, Item> RIFT_EXECUTIONER_SPAWN_EGG = ITEMS.register("rift_executioner_spawn_egg",
219:             () -> new SpawnEggItem(RIFT_EXECUTIONER.get(), 0x1A0508, 0xC01830, new Item.Properties()));
220:     static final DeferredHolder<Item, Item> RIFT_SENTINEL_SPAWN_EGG = ITEMS.register("rift_sentinel_spawn_egg",
221:             () -> new SpawnEggItem(RIFT_SENTINEL.get(), 0x2A1018, 0xFF3040, new Item.Properties()));
222:     static final DeferredHolder<Item, Item> FALLEN_BLADE_SPAWN_EGG = ITEMS.register("fallen_blade_spawn_egg",

[221]
219:             () -> new SpawnEggItem(RIFT_EXECUTIONER.get(), 0x1A0508, 0xC01830, new Item.Properties()));
220:     static final DeferredHolder<Item, Item> RIFT_SENTINEL_SPAWN_EGG = ITEMS.register("rift_sentinel_spawn_egg",
221:             () -> new SpawnEggItem(RIFT_SENTINEL.get(), 0x2A1018, 0xFF3040, new Item.Properties()));
222:     static final DeferredHolder<Item, Item> FALLEN_BLADE_SPAWN_EGG = ITEMS.register("fallen_blade_spawn_egg",
223:             () -> new SpawnEggItem(FALLEN_BLADE.get(), 0x180810, 0xFF5060, new Item.Properties()));

[225]
223:             () -> new SpawnEggItem(FALLEN_BLADE.get(), 0x180810, 0xFF5060, new Item.Properties()));
224: 
225:     static final DeferredHolder<Item, Item> RIFT_STALKER_SPAWN_EGG = ITEMS.register("rift_stalker_spawn_egg",
226:             () -> new SpawnEggItem(RIFT_STALKER.get(), 0x160D20, 0xF32B68, new Item.Properties()));
227:     static final DeferredHolder<EntityType<?>, EntityType<com.example.riftlord.herald.RiftHerald>> RIFT_HERALD =

[226]
224: 
225:     static final DeferredHolder<Item, Item> RIFT_STALKER_SPAWN_EGG = ITEMS.register("rift_stalker_spawn_egg",
226:             () -> new SpawnEggItem(RIFT_STALKER.get(), 0x160D20, 0xF32B68, new Item.Properties()));
227:     static final DeferredHolder<EntityType<?>, EntityType<com.example.riftlord.herald.RiftHerald>> RIFT_HERALD =
228:             ENTITY_TYPES.register("rift_herald", () -> EntityType.Builder.of(

[227]
225:     static final DeferredHolder<Item, Item> RIFT_STALKER_SPAWN_EGG = ITEMS.register("rift_stalker_spawn_egg",
226:             () -> new SpawnEggItem(RIFT_STALKER.get(), 0x160D20, 0xF32B68, new Item.Properties()));
227:     static final DeferredHolder<EntityType<?>, EntityType<com.example.riftlord.herald.RiftHerald>> RIFT_HERALD =
228:             ENTITY_TYPES.register("rift_herald", () -> EntityType.Builder.of(
229:                     com.example.riftlord.herald.RiftHerald::new, MobCategory.MONSTER)

[228]
226:             () -> new SpawnEggItem(RIFT_STALKER.get(), 0x160D20, 0xF32B68, new Item.Properties()));
227:     static final DeferredHolder<EntityType<?>, EntityType<com.example.riftlord.herald.RiftHerald>> RIFT_HERALD =
228:             ENTITY_TYPES.register("rift_herald", () -> EntityType.Builder.of(
229:                     com.example.riftlord.herald.RiftHerald::new, MobCategory.MONSTER)
230:                     .sized(2.0F, 4.2F).clientTrackingRange(8).updateInterval(2).build("riftlord:rift_herald"));

[229]
227:     static final DeferredHolder<EntityType<?>, EntityType<com.example.riftlord.herald.RiftHerald>> RIFT_HERALD =
228:             ENTITY_TYPES.register("rift_herald", () -> EntityType.Builder.of(
229:                     com.example.riftlord.herald.RiftHerald::new, MobCategory.MONSTER)
230:                     .sized(2.0F, 4.2F).clientTrackingRange(8).updateInterval(2).build("riftlord:rift_herald"));
231:     static final DeferredHolder<Item, Item> RIFT_HERALD_SPAWN_EGG = ITEMS.register("rift_herald_spawn_egg",

[230]
228:             ENTITY_TYPES.register("rift_herald", () -> EntityType.Builder.of(
229:                     com.example.riftlord.herald.RiftHerald::new, MobCategory.MONSTER)
230:                     .sized(2.0F, 4.2F).clientTrackingRange(8).updateInterval(2).build("riftlord:rift_herald"));
231:     static final DeferredHolder<Item, Item> RIFT_HERALD_SPAWN_EGG = ITEMS.register("rift_herald_spawn_egg",
232:             () -> new SpawnEggItem(RIFT_HERALD.get(), 0x17070D, 0xE42A5D, new Item.Properties()));

[231]
229:                     com.example.riftlord.herald.RiftHerald::new, MobCategory.MONSTER)
230:                     .sized(2.0F, 4.2F).clientTrackingRange(8).updateInterval(2).build("riftlord:rift_herald"));
231:     static final DeferredHolder<Item, Item> RIFT_HERALD_SPAWN_EGG = ITEMS.register("rift_herald_spawn_egg",
232:             () -> new SpawnEggItem(RIFT_HERALD.get(), 0x17070D, 0xE42A5D, new Item.Properties()));
233: 

[232]
230:                     .sized(2.0F, 4.2F).clientTrackingRange(8).updateInterval(2).build("riftlord:rift_herald"));
231:     static final DeferredHolder<Item, Item> RIFT_HERALD_SPAWN_EGG = ITEMS.register("rift_herald_spawn_egg",
232:             () -> new SpawnEggItem(RIFT_HERALD.get(), 0x17070D, 0xE42A5D, new Item.Properties()));
233: 
234:     static final DeferredRegister<CreativeModeTab> TABS = DeferredRegister.create(Registries.CREATIVE_MODE_TAB, ID);

[248]
246:                     out.accept(CRIMSON_SHARD.get());
247:                     out.accept(RUBY.get());
248:                     out.accept(RIFT_THREAD.get());
249:                     out.accept(EXECUTIONER_BRAND.get());
250:                     out.accept(SENTINEL_CORE.get());

[252]
250:                     out.accept(SENTINEL_CORE.get());
251:                     out.accept(BLADE_SHARD.get());
252:                     out.accept(RIFT_WEAVE.get());
253:                     out.accept(CLEAVER.get());
254:                     out.accept(WARD_AMULET.get());

[256]
254:                     out.accept(WARD_AMULET.get());
255:                     out.accept(DUSK_BLADE.get());
256:                     out.accept(RIFT_SEAL.get());
257:                     out.accept(REFINED_NETHERITE.get());
258:                     out.accept(MONARCH_METAL.get());

[259]
257:                     out.accept(REFINED_NETHERITE.get());
258:                     out.accept(MONARCH_METAL.get());
259:                     out.accept(RIFT_CORE.get());
260:                     out.accept(RIFT_KUNAI.get());
261:                     out.accept(RIFT_SCYTHE.get());

[260]
258:                     out.accept(MONARCH_METAL.get());
259:                     out.accept(RIFT_CORE.get());
260:                     out.accept(RIFT_KUNAI.get());
261:                     out.accept(RIFT_SCYTHE.get());
262:                     out.accept(NETHERITE_REFINERY_ITEM.get());

[261]
259:                     out.accept(RIFT_CORE.get());
260:                     out.accept(RIFT_KUNAI.get());
261:                     out.accept(RIFT_SCYTHE.get());
262:                     out.accept(NETHERITE_REFINERY_ITEM.get());
263:                     out.accept(RIFT_BRICK_ITEM.get());

[263]
261:                     out.accept(RIFT_SCYTHE.get());
262:                     out.accept(NETHERITE_REFINERY_ITEM.get());
263:                     out.accept(RIFT_BRICK_ITEM.get());
264:                     out.accept(RIFT_RUNE_ITEM.get());
265:                     out.accept(RIFT_CRYSTAL_ITEM.get());

[264]
262:                     out.accept(NETHERITE_REFINERY_ITEM.get());
263:                     out.accept(RIFT_BRICK_ITEM.get());
264:                     out.accept(RIFT_RUNE_ITEM.get());
265:                     out.accept(RIFT_CRYSTAL_ITEM.get());
266:                     out.accept(RIFT_CACHE_ITEM.get());

[265]
263:                     out.accept(RIFT_BRICK_ITEM.get());
264:                     out.accept(RIFT_RUNE_ITEM.get());
265:                     out.accept(RIFT_CRYSTAL_ITEM.get());
266:                     out.accept(RIFT_CACHE_ITEM.get());
267:                     out.accept(RIFT_MAGE_SPAWN_EGG.get());

[266]
264:                     out.accept(RIFT_RUNE_ITEM.get());
265:                     out.accept(RIFT_CRYSTAL_ITEM.get());
266:                     out.accept(RIFT_CACHE_ITEM.get());
267:                     out.accept(RIFT_MAGE_SPAWN_EGG.get());
268:                     out.accept(RIFT_EXECUTIONER_SPAWN_EGG.get());

[267]
265:                     out.accept(RIFT_CRYSTAL_ITEM.get());
266:                     out.accept(RIFT_CACHE_ITEM.get());
267:                     out.accept(RIFT_MAGE_SPAWN_EGG.get());
268:                     out.accept(RIFT_EXECUTIONER_SPAWN_EGG.get());
269:                     out.accept(RIFT_SENTINEL_SPAWN_EGG.get());

[268]
266:                     out.accept(RIFT_CACHE_ITEM.get());
267:                     out.accept(RIFT_MAGE_SPAWN_EGG.get());
268:                     out.accept(RIFT_EXECUTIONER_SPAWN_EGG.get());
269:                     out.accept(RIFT_SENTINEL_SPAWN_EGG.get());
270:                     out.accept(FALLEN_BLADE_SPAWN_EGG.get());

[269]
267:                     out.accept(RIFT_MAGE_SPAWN_EGG.get());
268:                     out.accept(RIFT_EXECUTIONER_SPAWN_EGG.get());
269:                     out.accept(RIFT_SENTINEL_SPAWN_EGG.get());
270:                     out.accept(FALLEN_BLADE_SPAWN_EGG.get());
271:                     out.accept(WOLF_GRAVESTONE.get());

[272]
270:                     out.accept(FALLEN_BLADE_SPAWN_EGG.get());
271:                     out.accept(WOLF_GRAVESTONE.get());
272:                     out.accept(RIFT_WOLF_CALL.get());
273:                     out.accept(RIFT_WOLF_SPAWN_EGG.get());
274:                     out.accept(RIFT_STALKER_SPAWN_EGG.get());

[273]
271:                     out.accept(WOLF_GRAVESTONE.get());
272:                     out.accept(RIFT_WOLF_CALL.get());
273:                     out.accept(RIFT_WOLF_SPAWN_EGG.get());
274:                     out.accept(RIFT_STALKER_SPAWN_EGG.get());
275:                     out.accept(DEVOURER_SPAWN_EGG.get());

[274]
272:                     out.accept(RIFT_WOLF_CALL.get());
273:                     out.accept(RIFT_WOLF_SPAWN_EGG.get());
274:                     out.accept(RIFT_STALKER_SPAWN_EGG.get());
275:                     out.accept(DEVOURER_SPAWN_EGG.get());
276:                     out.accept(RIFT_HERALD_SPAWN_EGG.get());

[276]
274:                     out.accept(RIFT_STALKER_SPAWN_EGG.get());
275:                     out.accept(DEVOURER_SPAWN_EGG.get());
276:                     out.accept(RIFT_HERALD_SPAWN_EGG.get());
277:                     out.accept(RIFT_STAFF.get());
278:                     out.accept(RIFT_PORTAL_ITEM.get());

[277]
275:                     out.accept(DEVOURER_SPAWN_EGG.get());
276:                     out.accept(RIFT_HERALD_SPAWN_EGG.get());
277:                     out.accept(RIFT_STAFF.get());
278:                     out.accept(RIFT_PORTAL_ITEM.get());
279:                 })

[278]
276:                     out.accept(RIFT_HERALD_SPAWN_EGG.get());
277:                     out.accept(RIFT_STAFF.get());
278:                     out.accept(RIFT_PORTAL_ITEM.get());
279:                 })
280:                 .build());

[299]
297:         ITEMS.register(bus);
298:         bus.addListener((net.neoforged.neoforge.event.entity.EntityAttributeCreationEvent e) -> {
299:             e.put(RIFT_HERALD.get(), com.example.riftlord.herald.RiftHerald.attributes().build());
300:             e.put(RIFT_WOLF.get(), RiftWolf.createAttributes().build());
301:             e.put(RIFT_ECHO.get(), RiftEchoEntity.createAttributes().build());

[300]
298:         bus.addListener((net.neoforged.neoforge.event.entity.EntityAttributeCreationEvent e) -> {
299:             e.put(RIFT_HERALD.get(), com.example.riftlord.herald.RiftHerald.attributes().build());
300:             e.put(RIFT_WOLF.get(), RiftWolf.createAttributes().build());
301:             e.put(RIFT_ECHO.get(), RiftEchoEntity.createAttributes().build());
302:             e.put(RIFT_MAGE.get(), RiftMobs.RiftMage.createAttributes().build());

[301]
299:             e.put(RIFT_HERALD.get(), com.example.riftlord.herald.RiftHerald.attributes().build());
300:             e.put(RIFT_WOLF.get(), RiftWolf.createAttributes().build());
301:             e.put(RIFT_ECHO.get(), RiftEchoEntity.createAttributes().build());
302:             e.put(RIFT_MAGE.get(), RiftMobs.RiftMage.createAttributes().build());
303:             e.put(RIFT_EXECUTIONER.get(), RiftMobs.RiftExecutioner.createAttributes().build());

[302]
300:             e.put(RIFT_WOLF.get(), RiftWolf.createAttributes().build());
301:             e.put(RIFT_ECHO.get(), RiftEchoEntity.createAttributes().build());
302:             e.put(RIFT_MAGE.get(), RiftMobs.RiftMage.createAttributes().build());
303:             e.put(RIFT_EXECUTIONER.get(), RiftMobs.RiftExecutioner.createAttributes().build());
304:             e.put(RIFT_SENTINEL.get(), RiftMobs.RiftSentinel.createAttributes().build());

[303]
301:             e.put(RIFT_ECHO.get(), RiftEchoEntity.createAttributes().build());
302:             e.put(RIFT_MAGE.get(), RiftMobs.RiftMage.createAttributes().build());
303:             e.put(RIFT_EXECUTIONER.get(), RiftMobs.RiftExecutioner.createAttributes().build());
304:             e.put(RIFT_SENTINEL.get(), RiftMobs.RiftSentinel.createAttributes().build());
305:             e.put(FALLEN_BLADE.get(), RiftMobs.FallenBlade.createAttributes().build());

[304]
302:             e.put(RIFT_MAGE.get(), RiftMobs.RiftMage.createAttributes().build());
303:             e.put(RIFT_EXECUTIONER.get(), RiftMobs.RiftExecutioner.createAttributes().build());
304:             e.put(RIFT_SENTINEL.get(), RiftMobs.RiftSentinel.createAttributes().build());
305:             e.put(FALLEN_BLADE.get(), RiftMobs.FallenBlade.createAttributes().build());
306:             e.put(RIFT_STALKER.get(), RiftMobs.RiftStalker.createAttributes().build());

[306]
304:             e.put(RIFT_SENTINEL.get(), RiftMobs.RiftSentinel.createAttributes().build());
305:             e.put(FALLEN_BLADE.get(), RiftMobs.FallenBlade.createAttributes().build());
306:             e.put(RIFT_STALKER.get(), RiftMobs.RiftStalker.createAttributes().build());
307:             e.put(DEVOURER.get(), Devourer.createAttributes().build());
308:         });

[315]
313:             if (e.getEntity() instanceof net.minecraft.server.level.ServerPlayer player
314:                     && player.tickCount % 20 == 0
315:                     && player.getVehicle() instanceof RiftWolf wolf) {
316:                 RiftlordDiagnostics.event("WOLF_RIDE",
317:                         "player=" + player.getGameProfile().getName()

[350]
348:             net.playToClient(WorldSlashCooldownPayload.TYPE, WorldSlashCooldownPayload.CODEC,
349:                     (payload, ctx) -> ctx.enqueueWork(() -> Client.worldSlashCooldown(payload)));
350:             net.playToServer(RiftWolfJumpPayload.TYPE, RiftWolfJumpPayload.CODEC,
351:                     (payload, ctx) -> ctx.enqueueWork(() -> RiftWolf.handleJumpRequest(ctx.player(), payload.press())));
352:             net.playToClient(FxPayload.TYPE, FxPayload.CODEC,

[351]
349:                     (payload, ctx) -> ctx.enqueueWork(() -> Client.worldSlashCooldown(payload)));
350:             net.playToServer(RiftWolfJumpPayload.TYPE, RiftWolfJumpPayload.CODEC,
351:                     (payload, ctx) -> ctx.enqueueWork(() -> RiftWolf.handleJumpRequest(ctx.player(), payload.press())));
352:             net.playToClient(FxPayload.TYPE, FxPayload.CODEC,
353:                     (payload, ctx) -> ctx.enqueueWork(() -> SlashFx.add(payload)));

[385]
383:         NeoForge.EVENT_BUS.addListener((net.neoforged.neoforge.event.tick.ServerTickEvent.Post e) -> {
384:             Abilities.serverTick(e.getServer());
385:             RiftWolfSummoning.serverTick(e.getServer());
386:             RiftArenaManager.serverTick(e.getServer());
387:             SpatialInstability.tickHerald(e.getServer().overworld());

[407]
405:         RiftArenaManager.init();
406:         RiftKunaiManager.init();
407:         RiftStalkerManager.init();
408:         if (FMLEnvironment.dist.isClient()) Client.init(bus);
409:     }

## Client.java entity/client registration excerpts


[8]
6: import net.minecraft.client.Minecraft;
7: import net.minecraft.client.model.PlayerModel;
8: import net.minecraft.client.renderer.entity.player.PlayerRenderer;
9: import net.neoforged.neoforge.client.event.EntityRenderersEvent;
10: import net.minecraft.world.entity.player.Player;

[9]
7: import net.minecraft.client.model.PlayerModel;
8: import net.minecraft.client.renderer.entity.player.PlayerRenderer;
9: import net.neoforged.neoforge.client.event.EntityRenderersEvent;
10: import net.minecraft.world.entity.player.Player;
11: import net.minecraft.world.phys.Vec3;

[460]
458: 
459:     private static final KeyMapping[] KEYS = {
460:             key("rift_ability", InputConstants.KEY_R), key("double", InputConstants.KEY_G),
461:             key("world", InputConstants.KEY_V), key("domain", InputConstants.KEY_B),
462:             key("phase", InputConstants.KEY_H), key("chain", InputConstants.KEY_J)};

[565]
563:      * trapped mob instead of one of the portals surrounding it.
564:      */
565:     private static RiftWolfRift getAimedAbyssalPortal(Minecraft mc) {
566:         if (mc.player == null || mc.level == null) return null;
567:         Vec3 from = mc.player.getEyePosition();

[578]
576:         net.minecraft.world.phys.AABB search = mc.player.getBoundingBox()
577:                 .expandTowards(direction.scale(96.0)).inflate(3.0, 3.0, 3.0);
578:         RiftWolfRift best = null;
579:         double bestDistance = maxDistance;
580:         for (RiftWolfRift portal : mc.level.getEntitiesOfClass(RiftWolfRift.class, search,

[580]
578:         RiftWolfRift best = null;
579:         double bestDistance = maxDistance;
580:         for (RiftWolfRift portal : mc.level.getEntitiesOfClass(RiftWolfRift.class, search,
581:                 entity -> entity.isAlive()
582:                         && entity.getVisualType() == RiftWolfRift.TYPE_ABYSSAL

[582]
580:         for (RiftWolfRift portal : mc.level.getEntitiesOfClass(RiftWolfRift.class, search,
581:                 entity -> entity.isAlive()
582:                         && entity.getVisualType() == RiftWolfRift.TYPE_ABYSSAL
583:                         && entity.getAbyssalOwner() == mc.player.getId())) {
584:             var intersection = portal.getBoundingBox().inflate(0.90, 0.90, 0.90).clip(from, to);

[617]
615:     private static void wolfJumpInput() {
616:         Minecraft mc = Minecraft.getInstance();
617:         boolean mountedOnRiftWolf = mc.player != null && mc.player.getVehicle() instanceof RiftWolf;
618:         boolean jumpDown = mountedOnRiftWolf && mc.options.keyJump.isDown();
619:         if (jumpDown && !wolfJumpKeyWasDown && mc.player.getVehicle() instanceof RiftWolf wolf) {

[618]
616:         Minecraft mc = Minecraft.getInstance();
617:         boolean mountedOnRiftWolf = mc.player != null && mc.player.getVehicle() instanceof RiftWolf;
618:         boolean jumpDown = mountedOnRiftWolf && mc.options.keyJump.isDown();
619:         if (jumpDown && !wolfJumpKeyWasDown && mc.player.getVehicle() instanceof RiftWolf wolf) {
620:             int kind = wolf.performRiderJump(mc.player);

[619]
617:         boolean mountedOnRiftWolf = mc.player != null && mc.player.getVehicle() instanceof RiftWolf;
618:         boolean jumpDown = mountedOnRiftWolf && mc.options.keyJump.isDown();
619:         if (jumpDown && !wolfJumpKeyWasDown && mc.player.getVehicle() instanceof RiftWolf wolf) {
620:             int kind = wolf.performRiderJump(mc.player);
621:             if (kind > 0) PacketDistributor.sendToServer(new RiftWolfJumpPayload(kind));

[621]
619:         if (jumpDown && !wolfJumpKeyWasDown && mc.player.getVehicle() instanceof RiftWolf wolf) {
620:             int kind = wolf.performRiderJump(mc.player);
621:             if (kind > 0) PacketDistributor.sendToServer(new RiftWolfJumpPayload(kind));
622:         }
623:         wolfJumpKeyWasDown = jumpDown;

[678]
676:     }
677: 
678:     private static void addBloodMonarchLayer(EntityRenderersEvent.AddLayers event) {
679:         for (var skin : event.getSkins()) {
680:             var renderer = event.getSkin(skin);

[680]
678:     private static void addBloodMonarchLayer(EntityRenderersEvent.AddLayers event) {
679:         for (var skin : event.getSkins()) {
680:             var renderer = event.getSkin(skin);
681:             if (renderer instanceof PlayerRenderer playerRenderer) {
682:                 boolean slim = skin == net.minecraft.client.resources.PlayerSkin.Model.SLIM;

[681]
679:         for (var skin : event.getSkins()) {
680:             var renderer = event.getSkin(skin);
681:             if (renderer instanceof PlayerRenderer playerRenderer) {
682:                 boolean slim = skin == net.minecraft.client.resources.PlayerSkin.Model.SLIM;
683:                 var layer = slim ? net.minecraft.client.model.geom.ModelLayers.PLAYER_SLIM

[686]
684:                         : net.minecraft.client.model.geom.ModelLayers.PLAYER;
685:                 try {
686:                     var field = net.minecraft.client.renderer.entity.LivingEntityRenderer.class.getDeclaredField("model");
687:                     field.setAccessible(true);
688:                     field.set(playerRenderer, new RiftPlayerModel(event.getEntityModels().bakeLayer(layer), slim));

[688]
686:                     var field = net.minecraft.client.renderer.entity.LivingEntityRenderer.class.getDeclaredField("model");
687:                     field.setAccessible(true);
688:                     field.set(playerRenderer, new RiftPlayerModel(event.getEntityModels().bakeLayer(layer), slim));
689:                 } catch (ReflectiveOperationException ex) {
690:                     com.mojang.logging.LogUtils.getLogger().warn("Rift Lord: анимации игрока отключены", ex);

[692]
690:                     com.mojang.logging.LogUtils.getLogger().warn("Rift Lord: анимации игрока отключены", ex);
691:                 }
692:                 playerRenderer.addLayer(new BloodMonarchArmorLayer(playerRenderer));
693:                 playerRenderer.addLayer(new AbyssalArmorLayer(playerRenderer));
694:             }

[693]
691:                 }
692:                 playerRenderer.addLayer(new BloodMonarchArmorLayer(playerRenderer));
693:                 playerRenderer.addLayer(new AbyssalArmorLayer(playerRenderer));
694:             }
695:         }

[703]
701:         RiftIntroClient.init();
702:         StormClient.init();
703:         bus.addListener((net.neoforged.neoforge.client.event.EntityRenderersEvent.RegisterRenderers e) -> {
704:             e.registerBlockEntityRenderer(RiftLord.RIFT_PORTAL_ENTITY.get(), RiftPortalBlockRenderer::new);
705:             e.registerEntityRenderer(RiftLord.RIFT_WOLF_RIFT.get(), RiftWolfRiftRenderer::new);

[704]
702:         StormClient.init();
703:         bus.addListener((net.neoforged.neoforge.client.event.EntityRenderersEvent.RegisterRenderers e) -> {
704:             e.registerBlockEntityRenderer(RiftLord.RIFT_PORTAL_ENTITY.get(), RiftPortalBlockRenderer::new);
705:             e.registerEntityRenderer(RiftLord.RIFT_WOLF_RIFT.get(), RiftWolfRiftRenderer::new);
706:             e.registerEntityRenderer(RiftLord.RIFT_HERALD.get(), com.example.riftlord.herald.client.HeraldRenderer::new);

[705]
703:         bus.addListener((net.neoforged.neoforge.client.event.EntityRenderersEvent.RegisterRenderers e) -> {
704:             e.registerBlockEntityRenderer(RiftLord.RIFT_PORTAL_ENTITY.get(), RiftPortalBlockRenderer::new);
705:             e.registerEntityRenderer(RiftLord.RIFT_WOLF_RIFT.get(), RiftWolfRiftRenderer::new);
706:             e.registerEntityRenderer(RiftLord.RIFT_HERALD.get(), com.example.riftlord.herald.client.HeraldRenderer::new);
707:             e.registerEntityRenderer(RiftLord.RIFT_WOLF.get(), RiftWolfModel.Renderer::new);

[706]
704:             e.registerBlockEntityRenderer(RiftLord.RIFT_PORTAL_ENTITY.get(), RiftPortalBlockRenderer::new);
705:             e.registerEntityRenderer(RiftLord.RIFT_WOLF_RIFT.get(), RiftWolfRiftRenderer::new);
706:             e.registerEntityRenderer(RiftLord.RIFT_HERALD.get(), com.example.riftlord.herald.client.HeraldRenderer::new);
707:             e.registerEntityRenderer(RiftLord.RIFT_WOLF.get(), RiftWolfModel.Renderer::new);
708:             e.registerEntityRenderer(RiftLord.RIFT_ECHO.get(), RiftEchoRenderer::new);

[707]
705:             e.registerEntityRenderer(RiftLord.RIFT_WOLF_RIFT.get(), RiftWolfRiftRenderer::new);
706:             e.registerEntityRenderer(RiftLord.RIFT_HERALD.get(), com.example.riftlord.herald.client.HeraldRenderer::new);
707:             e.registerEntityRenderer(RiftLord.RIFT_WOLF.get(), RiftWolfModel.Renderer::new);
708:             e.registerEntityRenderer(RiftLord.RIFT_ECHO.get(), RiftEchoRenderer::new);
709:             e.registerEntityRenderer(RiftLord.RIFT_MAGE.get(), RiftMobClientModels.MageRenderer::new);

[708]
706:             e.registerEntityRenderer(RiftLord.RIFT_HERALD.get(), com.example.riftlord.herald.client.HeraldRenderer::new);
707:             e.registerEntityRenderer(RiftLord.RIFT_WOLF.get(), RiftWolfModel.Renderer::new);
708:             e.registerEntityRenderer(RiftLord.RIFT_ECHO.get(), RiftEchoRenderer::new);
709:             e.registerEntityRenderer(RiftLord.RIFT_MAGE.get(), RiftMobClientModels.MageRenderer::new);
710:             e.registerEntityRenderer(RiftLord.RIFT_EXECUTIONER.get(), RiftMobClientModels.ExecutionerRenderer::new);

[709]
707:             e.registerEntityRenderer(RiftLord.RIFT_WOLF.get(), RiftWolfModel.Renderer::new);
708:             e.registerEntityRenderer(RiftLord.RIFT_ECHO.get(), RiftEchoRenderer::new);
709:             e.registerEntityRenderer(RiftLord.RIFT_MAGE.get(), RiftMobClientModels.MageRenderer::new);
710:             e.registerEntityRenderer(RiftLord.RIFT_EXECUTIONER.get(), RiftMobClientModels.ExecutionerRenderer::new);
711:             e.registerEntityRenderer(RiftLord.RIFT_SENTINEL.get(), RiftMobClientModels.SentinelRenderer::new);

[710]
708:             e.registerEntityRenderer(RiftLord.RIFT_ECHO.get(), RiftEchoRenderer::new);
709:             e.registerEntityRenderer(RiftLord.RIFT_MAGE.get(), RiftMobClientModels.MageRenderer::new);
710:             e.registerEntityRenderer(RiftLord.RIFT_EXECUTIONER.get(), RiftMobClientModels.ExecutionerRenderer::new);
711:             e.registerEntityRenderer(RiftLord.RIFT_SENTINEL.get(), RiftMobClientModels.SentinelRenderer::new);
712:             e.registerEntityRenderer(RiftLord.FALLEN_BLADE.get(), RiftMobClientModels.BladeRenderer::new);

[711]
709:             e.registerEntityRenderer(RiftLord.RIFT_MAGE.get(), RiftMobClientModels.MageRenderer::new);
710:             e.registerEntityRenderer(RiftLord.RIFT_EXECUTIONER.get(), RiftMobClientModels.ExecutionerRenderer::new);
711:             e.registerEntityRenderer(RiftLord.RIFT_SENTINEL.get(), RiftMobClientModels.SentinelRenderer::new);
712:             e.registerEntityRenderer(RiftLord.FALLEN_BLADE.get(), RiftMobClientModels.BladeRenderer::new);
713:             e.registerEntityRenderer(RiftLord.RIFT_STALKER.get(), RiftMobClientModels.StalkerRenderer::new);

[712]
710:             e.registerEntityRenderer(RiftLord.RIFT_EXECUTIONER.get(), RiftMobClientModels.ExecutionerRenderer::new);
711:             e.registerEntityRenderer(RiftLord.RIFT_SENTINEL.get(), RiftMobClientModels.SentinelRenderer::new);
712:             e.registerEntityRenderer(RiftLord.FALLEN_BLADE.get(), RiftMobClientModels.BladeRenderer::new);
713:             e.registerEntityRenderer(RiftLord.RIFT_STALKER.get(), RiftMobClientModels.StalkerRenderer::new);
714:             e.registerEntityRenderer(RiftLord.RIFT_KUNAI_PROJECTILE.get(), RiftKunaiProjectileRenderer::new);

[713]
711:             e.registerEntityRenderer(RiftLord.RIFT_SENTINEL.get(), RiftMobClientModels.SentinelRenderer::new);
712:             e.registerEntityRenderer(RiftLord.FALLEN_BLADE.get(), RiftMobClientModels.BladeRenderer::new);
713:             e.registerEntityRenderer(RiftLord.RIFT_STALKER.get(), RiftMobClientModels.StalkerRenderer::new);
714:             e.registerEntityRenderer(RiftLord.RIFT_KUNAI_PROJECTILE.get(), RiftKunaiProjectileRenderer::new);
715:             e.registerEntityRenderer(RiftLord.DEVOURER.get(), RiftMobClientModels.DevourerRenderer::new);

[714]
712:             e.registerEntityRenderer(RiftLord.FALLEN_BLADE.get(), RiftMobClientModels.BladeRenderer::new);
713:             e.registerEntityRenderer(RiftLord.RIFT_STALKER.get(), RiftMobClientModels.StalkerRenderer::new);
714:             e.registerEntityRenderer(RiftLord.RIFT_KUNAI_PROJECTILE.get(), RiftKunaiProjectileRenderer::new);
715:             e.registerEntityRenderer(RiftLord.DEVOURER.get(), RiftMobClientModels.DevourerRenderer::new);
716:         });

[715]
713:             e.registerEntityRenderer(RiftLord.RIFT_STALKER.get(), RiftMobClientModels.StalkerRenderer::new);
714:             e.registerEntityRenderer(RiftLord.RIFT_KUNAI_PROJECTILE.get(), RiftKunaiProjectileRenderer::new);
715:             e.registerEntityRenderer(RiftLord.DEVOURER.get(), RiftMobClientModels.DevourerRenderer::new);
716:         });
717:         bus.addListener((net.neoforged.neoforge.client.event.EntityRenderersEvent.RegisterLayerDefinitions e) -> {

[717]
715:             e.registerEntityRenderer(RiftLord.DEVOURER.get(), RiftMobClientModels.DevourerRenderer::new);
716:         });
717:         bus.addListener((net.neoforged.neoforge.client.event.EntityRenderersEvent.RegisterLayerDefinitions e) -> {
718:             e.registerLayerDefinition(com.example.riftlord.herald.client.HeraldRenderer.LAYER, com.example.riftlord.herald.client.HeraldRenderer::layer);
719:             e.registerLayerDefinition(RiftWolfModel.LAYER, RiftWolfModel::createBodyLayer);

[718]
716:         });
717:         bus.addListener((net.neoforged.neoforge.client.event.EntityRenderersEvent.RegisterLayerDefinitions e) -> {
718:             e.registerLayerDefinition(com.example.riftlord.herald.client.HeraldRenderer.LAYER, com.example.riftlord.herald.client.HeraldRenderer::layer);
719:             e.registerLayerDefinition(RiftWolfModel.LAYER, RiftWolfModel::createBodyLayer);
720:             e.registerLayerDefinition(RiftMobClientModels.MageModel.LAYER, RiftMobClientModels.MageModel::createBodyLayer);

[719]
717:         bus.addListener((net.neoforged.neoforge.client.event.EntityRenderersEvent.RegisterLayerDefinitions e) -> {
718:             e.registerLayerDefinition(com.example.riftlord.herald.client.HeraldRenderer.LAYER, com.example.riftlord.herald.client.HeraldRenderer::layer);
719:             e.registerLayerDefinition(RiftWolfModel.LAYER, RiftWolfModel::createBodyLayer);
720:             e.registerLayerDefinition(RiftMobClientModels.MageModel.LAYER, RiftMobClientModels.MageModel::createBodyLayer);
721:             e.registerLayerDefinition(RiftMobClientModels.ExecutionerModel.LAYER, RiftMobClientModels.ExecutionerModel::createBodyLayer);

[720]
718:             e.registerLayerDefinition(com.example.riftlord.herald.client.HeraldRenderer.LAYER, com.example.riftlord.herald.client.HeraldRenderer::layer);
719:             e.registerLayerDefinition(RiftWolfModel.LAYER, RiftWolfModel::createBodyLayer);
720:             e.registerLayerDefinition(RiftMobClientModels.MageModel.LAYER, RiftMobClientModels.MageModel::createBodyLayer);
721:             e.registerLayerDefinition(RiftMobClientModels.ExecutionerModel.LAYER, RiftMobClientModels.ExecutionerModel::createBodyLayer);
722:             e.registerLayerDefinition(RiftMobClientModels.SentinelModel.LAYER, RiftMobClientModels.SentinelModel::createBodyLayer);

[721]
719:             e.registerLayerDefinition(RiftWolfModel.LAYER, RiftWolfModel::createBodyLayer);
720:             e.registerLayerDefinition(RiftMobClientModels.MageModel.LAYER, RiftMobClientModels.MageModel::createBodyLayer);
721:             e.registerLayerDefinition(RiftMobClientModels.ExecutionerModel.LAYER, RiftMobClientModels.ExecutionerModel::createBodyLayer);
722:             e.registerLayerDefinition(RiftMobClientModels.SentinelModel.LAYER, RiftMobClientModels.SentinelModel::createBodyLayer);
723:             e.registerLayerDefinition(RiftMobClientModels.DevourerModel.LAYER, RiftMobClientModels.DevourerModel::createBodyLayer);

[722]
720:             e.registerLayerDefinition(RiftMobClientModels.MageModel.LAYER, RiftMobClientModels.MageModel::createBodyLayer);
721:             e.registerLayerDefinition(RiftMobClientModels.ExecutionerModel.LAYER, RiftMobClientModels.ExecutionerModel::createBodyLayer);
722:             e.registerLayerDefinition(RiftMobClientModels.SentinelModel.LAYER, RiftMobClientModels.SentinelModel::createBodyLayer);
723:             e.registerLayerDefinition(RiftMobClientModels.DevourerModel.LAYER, RiftMobClientModels.DevourerModel::createBodyLayer);
724:             e.registerLayerDefinition(RiftMobClientModels.BladeModel.LAYER, RiftMobClientModels.BladeModel::createBodyLayer);

[723]
721:             e.registerLayerDefinition(RiftMobClientModels.ExecutionerModel.LAYER, RiftMobClientModels.ExecutionerModel::createBodyLayer);
722:             e.registerLayerDefinition(RiftMobClientModels.SentinelModel.LAYER, RiftMobClientModels.SentinelModel::createBodyLayer);
723:             e.registerLayerDefinition(RiftMobClientModels.DevourerModel.LAYER, RiftMobClientModels.DevourerModel::createBodyLayer);
724:             e.registerLayerDefinition(RiftMobClientModels.BladeModel.LAYER, RiftMobClientModels.BladeModel::createBodyLayer);
725:             e.registerLayerDefinition(RiftMobClientModels.StalkerModel.LAYER, RiftMobClientModels.StalkerModel::createBodyLayer);

[724]
722:             e.registerLayerDefinition(RiftMobClientModels.SentinelModel.LAYER, RiftMobClientModels.SentinelModel::createBodyLayer);
723:             e.registerLayerDefinition(RiftMobClientModels.DevourerModel.LAYER, RiftMobClientModels.DevourerModel::createBodyLayer);
724:             e.registerLayerDefinition(RiftMobClientModels.BladeModel.LAYER, RiftMobClientModels.BladeModel::createBodyLayer);
725:             e.registerLayerDefinition(RiftMobClientModels.StalkerModel.LAYER, RiftMobClientModels.StalkerModel::createBodyLayer);
726:         });

[725]
723:             e.registerLayerDefinition(RiftMobClientModels.DevourerModel.LAYER, RiftMobClientModels.DevourerModel::createBodyLayer);
724:             e.registerLayerDefinition(RiftMobClientModels.BladeModel.LAYER, RiftMobClientModels.BladeModel::createBodyLayer);
725:             e.registerLayerDefinition(RiftMobClientModels.StalkerModel.LAYER, RiftMobClientModels.StalkerModel::createBodyLayer);
726:         });
727:         bus.addListener(Client::addBloodMonarchLayer);

[733]
731:             if (e.isUseItem() && minecraft.player != null && minecraft.level != null
732:                     && AbyssalAbilityManager.fullSet(minecraft.player) && minecraft.player.isInvisible()) {
733:                 RiftWolfRift portal = getAimedAbyssalPortal(minecraft);
734:                 if (portal != null) {
735:                     e.setCanceled(true);

[744]
742:             if (minecraft.player == null || minecraft.hitResult == null) return;
743:             if (minecraft.hitResult.getType() != net.minecraft.world.phys.HitResult.Type.MISS) return;
744:             if (!minecraft.player.getMainHandItem().is(RiftLord.RIFT_SCYTHE.get())) return;
745:             if (minecraft.player.getAttackStrengthScale(0.0F) < 0.999F) return;
746:             PacketDistributor.sendToServer(new UsePayload(10));

## Source: RiftHerald.java

### java/com/example/riftlord/herald/RiftHerald.java (14060 bytes)

package com.example.riftlord.herald;

import com.example.riftlord.CrimsonDimension;
import com.example.riftlord.RiftSounds.HeraldCue;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.chat.Component;
import net.minecraft.network.syncher.*;
import net.minecraft.server.level.*;
import net.minecraft.util.Mth;
import net.minecraft.world.BossEvent;
import net.minecraft.world.Difficulty;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.ai.attributes.*;
import net.minecraft.world.entity.monster.Monster;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.*;
import net.minecraft.world.phys.*;
import java.util.*;

public final class RiftHerald extends Monster {
    private static final EntityDataAccessor<Integer> MOVE = SynchedEntityData.defineId(RiftHerald.class,EntityDataSerializers.INT);
    private static final EntityDataAccessor<Integer> PHASE = SynchedEntityData.defineId(RiftHerald.class,EntityDataSerializers.INT);
    private static final EntityDataAccessor<Integer> AGE = SynchedEntityData.defineId(RiftHerald.class,EntityDataSerializers.INT);
    private static final EntityDataAccessor<BlockPos> BASE = SynchedEntityData.defineId(RiftHerald.class,EntityDataSerializers.BLOCK_POS);
    private static final EntityDataAccessor<org.joml.Vector3f> ORIGIN = SynchedEntityData.defineId(RiftHerald.class,EntityDataSerializers.VECTOR3);
    private static final EntityDataAccessor<org.joml.Vector3f> MARK = SynchedEntityData.defineId(RiftHerald.class,EntityDataSerializers.VECTOR3);
    private static final EntityDataAccessor<Float> ANGLE = SynchedEntityData.defineId(RiftHerald.class,EntityDataSerializers.FLOAT);
    private final ServerBossEvent bar = new ServerBossEvent(getDisplayName(),BossEvent.BossBarColor.RED,BossEvent.BossBarOverlay.NOTCHED_10);
    private final Set<ServerPlayer> trackers = new HashSet<>();
    private final int[] cooldown = new int[HeraldMove.values().length];
    private static final HeraldMove[] ATTACKS = {HeraldMove.CLEAVE,HeraldMove.CROSS,HeraldMove.LANCE,HeraldMove.BREACH,HeraldMove.GRAVITY,HeraldMove.STORM,HeraldMove.ECHO};
    private BlockPos anchor;
    private boolean intro, eclipse;
    private int recovery, pathDelay, timer;
    private HeraldMove previous = HeraldMove.IDLE;

    public RiftHerald(EntityType<? extends RiftHerald> type, Level level) {
        super(type,level); setPersistenceRequired(); xpReward=65;
    }
    public static AttributeSupplier.Builder attributes() {
        return Monster.createMonsterAttributes().add(Attributes.MAX_HEALTH,340).add(Attributes.ARMOR,8)
                .add(Attributes.MOVEMENT_SPEED,.30).add(Attributes.FOLLOW_RANGE,34)
                .add(Attributes.KNOCKBACK_RESISTANCE,1).add(Attributes.STEP_HEIGHT,1.05);
    }
    @Override protected void defineSynchedData(SynchedEntityData.Builder b) {
        super.defineSynchedData(b);
        b.define(MOVE,0).define(PHASE,1).define(AGE,0).define(BASE,BlockPos.ZERO)
                .define(ORIGIN,new org.joml.Vector3f()).define(MARK,new org.joml.Vector3f()).define(ANGLE,0F);
    }
    static boolean eligible(Player p) { return p.isAlive() && !p.isCreative() && !p.isSpectator(); }
    void setAnchor(BlockPos p) { anchor=p.immutable(); }
    public HeraldMove move() { return HeraldMove.byId(entityData.get(MOVE)); }
    public int phase() { return entityData.get(PHASE); }
    public float moveAge(float partial) { return entityData.get(AGE)+partial; }
    public float angle() { return entityData.get(ANGLE); }
    private Vec3 point(EntityDataAccessor<org.joml.Vector3f> key) {
        var v=entityData.get(key);
        return Vec3.atLowerCornerOf(entityData.get(BASE)).add(v.x(),v.y(),v.z());
    }
    public Vec3 origin() { return point(ORIGIN); }
    public Vec3 mark() { return point(MARK); }
    @Override public boolean removeWhenFarAway(double d) { return false; }
    @Override protected boolean shouldDespawnInPeaceful() { return false; }
    @Override public void startSeenByPlayer(ServerPlayer p) { super.startSeenByPlayer(p); trackers.add(p); }
    @Override public void stopSeenByPlayer(ServerPlayer p) { super.stopSeenByPlayer(p); trackers.remove(p); bar.removePlayer(p); }
    @Override public void remove(RemovalReason reason) { bar.removeAllPlayers(); trackers.clear(); super.remove(reason); }

    private void start(HeraldMove m, Vec3 target) {
        BlockPos base=blockPosition();
        Vec3 corner=Vec3.atLowerCornerOf(base), aim=target.subtract(position());
        entityData.set(BASE,base);
        entityData.set(ORIGIN,position().subtract(corner).toVector3f());
        entityData.set(MARK,target.subtract(corner).toVector3f());
        entityData.set(ANGLE,aim.horizontalDistanceSqr()<.01 ? (float)Math.toRadians(getYRot()+90) : (float)Math.atan2(aim.z,aim.x));
        entityData.set(MOVE,m.ordinal()); entityData.set(AGE,0); timer=0;
        getNavigation().stop();
        if (m.pulses()>0) {
            previous=m; cooldown[m.ordinal()]=m.duration+m.cooldown;
            face();
            cue(HeraldCue.WINDUP,1.35F,switch(m) {
                case CLEAVE -> 1.2F; case CROSS -> 1.05F; case LANCE -> 1.38F;
                case BREACH -> .93F; case GRAVITY -> .76F; case STORM -> 1.28F; case ECHO -> .68F; default -> .62F;
            });
        } else if (m==HeraldMove.ARRIVAL) cue(HeraldCue.ARRIVAL,2,.95F);
        else if (m!=HeraldMove.IDLE && m!=HeraldMove.DEATH) cue(HeraldCue.COLLAPSE,1.4F,.84F);
    }
    private void face() { float y=(float)Math.toDegrees(angle())-90; setYRot(y); yBodyRot=y; setYHeadRot(y); }
    private void cue(HeraldCue s,float volume,float pitch) { s.emit(level(),position(),volume,pitch); }
    @Override protected void customServerAiStep() {
        super.customServerAiStep();
        if (!(level() instanceof ServerLevel world) || !isAlive()) return;
        if (anchor==null) setAnchor(blockPosition());
        if (recovery>0) recovery--;
        if (pathDelay>0) pathDelay--;
        for (int i=0;i<cooldown.length;i++) if(cooldown[i]>0) cooldown[i]--;
        float hp=getHealth()/getMaxHealth();
        boolean peaceful=world.getDifficulty()==Difficulty.PEACEFUL;
        if (tickCount%5==0) {
            bar.setProgress(hp);
            bar.setColor(phase()==1?BossEvent.BossBarColor.RED:phase()==2?BossEvent.BossBarColor.PURPLE:BossEvent.BossBarColor.WHITE);
            bar.setName(Component.translatable("boss.riftlord.herald.phase",getDisplayName(),Component.translatable("boss.riftlord.herald.phase_"+phase())));
            for (var p:trackers) if (!peaceful && eligible(p) && distanceToSqr(p)<48*48) bar.addPlayer(p); else bar.removePlayer(p);
        }
        if (!intro && move()==HeraldMove.IDLE) { start(HeraldMove.ARRIVAL,position()); return; }
        Vec3 home=Vec3.atBottomCenterOf(anchor);
        var players=peaceful ? List.<ServerPlayer>of() : world.players().stream().filter(p->eligible(p)
                && distanceToSqr(p)<34*34 && p.distanceToSqr(home)<44*44).toList();
        HeraldMove m=move();
        if (m!=HeraldMove.IDLE) {
            entityData.set(AGE,++timer);
            getNavigation().stop(); setDeltaMovement(getDeltaMovement().multiply(.28,1,.28));
            if (m.pulses()>0) {
                if (players.isEmpty()) { start(HeraldMove.IDLE,position()); recovery=20; return; }
                face();
                if (m==HeraldMove.GRAVITY && timer>=22 && timer<=44 && timer%3==0) pull(players);
                for (int i=0;i<m.pulses();i++) if(timer==m.hit(i)) {
                    if(m==HeraldMove.ECLIPSE) eclipse=true;
                    impact(world,m,players,i);
                }
            } else if ((m==HeraldMove.ARRIVAL && (timer==34 || timer==75)) || (m==HeraldMove.SHIFT && timer==24)) {
                world.sendParticles(CrimsonDimension.scarletDust(1.6F),getX(),getY()+2,getZ(),44,1,1.25,1,.03);
            }
            if (timer>=m.duration) {
                if(m==HeraldMove.ARRIVAL) intro=true;
                start(HeraldMove.IDLE,position()); recovery=m==HeraldMove.ECLIPSE?42:22-4*phase();
            }
            return;
        }
        ServerPlayer target=null;
        if (getTarget() instanceof ServerPlayer held && players.contains(held)) target=held;
        for (var p:players) if (target==null || distanceToSqr(p)<distanceToSqr(target)*.76) target=p;
        if (target!=getTarget()) setTarget(target);
        if (target==null || distanceToSqr(home)>48*48) {
            if (pathDelay==0) {
                if (distanceToSqr(home)>9 && world.hasChunkAt(anchor)) getNavigation().moveTo(home.x,home.y,home.z,.85);
                else getNavigation().stop();
                pathDelay=30;
            }
            return;
        }
        int next=hp<=.30F?3:hp<=.70F?2:1;
        if(next>phase()) { entityData.set(PHASE,next); start(HeraldMove.SHIFT,position()); return; }
        double d=distanceToSqr(target); boolean visible=clear(position(),target);
        if (recovery==0 && visible && Math.abs(target.getY()-getY())<5) {
            m=hp<=.15F && !eclipse && d<19*19 ? HeraldMove.ECLIPSE : choose(d);
            if(m!=HeraldMove.IDLE) { start(m,target.position()); return; }
        }
        if(pathDelay==0) {
            if(d>3.7*3.7 || !visible) getNavigation().moveTo(target,.98+phase()*.09); else getNavigation().stop();
            pathDelay=14;
        }
        getLookControl().setLookAt(target,20F,35F);
    }
    private HeraldMove choose(double d) {
        int sum=0; HeraldMove result=HeraldMove.IDLE;
        for(var m:ATTACKS) {
            if(cooldown[m.ordinal()]>0) continue;
            int w=switch(m) {
                case CLEAVE -> d<5.8*5.8?11:0; case CROSS -> d<6.5*6.5?9:0;
                case LANCE -> d>5*5 && d<27*27?12:0; case BREACH -> d>=4*4 && d<23*23?9:0;
                case GRAVITY -> phase()>=2 && d>=4*4 && d<19*19?15:0;
                case STORM -> phase()==3 && d<13*13?19:0;
                case ECHO -> phase()>=2 && d>=4*4 && d<14*14?(phase()==3?16:8):0;
                default -> 0;
            };
            if(previous==m) w/=3;
            if(w>0 && random.nextInt(sum+=w)<w) result=m;
        }
        return result;
    }
    private boolean clear(Vec3 at, Player p) {
        Vec3 end=p.getEyePosition();
        // Check the small rectangle of chunks touched by this ray without requesting tickets.
        if (level() instanceof ServerLevel world) {
            for(int x=Mth.floor(Math.min(at.x,end.x))>>4;x<=Mth.floor(Math.max(at.x,end.x))>>4;x++)
                for(int z=Mth.floor(Math.min(at.z,end.z))>>4;z<=Mth.floor(Math.max(at.z,end.z))>>4;z++)
                    if(world.getChunkSource().getChunkNow(x,z)==null) return false;
        }
        return level().clip(new ClipContext(at.add(0,1,0),end,ClipContext.Block.COLLIDER,ClipContext.Fluid.NONE,this)).getType()==HitResult.Type.MISS;
    }
    private void pull(List<ServerPlayer> players) {
        var mark=mark();
        for(var p:players) {
            var v=mark.subtract(p.position()); double d=v.horizontalDistance();
            if(d>1 && d<7.8 && Math.abs(v.y)<3 && clear(mark,p)) { p.push(v.x/d*.19,0,v.z/d*.19); p.hurtMarked=true; }
        }
    }
    private void impact(ServerLevel world,HeraldMove m,List<ServerPlayer> players,int pulse) {
        boolean heavy=m==HeraldMove.BREACH || m==HeraldMove.GRAVITY
                || m==HeraldMove.STORM || m==HeraldMove.ECLIPSE;
        cue(heavy?HeraldCue.COLLAPSE:HeraldCue.SHEAR,1.45F,.89F+random.nextFloat()*.16F);
        for(var zone:m.zones(origin(),mark(),angle(),pulse)) {
            Vec3 c=zone.center();
            if(!world.hasChunkAt(BlockPos.containing(c))) continue;
            world.sendParticles(CrimsonDimension.scarletDust(1.15F),c.x,c.y+.42,c.z,18,.65,.24,.65,.05);
            for(var p:players) {
                double y=p.getY()-c.y;
                if(y < -2.25 || y > (m==HeraldMove.BREACH?4:2.65) || !zone.contains(p.position()) || !clear(c,p)) continue;
                if(p.hurt(damageSources().mobAttack(this),m.damage+phase()-1)) {
                    Vec3 v=p.position().subtract(c);
                    p.knockback(heavy?.60:.42,-v.x,-v.z);
                }
            }
        }
    }
    @Override public boolean hurt(DamageSource source,float amount) {
        if(!intro && source.getEntity()!=null) return false;
        return super.hurt(source,amount);
    }
    @Override public void die(DamageSource source) {
        super.die(source);
        if(!level().isClientSide && isDeadOrDying() && move()!=HeraldMove.DEATH) {
            bar.removeAllPlayers(); start(HeraldMove.DEATH,position()); cue(HeraldCue.COLLAPSE,1.7F,.68F);
        }
    }
    @Override protected void tickDeath() {
        ++deathTime;
        if(level() instanceof ServerLevel world) {
            entityData.set(AGE,(int)deathTime);
            if(deathTime==35) world.sendParticles(ParticleTypes.REVERSE_PORTAL,getX(),getY()+2,getZ(),60,1.1,1.3,1.1,.14);
            if(deathTime>=HeraldMove.DEATH.duration) { world.broadcastEntityEvent(this,(byte)60); remove(RemovalReason.KILLED); }
        }
    }
    @Override public void addAdditionalSaveData(CompoundTag tag) {
        super.addAdditionalSaveData(tag);
        if(anchor!=null) tag.putLong("HeraldAnchor",anchor.asLong());
        tag.putBoolean("HeraldIntro",intro); tag.putBoolean("HeraldEclipse",eclipse); tag.putInt("HeraldPhase",phase());
    }
    @Override public void readAdditionalSaveData(CompoundTag tag) {
        super.readAdditionalSaveData(tag);
        if(tag.contains("HeraldAnchor")) setAnchor(BlockPos.of(tag.getLong("HeraldAnchor")));
        intro=tag.getBoolean("HeraldIntro"); eclipse=tag.getBoolean("HeraldEclipse"); recovery=32;
        entityData.set(PHASE,Mth.clamp(tag.getInt("HeraldPhase"),1,3));
        if(!level().isClientSide && getHealth()<=0) start(HeraldMove.DEATH,position());
    }
}

## Source: HeraldModel.java

### java/com/example/riftlord/herald/client/HeraldModel.java (7173 bytes)

package com.example.riftlord.herald.client;

import com.example.riftlord.herald.*;
import net.minecraft.client.model.HierarchicalModel;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.client.model.geom.PartPose;
import net.minecraft.client.model.geom.builders.*;
import net.minecraft.util.Mth;

/** Native articulated mesh: layered plate, hollow crown, segmented mantle and independent orbiting shards. */
final class HeraldModel extends HierarchicalModel<RiftHerald> {
    private final ModelPart root, body, mask, shoulders, left, right, lclaw, rclaw, halo, core;
    private final ModelPart[] blades = new ModelPart[6], mantle = new ModelPart[8];
    HeraldModel(ModelPart root) {
        this.root=root; body=root.getChild("body"); mask=body.getChild("mask"); shoulders=body.getChild("shoulders");
        left=shoulders.getChild("left"); right=shoulders.getChild("right"); lclaw=left.getChild("claw"); rclaw=right.getChild("claw");
        halo=body.getChild("halo"); core=body.getChild("core");
        for(int i=0;i<6;i++) blades[i]=halo.getChild("blade"+i);
        for(int i=0;i<8;i++) mantle[i]=body.getChild("mantle"+i);
    }
    @Override public ModelPart root() { return root; }
    private static PartDefinition part(PartDefinition p,String n,float x,float y,float z,float rx,float ry,float rz,CubeListBuilder c) {
        return p.addOrReplaceChild(n,c,PartPose.offsetAndRotation(x,y,z,rx,ry,rz));
    }
    private static CubeListBuilder box(int material,float x,float y,float z,float w,float h,float d) {
        return CubeListBuilder.create().texOffs(material%4*64,material/4*64).addBox(x,y,z,w,h,d);
    }
    static LayerDefinition layer() {
        MeshDefinition mesh=new MeshDefinition();
        var body=part(mesh.getRoot(),"body",0,-12,0,0,0,0,box(1,-8,-16,-5,16,21,10));
        part(body,"keel",0,7,0,0,0,.22F,box(6,-5,-5,-3.5F,10,18,7));
        for(int i=0;i<6;i++) {
            int side=i<3?-1:1,k=i%3;
            part(body,"rib"+i,side*(7-k*.9F),-11+k*4,-5,.05F,side*.27F,side*(.29F+k*.19F),box(4,-4,-2,-1.5F,8,3,5));
        }
        var core=part(body,"core",0,-7,-8,0,0,.785F,box(13,-3,-3,-1,6,6,2));
        part(core,"rim",0,0,1,0,0,0,box(5,-4,-4,0,8,8,2));
        var mask=part(body,"mask",0,-21,-1,0,0,0,box(2,-5,-5,-5,10,10,10));
        for(int i:new int[]{-1,1}) {
            part(mask,"cheek"+i,i*4,1,-4,-.25F,i*.25F,i*.28F,box(1,-2,-2,-2,4,7,4));
            part(mask,"eye"+i,i*2.6F,-1.9F,-5.3F,0,0,i*-.28F,box(12,-2,-.55F,-.4F,4,1.1F,1));
            var horn=part(mask,"horn"+i,i*5,-3,1,-.24F,i*.15F,i*.38F,box(5,-2,-9,-2,4,11,4));
            part(horn,"tip",0,-8,0,-.18F,0,i*-.25F,box(14,-.9F,-6,-1,2,7,2));
        }
        part(mask,"crest",0,-5,-2,-.24F,0,0,box(6,-1.5F,-7,-1,3,8,3));
        var shoulders=part(body,"shoulders",0,-12,0,0,0,0,CubeListBuilder.create());
        for(int s:new int[]{-1,1}) {
            var arm=part(shoulders,s==1?"left":"right",s*10,0,0,.05F,0,s*-.22F,box(3,-3,0,-3,6,13,6));
            for(int i=0;i<3;i++) part(arm,"plate"+i,s*(1+i*1.8F),i*2-2,0,.10F,0,s*.48F,box(i==0?5:4,-4,-3,-5+i*.5F,8,7,10-i));
            var claw=part(arm,"claw",s*1.5F,15,-1,-.25F,0,0,box(2,-4,0,-3,8,8,6));
            for(int j=0;j<3;j++) {
                var finger=part(claw,"talon"+j,3*(j-1),6,-1,(j-1)*.19F,0,(j-1)*.19F,box(5,-1,0,-1,2,7,3));
                part(finger,"tip",0,5,-.4F,-.55F,0,0,box(14,-.7F,0,-.9F,1.5F,4,2));
            }
        }
        for(int i=0;i<8;i++) {
            double a=i*Math.PI/4; float len=20+i%3*3;
            var cloth=part(body,"mantle"+i,(float)Math.sin(a)*6,0,(float)Math.cos(a)*4,.19F,(float)a,0,box(i%2==0?7:8,-3,0,-.5F,6,len,2));
            part(cloth,"tatter",i%3-1,len-2,0,.19F,0,.16F,box(8,-1.5F,0,0,3,7-i%3,1));
        }
        var halo=part(body,"halo",0,-22,6,.24F,0,0,CubeListBuilder.create());
        for(int i=0;i<6;i++) {
            float a=i*Mth.TWO_PI/6;
            var blade=part(halo,"blade"+i,-Mth.sin(a)*19,Mth.cos(a)*19,0,0,0,a,box(i%2==0?5:4,-7,-1,-2,14,4,4));
            part(blade,"vein",0,0,-2,0,0,0,box(15,-5,0,-.35F,10,1,1));
            part(blade,"splinter",6,0,0,0,.29F,.44F,box(2,-1,-1,-1.5F,7,2,3));
        }
        return LayerDefinition.create(mesh,256,256);
    }
    @Override public void setupAnim(RiftHerald e,float limb,float stride,float time,float headYaw,float headPitch) {
        root.getAllParts().forEach(ModelPart::resetPose);
        float a=e.moveAge(time-e.tickCount), t=time*.09F, pulse=0;
        HeraldMove m=e.move();
        for(int i=0;i<m.pulses();i++) pulse=Math.max(pulse,Math.max(0,1-Math.abs(a-m.hit(i))/9));
        float recoil=e.hurtTime==0?0:e.hurtTime*.075F;
        body.y+=Mth.sin(t)*1.15F-Math.abs(Mth.sin(limb*.64F))*stride*2;
        body.zRot=Mth.sin(limb*.64F)*stride*.10F+recoil*.18F;
        body.xRot=-recoil*.43F;
        mask.yRot=Mth.clamp(headYaw,-45,45)*.012F; mask.xRot=headPitch*.009F-recoil*.22F;
        left.xRot+=Mth.sin(limb*.64F)*stride*.5F; right.xRot-=Mth.sin(limb*.64F)*stride*.5F;
        halo.zRot+=t*(.18F+e.phase()*.13F); halo.yRot=Mth.sin(t*.38F)*.28F;
        core.zRot+=Mth.sin(t*1.9F)*.15F;
        for(int i=0;i<mantle.length;i++) mantle[i].xRot+=Mth.sin(t*1.6F+i)*(.10F+stride*.21F)+pulse*.22F;
        for(int i=0;i<6;i++) { blades[i].z+=Mth.sin(t*1.5F+i)*1.5F; blades[i].yRot+=Mth.sin(t+i)*.22F; }
        float charge=m.pulses()==0?0:Mth.clamp(a/16,0,1)*Mth.clamp((m.duration-a)/12,0,1);
        switch(m) {
            case ARRIVAL -> { float p=(float)Mth.smoothstep(Mth.clamp((a-12)/63,0,1)); body.y+=36*(1-p); body.xRot+=.58F*(1-p); left.xRot=-p*.95F; right.xRot=-p*.95F; halo.zRot+=a*.08F; }
            case SHIFT -> { float p=Mth.sin(Mth.PI*Mth.clamp(a/46,0,1)); left.zRot-=p*.95F; right.zRot+=p*.95F; halo.zRot+=a*.13F; body.y-=p*6; }
            case CLEAVE -> { shoulders.yRot=-charge*.85F+pulse*1.95F; right.xRot=-charge*.85F-pulse*.5F; right.zRot+=charge*.45F; }
            case CROSS -> { float s=a<29?1:-1; shoulders.yRot=s*(-charge*.58F+pulse*1.48F); left.xRot=-charge*(s>0?1.3F:.35F); right.xRot=-charge*(s<0?1.3F:.35F); }
            case LANCE -> { left.xRot=-charge*1.6F; right.xRot=-charge*1.55F; lclaw.xRot=pulse*.45F; rclaw.xRot=pulse*.45F; core.zRot+=a*.12F; }
            case BREACH -> { right.xRot=-charge*2.25F+pulse*1.8F; left.zRot-=charge*.62F; body.xRot+=pulse*.36F; }
            case GRAVITY -> { left.xRot=-charge*1.45F; right.xRot=-charge*1.45F; left.zRot-=charge*.55F-pulse*.9F; right.zRot+=charge*.55F-pulse*.9F; halo.zRot-=a*.14F; }
            case STORM -> { shoulders.yRot+=a*.08F; left.zRot-=charge*1.03F; right.zRot+=charge*1.03F; halo.yRot+=charge*1.3F; }
            case ECHO -> { shoulders.yRot+=Mth.sin(a*.12F)*.34F; left.zRot-=charge*.9F; right.zRot+=charge*.9F; halo.zRot-=a*.19F; halo.yRot+=charge*1.45F; body.y-=charge*3.5F; }
            case ECLIPSE -> { left.xRot=-charge*2.1F; right.xRot=-charge*2.1F; halo.zRot+=a*.21F; body.y-=charge*7; }
            case DEATH -> { float p=Mth.clamp(a/58,0,1); body.y+=p*p*30; body.zRot+=p*.48F; halo.zRot+=a*.18F; for(var shard:blades) { shard.xScale=1-p; shard.yScale=1-p; } }
            default -> { }
        }
    }
}

## Source: HeraldRenderer.java

### java/com/example/riftlord/herald/client/HeraldRenderer.java (6967 bytes)

package com.example.riftlord.herald.client;

import com.example.riftlord.herald.*;
import com.mojang.blaze3d.vertex.*;
import net.minecraft.client.model.geom.ModelLayerLocation;
import net.minecraft.client.model.geom.builders.LayerDefinition;
import net.minecraft.client.renderer.*;
import net.minecraft.client.renderer.culling.Frustum;
import net.minecraft.client.renderer.entity.*;
import net.minecraft.client.renderer.entity.layers.RenderLayer;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;
import net.minecraft.world.phys.Vec3;

public final class HeraldRenderer extends MobRenderer<RiftHerald,HeraldModel> {
    public static final ModelLayerLocation LAYER=new ModelLayerLocation(id("rift_herald"),"main");
    private static final ResourceLocation SKIN=id("textures/entity/herald/armor.png"), EMISSIVE=id("textures/entity/herald/emissive.png");
    private static ResourceLocation id(String path) { return ResourceLocation.fromNamespaceAndPath("riftlord",path); }
    public static LayerDefinition layer() { return HeraldModel.layer(); }
    public HeraldRenderer(EntityRendererProvider.Context ctx) {
        super(ctx,new HeraldModel(ctx.bakeLayer(LAYER)),.97F);
        addLayer(new RenderLayer<RiftHerald,HeraldModel>(this) {
            @Override public void render(PoseStack p,MultiBufferSource b,int l,RiftHerald e,float limb,float stride,float partial,float age,float yaw,float pitch) {
                if(!e.isInvisible()) getParentModel().renderToBuffer(p,b.getBuffer(RenderType.eyes(EMISSIVE)),LightTexture.FULL_BRIGHT,OverlayTexture.NO_OVERLAY,-1);
            }
        });
    }
    @Override public ResourceLocation getTextureLocation(RiftHerald entity) { return SKIN; }
    @Override public boolean shouldRender(RiftHerald e,Frustum f,double x,double y,double z) {
        return super.shouldRender(e,f,x,y,z) || (e.move()!=HeraldMove.IDLE && f.isVisible(e.getBoundingBox().inflate(32,8,32)));
    }
    @Override protected float getFlipDegrees(RiftHerald e) { return 0; }
    @Override public void render(RiftHerald e,float yaw,float partial,PoseStack p,MultiBufferSource buffers,int light) {
        super.render(e,yaw,partial,p,buffers,light);
        HeraldMove m=e.move();
        if(m==HeraldMove.IDLE || e.isInvisible()) return;
        float age=e.moveAge(partial);
        p.pushPose();
        Vec3 here=new Vec3(Mth.lerp(partial,e.xOld,e.getX()),Mth.lerp(partial,e.yOld,e.getY()),Mth.lerp(partial,e.zOld,e.getZ()));
        Vec3 o=e.origin().subtract(here);
        var line=buffers.getBuffer(RenderType.lines()); var pose=p.last();
        if(m.pulses()==0) {
            double u=Mth.clamp(age/m.duration,0,1);
            double r=m==HeraldMove.DEATH?1+7*u:3.4-1.8*u;
            arc(line,pose,o.add(0,.13,0),r,0,Math.PI*2,52,0xffff2348);
            arc(line,pose,o.add(0,.23,0),r*.84,0,Math.PI*2,36,0xff8b142b);
            tear(line,pose,o,r,4+3*Math.sin(u*Math.PI),age*.045,0xffff3552);
        } else {
            int active=0;
            while(active+1<m.pulses() && age>m.hit(active)+4) active++;
            if(age<=m.hit(active)+7) {
                boolean burst=age>=m.hit(active);
                int c=burst?0xffffe1b2:0xffff2646;
                for(var zone:m.zones(e.origin(),e.mark(),e.angle(),active)) {
                    Vec3 v=zone.center().subtract(here).add(0,.14,0);
                    boundary(line,pose,v,zone,c);
                    double charge=1-Mth.clamp((m.hit(active)-age)/28,0,1);
                    if(m==HeraldMove.BREACH || m==HeraldMove.GRAVITY) {
                        tear(line,pose,v,zone.outer()*.59,1.3+charge*3.5,age*.07,c);
                        if(m==HeraldMove.GRAVITY) arc(line,pose,v,7.8,0,Math.PI*2,48,0xff85172e);
                    }
                    if(m==HeraldMove.LANCE && burst) {
                        Vec3 end=v.add(Math.cos(zone.angle())*zone.outer(),0,Math.sin(zone.angle())*zone.outer());
                        for(int i=0;i<4;i++) seg(line,pose,v.add(0,.35*i+.15,0),end.add(0,.22*i+.15,0),c);
                    }
                    if(m==HeraldMove.ECHO) {
                        double radius=zone.inner()+(zone.outer()-zone.inner())*(burst?1:charge);
                        arc(line,pose,v,radius,0,Math.PI*2,56,burst?c:0xffa51b3d);
                        tear(line,pose,v,radius*.48,2.1+charge*2.7,age*.085,burst?c:0xffd12b4b);
                    }
                    if(m==HeraldMove.STORM || m==HeraldMove.ECLIPSE) {
                        double radius=zone.inner()+(zone.outer()-zone.inner())*(burst?1:charge);
                        arc(line,pose,v,radius,zone.angle()-zone.arc(),zone.angle()+zone.arc(),44,burst?c:0xffaa1a37);
                    }
                }
            }
        }
        p.popPose();
    }
    private static void boundary(VertexConsumer b,PoseStack.Pose p,Vec3 o,HeraldMove.Zone z,int c) {
        double a=z.angle(), from=a-z.arc(), to=a+z.arc();
        if(z.width()>0) {
            Vec3 dir=new Vec3(Math.cos(a),0,Math.sin(a)), side=new Vec3(-dir.z,0,dir.x).scale(z.width());
            Vec3 end=o.add(dir.scale(z.outer()));
            seg(b,p,o.add(side),end.add(side),c);seg(b,p,o.subtract(side),end.subtract(side),c);
            seg(b,p,o.add(side),o.subtract(side),c);seg(b,p,end.add(side),end.subtract(side),c);
            return;
        }
        arc(b,p,o,z.outer(),from,to,48,c);
        if(z.inner()>0) arc(b,p,o,z.inner(),from,to,32,z.arc()>=Math.PI?0xffffa357:c);
        if(z.arc()<Math.PI) {
            seg(b,p,rad(o,z.inner(),from),rad(o,z.outer(),from),c);
            seg(b,p,rad(o,z.inner(),to),rad(o,z.outer(),to),c);
        }
    }
    private static void tear(VertexConsumer b,PoseStack.Pose p,Vec3 o,double radius,double height,double yaw,int color) {
        Vec3 base=o.add(0,height*.08,0), top=o.add(0,height,0);
        for(int i=0;i<4;i++) {
            double a=yaw+i*Math.PI/2;
            Vec3 joint=rad(o.add(0,height*(.39+i*.07),0),radius*(i%2==0?.85:.52),a);
            seg(b,p,base,joint,color);seg(b,p,joint,top,color);
            seg(b,p,joint,rad(o.add(0,height*.71,0),radius*.32,a+.75),0xffa41b3d);
        }
    }
    private static Vec3 rad(Vec3 o,double r,double a) { return o.add(Math.cos(a)*r,0,Math.sin(a)*r); }
    private static void arc(VertexConsumer b,PoseStack.Pose p,Vec3 o,double r,double a,double end,int steps,int c) {
        Vec3 last=rad(o,r,a);
        for(int i=1;i<=steps;i++) { Vec3 next=rad(o,r,a+(end-a)*i/steps); seg(b,p,last,next,c);last=next; }
    }
    private static void seg(VertexConsumer v,PoseStack.Pose p,Vec3 a,Vec3 b,int c) {
        Vec3 n=b.subtract(a).normalize();
        v.addVertex(p.pose(),(float)a.x,(float)a.y,(float)a.z).setColor(c).setNormal(p,(float)n.x,(float)n.y,(float)n.z);
        v.addVertex(p.pose(),(float)b.x,(float)b.y,(float)b.z).setColor(c).setNormal(p,(float)n.x,(float)n.y,(float)n.z);
    }
}

## Source: HeraldMove.java

### java/com/example/riftlord/herald/HeraldMove.java (2599 bytes)

package com.example.riftlord.herald;

import java.util.List;
import net.minecraft.world.phys.Vec3;

public enum HeraldMove {
    IDLE(0,0,0), ARRIVAL(96,0,0), SHIFT(46,0,0),
    CLEAVE(42,58,11,20), CROSS(56,88,9,18,39), LANCE(54,90,13,31),
    BREACH(80,134,11,25,44,63), GRAVITY(80,165,15,57),
    STORM(94,173,12,28,51,74), ECHO(82,196,8,24,42,60), ECLIPSE(114,0,20,78), DEATH(58,0,0);

    public final int duration, cooldown;
    public final float damage;
    private final int[] hits;
    private static final HeraldMove[] VALUES = values();
    HeraldMove(int duration, int cooldown, float damage, int... hits) {
        this.duration = duration; this.cooldown = cooldown; this.damage = damage; this.hits = hits;
    }
    public static HeraldMove byId(int id) { return id >= 0 && id < VALUES.length ? VALUES[id] : IDLE; }
    public int pulses() { return hits.length; }
    public int hit(int pulse) { return hits[pulse]; }

    public List<Zone> zones(Vec3 o, Vec3 mark, double a, int pulse) {
        return switch (this) {
            case CLEAVE -> List.of(new Zone(o,a,0,6.2,1.04,0));
            case CROSS -> List.of(new Zone(o,a+(pulse==0?-.58:.72),0,7,.89,0));
            case LANCE -> List.of(new Zone(o,a,0,27,0,1.35));
            case BREACH -> {
                double d = pulse == 0 ? 0 : pulse == 1 ? 4.3 : -4.3;
                yield List.of(new Zone(mark.add(-Math.sin(a)*d,0,Math.cos(a)*d),0,0,2.65,Math.PI,0));
            }
            case GRAVITY -> List.of(new Zone(mark,0,0,4.65,Math.PI,0));
            case STORM -> List.of(new Zone(o,a+pulse*Math.PI/3,1.9,12.5,.65,0),
                    new Zone(o,a+Math.PI+pulse*Math.PI/3,1.9,12.5,.65,0));
            case ECHO -> {
                double radius = 5.2 + pulse * 4.0;
                yield List.of(new Zone(o,0,radius-1.15,radius,Math.PI,0));
            }
            case ECLIPSE -> List.of(new Zone(o,0,3.1,14,Math.PI,0));
            default -> List.of();
        };
    }

    public record Zone(Vec3 center,double angle,double inner,double outer,double arc,double width) {
        public boolean contains(Vec3 p) {
            double x=p.x-center.x,z=p.z-center.z;
            if (width>0) {
                double along=x*Math.cos(angle)+z*Math.sin(angle);
                return along>=inner && along<=outer && Math.abs(-x*Math.sin(angle)+z*Math.cos(angle))<=width;
            }
            double d=x*x+z*z;
            return d>=inner*inner && d<=outer*outer && (arc>=Math.PI || d<1e-8 ||
                    Math.abs(Math.IEEEremainder(Math.atan2(z,x)-angle,2*Math.PI))<=arc);
        }
    }
}

## Source: RiftMonster.java

### java/com/example/riftlord/RiftMonster.java (3379 bytes)

package com.example.riftlord;

import net.minecraft.core.particles.DustParticleOptions;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.syncher.*;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.monster.Monster;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.Vec3;
import org.joml.Vector3f;

/** Общее для существ разлома: выход из щели, замахи, красные зоны и распад при смерти. */
abstract class RiftMonster extends Monster {
    static final int EMERGE = 35;
    private static final EntityDataAccessor<Boolean> WINDUP =
            SynchedEntityData.defineId(RiftMonster.class, EntityDataSerializers.BOOLEAN);
    private static final DustParticleOptions DANGER = new DustParticleOptions(new Vector3f(1f, 0.05f, 0.08f), 1.5f);

    RiftMonster(EntityType<? extends Monster> type, Level level) { super(type, level); }

    @Override
    protected void defineSynchedData(SynchedEntityData.Builder builder) {
        super.defineSynchedData(builder);
        builder.define(WINDUP, false);
    }

    boolean windingUp() { return entityData.get(WINDUP); }
    void setWindup(boolean value) { entityData.set(WINDUP, value); }
    boolean emerging() { return tickCount < EMERGE; }

    @Override
    protected boolean isImmobile() { return super.isImmobile() || emerging() || windingUp(); }

    @Override
    public boolean hurt(DamageSource source, float amount) {
        if (emerging() && !source.is(net.minecraft.tags.DamageTypeTags.BYPASSES_INVULNERABILITY)) return false;
        return super.hurt(source, amount);
    }

    @Override
    public void tick() {
        super.tick();
        if (tickCount == 1 && level() instanceof ServerLevel server)
            RiftSounds.play(server, blockPosition(), RiftSounds.RIFT_OPEN, SoundSource.HOSTILE, 0.32F, 1.18F);
    }

    void dangerCircle(ServerLevel level, Vec3 c, double radius) {
        int points = (int) (radius * 10);
        for (int i = 0; i < points; i++) {
            double a = i * Math.PI * 2 / points;
            level.sendParticles(DANGER, c.x + Math.cos(a) * radius, c.y + 0.1, c.z + Math.sin(a) * radius, 1, 0, 0, 0, 0);
        }
    }

    void dangerLine(ServerLevel level, Vec3 from, Vec3 to) {
        Vec3 d = new Vec3(to.x - from.x, 0, to.z - from.z);
        for (double s = 0; s < d.length(); s += 0.4) {
            Vec3 p = from.add(d.normalize().scale(s));
            level.sendParticles(DANGER, p.x, from.y + 0.1, p.z, 1, 0.1, 0, 0.1, 0);
        }
    }

    /** Тело рассыпается на светящиеся осколки. */
    @Override
    protected void tickDeath() {
        if (++deathTime >= 8 && level() instanceof ServerLevel server && !isRemoved()) {
            server.sendParticles(DANGER, getX(), getY(0.5), getZ(), 60, 0.5, 0.8, 0.5, 0);
            server.sendParticles(ParticleTypes.END_ROD, getX(), getY(0.5), getZ(), 30, 0.2, 0.4, 0.2, 0.18);
            RiftSounds.play(server, blockPosition(), RiftSounds.RIFT_CLOSE, SoundSource.HOSTILE, 0.82F, 1.08F);
            remove(RemovalReason.KILLED);
        }
    }
}

## Source: RiftWolf.java

### java/com/example/riftlord/RiftWolf.java (10942 bytes)

package com.example.riftlord;

import net.minecraft.core.BlockPos;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.AgeableMob;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.ai.attributes.AttributeSupplier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.ai.goal.FloatGoal;
import net.minecraft.world.entity.ai.goal.LookAtPlayerGoal;
import net.minecraft.world.entity.ai.goal.RandomLookAroundGoal;
import net.minecraft.world.entity.ai.goal.WaterAvoidingRandomStrollGoal;
import net.minecraft.world.entity.TamableAnimal;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.Vec3;

final class RiftWolf extends TamableAnimal {
    private static final EntityDataAccessor<Integer> RUNE_JUMP_TICKS =
            SynchedEntityData.defineId(RiftWolf.class, EntityDataSerializers.INT);
    private static final EntityDataAccessor<Integer> RECALL_TICKS =
            SynchedEntityData.defineId(RiftWolf.class, EntityDataSerializers.INT);

    private int jumpsUsed;
    private int lastJumpEffectTick = -100;
    private int jumpResetDelay;

    RiftWolf(EntityType<? extends TamableAnimal> type, Level level) {
        super(type, level);
    }

    static AttributeSupplier.Builder createAttributes() {
        return Mob.createMobAttributes()
                .add(Attributes.MAX_HEALTH, 110.0)
                .add(Attributes.MOVEMENT_SPEED, 0.37)
                .add(Attributes.ARMOR, 16.0)
                .add(Attributes.ATTACK_DAMAGE, 12.0)
                .add(Attributes.FOLLOW_RANGE, 44.0)
                .add(Attributes.KNOCKBACK_RESISTANCE, 0.70)
                .add(Attributes.SCALE, 2.0);
    }

    @Override
    protected void defineSynchedData(SynchedEntityData.Builder builder) {
        super.defineSynchedData(builder);
        builder.define(RUNE_JUMP_TICKS, 0);
        builder.define(RECALL_TICKS, 0);
    }

    int getRuneJumpTicks() {
        return entityData.get(RUNE_JUMP_TICKS);
    }

    int getRecallTicks() {
        return entityData.get(RECALL_TICKS);
    }

    boolean isRecalling() {
        return getRecallTicks() > 0;
    }

    void beginRecall() {
        if (!level().isClientSide && !isRecalling()) {
            entityData.set(RECALL_TICKS, 1);
            setOrderedToSit(false);
            ejectPassengers();
            setTarget(null);
            level().playSound(null, blockPosition(), SoundEvents.WITHER_AMBIENT,
                    SoundSource.HOSTILE, 0.62F, 1.42F);
        }
    }

    @Override
    protected void registerGoals() {
        goalSelector.addGoal(0, new FloatGoal(this));
        goalSelector.addGoal(2, new WaterAvoidingRandomStrollGoal(this, 0.92));
        goalSelector.addGoal(3, new LookAtPlayerGoal(this, Player.class, 16.0F));
        goalSelector.addGoal(4, new RandomLookAroundGoal(this));
    }

    @Override
    public InteractionResult mobInteract(Player player, InteractionHand hand) {
        if (isOwnedBy(player)) {
            if (player.isShiftKeyDown()) {
                if (!level().isClientSide) RiftWolfSummoning.beginRecall(this);
                return InteractionResult.sidedSuccess(level().isClientSide);
            }
            if (!isVehicle() && !isRecalling()) {
                if (!level().isClientSide) {
                    setOrderedToSit(false);
                    player.startRiding(this);
                }
                return InteractionResult.sidedSuccess(level().isClientSide);
            }
        }
        return super.mobInteract(player, hand);
    }

    @Override
    public LivingEntity getControllingPassenger() {
        return getFirstPassenger() instanceof Player player ? player : null;
    }

    @Override
    protected Vec3 getPassengerAttachmentPoint(
            net.minecraft.world.entity.Entity passenger,
            net.minecraft.world.entity.EntityDimensions dimensions,
            float scaleFactor) {
        return new Vec3(0.0, 1.35 * scaleFactor, 0.08);
    }

    @Override
    public void tick() {
        super.tick();
        if (level().isClientSide) {
            if (jumpResetDelay > 0) jumpResetDelay--;
            else if (onGround()) jumpsUsed = 0;
            return;
        }

        int runeTicks = entityData.get(RUNE_JUMP_TICKS);
        if (runeTicks > 0) entityData.set(RUNE_JUMP_TICKS, runeTicks - 1);

        int recallTicks = entityData.get(RECALL_TICKS);
        if (recallTicks > 0) {
            recallTicks++;
            entityData.set(RECALL_TICKS, recallTicks);

            // Gather, coil, then launch directly into the vertical tear.
            if (recallTicks == 7) {
                Vec3 forward = horizontalForward();
                setDeltaMovement(forward.scale(0.46).add(0.0, 0.66, 0.0));
                hasImpulse = true;
            }
            if (recallTicks >= 22) {
                RiftWolfSummoning.finishRecall(this);
                discard();
            }
            return;
        }

        if (jumpResetDelay > 0) jumpResetDelay--;
        if (onGround() && getDeltaMovement().y <= 0.08 && jumpResetDelay == 0) jumpsUsed = 0;
    }

    private Vec3 horizontalForward() {
        float radians = getYRot() * ((float) Math.PI / 180.0F);
        Vec3 forward = new Vec3(-Math.sin(radians), 0.0, Math.cos(radians));
        return forward.lengthSqr() < 1.0E-5 ? new Vec3(0.0, 0.0, 1.0) : forward.normalize();
    }

    /** Клиент наездника. Возвращает 0 — прыжка нет, 1 — обычный, 2 — двойной по руне. */
    int performRiderJump(Player rider) {
        if (!level().isClientSide || !isAlive() || isRecalling()
                || getControllingPassenger() != rider || !isOwnedBy(rider)) return 0;
        boolean grounded = jumpResetDelay == 0
                && (onGround() || !level().noCollision(this, getBoundingBox().move(0.0, -0.2, 0.0)));
        int kind;
        if (grounded) kind = 1;
        else if (jumpsUsed < 2) kind = 2;  // в воздухе, в том числе после схода с уступа
        else return 0;
        jumpsUsed = kind;
        jumpResetDelay = 5;
        Vec3 velocity = getDeltaMovement();
        Vec3 forward = horizontalForward();
        double boost = kind == 1 ? 0.10 : 0.18;
        setOnGround(false);
        setDeltaMovement(velocity.x + forward.x * boost, kind == 1 ? 0.88 : 1.05,
                velocity.z + forward.z * boost);
        hasImpulse = true;
        return kind;
    }

    /** Сервер: звук, руна и анимация. Физику уже посчитал клиент. */
    private void applyServerRiderImpulse(double vertical, double forwardBoost) {
        Vec3 velocity = getDeltaMovement();
        Vec3 forward = horizontalForward();
        setOnGround(false);
        setDeltaMovement(velocity.x + forward.x * forwardBoost, vertical,
                velocity.z + forward.z * forwardBoost);
        hasImpulse = true;
        hurtMarked = true;
        jumpResetDelay = 5;
    }

    static void handleJumpRequest(Player rider, int kind) {
        if (rider == null || !(rider.getVehicle() instanceof RiftWolf wolf)
                || !(wolf.level() instanceof ServerLevel server) || wolf.isRecalling()
                || wolf.getControllingPassenger() != rider || !wolf.isOwnedBy(rider)
                || wolf.tickCount == wolf.lastJumpEffectTick) return;
        boolean grounded = wolf.onGround()
                || !wolf.level().noCollision(wolf, wolf.getBoundingBox().move(0.0, -0.2, 0.0));
        double vertical = wolf.getDeltaMovement().y;
        if (kind == 1 && wolf.jumpsUsed == 0 && grounded && vertical < 0.18) {
            wolf.jumpsUsed = 1;
            wolf.applyServerRiderImpulse(0.88, 0.10);
            server.playSound(null, wolf.blockPosition(), SoundEvents.WOLF_STEP,
                    SoundSource.NEUTRAL, 0.9F, 0.72F);
        } else if (kind == 2 && wolf.jumpsUsed == 1 && !grounded && vertical > -0.62) {
            wolf.jumpsUsed = 2;
            wolf.applyServerRiderImpulse(1.05, 0.18);
            wolf.entityData.set(RUNE_JUMP_TICKS, 18);
            RiftWolfSummoning.spawnJumpRune(server, wolf.position(), wolf.getYRot());
            server.playSound(null, wolf.blockPosition(), SoundEvents.RESPAWN_ANCHOR_CHARGE,
                    SoundSource.NEUTRAL, 0.88F, 1.55F);
        }
        wolf.lastJumpEffectTick = wolf.tickCount;
    }

    /** Двойной прыжок поднимает выше безопасной высоты: ни волк, ни наездник урона не получают. */
    @Override
    public boolean causeFallDamage(float distance, float multiplier, DamageSource source) {
        return false;
    }

    @Override
    public void travel(Vec3 travelVector) {
        if (isRecalling()) {
            if (getRecallTicks() < 7) setDeltaMovement(Vec3.ZERO);
            super.travel(Vec3.ZERO);
            return;
        }

        if (isAlive() && isVehicle() && getControllingPassenger() instanceof Player rider) {
            setYRot(rider.getYRot());
            yRotO = getYRot();
            setXRot(rider.getXRot() * 0.18F);
            setRot(getYRot(), getXRot());
            yBodyRot = getYRot();
            yHeadRot = yBodyRot;

            float forward = rider.zza;
            float strafe = rider.xxa * 0.68F;
            if (forward < 0.0F) forward *= 0.28F;
            setSpeed((float) getAttributeValue(Attributes.MOVEMENT_SPEED));
            super.travel(new Vec3(strafe, travelVector.y, forward));
        } else {
            super.travel(travelVector);
        }

    }

    @Override
    public boolean isFood(ItemStack stack) { return false; }

    @Override
    public AgeableMob getBreedOffspring(ServerLevel level, AgeableMob partner) { return null; }

    @Override
    public void die(DamageSource source) {
        RiftWolfSummoning.releaseOwner(level(), getOwnerUUID());
        super.die(source);
    }

    @Override protected net.minecraft.sounds.SoundEvent getAmbientSound() { return SoundEvents.WOLF_GROWL; }
    @Override protected net.minecraft.sounds.SoundEvent getHurtSound(DamageSource source) { return SoundEvents.WOLF_HURT; }
    @Override protected net.minecraft.sounds.SoundEvent getDeathSound() { return SoundEvents.WOLF_DEATH; }
}

## Source: RiftMobClientModels.java

### java/com/example/riftlord/RiftMobClientModels.java (32945 bytes)

package com.example.riftlord;

import net.minecraft.client.model.EntityModel;
import net.minecraft.client.model.HierarchicalModel;
import net.minecraft.client.model.geom.*;
import net.minecraft.client.model.geom.builders.*;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.entity.*;
import net.minecraft.client.renderer.entity.layers.EyesLayer;
import net.minecraft.client.renderer.entity.layers.RenderLayer;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.LivingEntity;

/** Модели, свечение и анимации существ разлома. */
final class RiftMobClientModels {
    private RiftMobClientModels() {}

    private static ModelLayerLocation layer(String name) {
        return new ModelLayerLocation(ResourceLocation.fromNamespaceAndPath(RiftLord.ID, name), "main");
    }

    private static ResourceLocation texture(String name) {
        return ResourceLocation.fromNamespaceAndPath(RiftLord.ID, "textures/entity/" + name + ".png");
    }

    private static <T extends LivingEntity, M extends EntityModel<T>> RenderLayer<T, M> glow(
            RenderLayerParent<T, M> parent, String name) {
        RenderType type = RenderType.eyes(texture(name + "_glow"));
        return new EyesLayer<T, M>(parent) {
            @Override public RenderType renderType() { return type; }
        };
    }

    /** Моб вырастает из щели в пространстве. */
    private static void emerge(LivingEntity e, float partial, com.mojang.blaze3d.vertex.PoseStack pose,
                               net.minecraft.client.renderer.MultiBufferSource buffers) {
        float k = Math.min(1f, (e.tickCount + partial) / RiftMonster.EMERGE);
        if (k >= 1) return;
        float open = Mth.sin(k * Mth.PI), h = e.getBbHeight() * 1.2f, w = e.getBbWidth() * 0.9f * open;
        var vc = Fx.glow(buffers);
        var matrix = pose.last().pose();
        for (int i = 0; i < 4; i++) {
            double a = i * Math.PI / 4;
            var side = new net.minecraft.world.phys.Vec3(Math.cos(a) * w, 0, Math.sin(a) * w);
            var mid = new net.minecraft.world.phys.Vec3(0, h / 2, 0);
            var top = mid.add(0, h / 2 * open + 0.2, 0);
            var bottom = mid.add(0, -h / 2 * open - 0.2, 0);
            DomainRender.quad(vc, matrix, top, mid.add(side), bottom, mid.subtract(side), 150, 15, 90, 70);
        }
    }

    static class RiftModel<T extends LivingEntity> extends HierarchicalModel<T> {
        private final ModelPart root;
        RiftModel(ModelPart root) { this.root = root; }
        @Override public ModelPart root() { return root; }

        private ModelPart part(String name) { return getAnyDescendantWithName(name).orElse(null); }

        @Override
        public void setupAnim(T entity, float swing, float amount, float age, float yaw, float pitch) {
            root.getAllParts().forEach(ModelPart::resetPose);
            ModelPart head = part("head"), right = part("right_arm"), left = part("left_arm");
            ModelPart rightLeg = part("right_leg"), leftLeg = part("left_leg");
            ModelPart orbit = part("orbit"), cape = part("cape"), body = part("body");
            float breathe = Mth.sin(age * 0.08f);
            if (head != null) {
                head.yRot = yaw * Mth.DEG_TO_RAD;
                head.xRot = pitch * Mth.DEG_TO_RAD;
            }
            float step = Mth.cos(swing * 0.6f) * amount;
            if (right != null) {
                right.xRot = -step * 0.6f;
                right.zRot = 0.07f + breathe * 0.04f;
            }
            if (left != null) {
                left.xRot = step * 0.6f;
                left.zRot = right != null ? -right.zRot : -0.07f - breathe * 0.04f;
            }
            if (rightLeg != null) rightLeg.xRot = step;
            if (leftLeg != null) leftLeg.xRot = -step;
            if (orbit != null) { // маг парит, осколки вращаются
                root.getAllParts().forEach(p -> { if (p != root) p.y += breathe * 0.12f; });
                orbit.yRot = age * 0.05f;
                if (right != null) right.xRot = -0.5f + breathe * 0.15f;
                if (left != null) left.xRot = -0.5f - breathe * 0.15f;
            }
            if (cape != null) cape.xRot = 0.12f + amount * 0.8f + breathe * 0.05f;
            if (entity instanceof RiftMonster mob && mob.windingUp()) { // телеграф: оружие поднято и дрожит
                if (right != null) right.xRot = -2.6f + Mth.sin(age * 1.7f) * 0.08f;
                if (left != null) left.xRot = -2.2f - Mth.sin(age * 1.7f) * 0.08f;
            }
            if (attackTime > 0) { // тяжёлый замах сверху вниз
                float hit = Mth.sin(Mth.sqrt(attackTime) * Mth.PI);
                if (right != null) right.xRot = -2.4f * hit;
                if (left != null) left.xRot = -0.9f * hit;
                if (body != null) body.yRot = 0.25f * hit;
            }
        }
    }

    static final class MageModel extends RiftModel<RiftMobs.RiftMage> {
        static final ModelLayerLocation LAYER = layer("rift_mage");
        MageModel(ModelPart root) { super(root); }
        static LayerDefinition createBodyLayer() {
            MeshDefinition mesh = new MeshDefinition();
            PartDefinition r = mesh.getRoot();
            r.addOrReplaceChild("body", CubeListBuilder.create()
                    .texOffs(68, 0).addBox(-4f, 1f, -2f, 8f, 11f, 4f)
                    .texOffs(44, 29).addBox(-5f, 0f, -3f, 10f, 3f, 6f)
                    .texOffs(0, 17).addBox(-5f, 11f, -3f, 10f, 6f, 6f)
                    .texOffs(32, 17).addBox(-6f, 17f, -4f, 12f, 4f, 8f),
                    PartPose.offset(0f, 0f, 0f));
            r.addOrReplaceChild("head", CubeListBuilder.create()
                    .texOffs(36, 0).addBox(-4f, -8f, -4f, 8f, 8f, 8f)
                    .texOffs(72, 17).addBox(-5f, -10f, -4f, 10f, 2f, 9f)
                    .texOffs(0, 0).addBox(-5f, -8f, -3f, 1f, 9f, 8f)
                    .texOffs(18, 0).addBox(4f, -8f, -3f, 1f, 9f, 8f)
                    .texOffs(92, 29).addBox(-2f, -12f, 0f, 4f, 2f, 5f),
                    PartPose.offset(0f, 0f, 0f));
            r.addOrReplaceChild("right_arm", CubeListBuilder.create()
                    .texOffs(92, 0).addBox(-3f, -2f, -2f, 3f, 9f, 4f)
                    .texOffs(0, 29).addBox(-4f, 6f, -3f, 5f, 5f, 6f)
                    .texOffs(8, 40).addBox(-2f, 11f, -1f, 2f, 3f, 2f),
                    PartPose.offset(-6f, 2f, 0f));
            r.addOrReplaceChild("left_arm", CubeListBuilder.create()
                    .texOffs(106, 0).addBox(0f, -2f, -2f, 3f, 9f, 4f)
                    .texOffs(22, 29).addBox(-1f, 6f, -3f, 5f, 5f, 6f)
                    .texOffs(16, 40).addBox(0f, 11f, -1f, 2f, 3f, 2f),
                    PartPose.offset(6f, 2f, 0f));
            r.addOrReplaceChild("orbit", CubeListBuilder.create()
                    .texOffs(76, 29).addBox(-13f, -7f, -1f, 2f, 7f, 2f)
                    .texOffs(84, 29).addBox(11f, -5f, -1f, 2f, 7f, 2f)
                    .texOffs(110, 29).addBox(-1f, -17f, 3f, 2f, 5f, 2f)
                    .texOffs(118, 29).addBox(-10f, 9f, 4f, 2f, 4f, 2f)
                    .texOffs(0, 40).addBox(8f, 10f, 4f, 2f, 4f, 2f),
                    PartPose.offset(0f, 0f, 0f));
            return LayerDefinition.create(mesh, 128, 128);
        }
    }

    static final class MageRenderer extends MobRenderer<RiftMobs.RiftMage, MageModel> {
        MageRenderer(EntityRendererProvider.Context c) {
            super(c, new MageModel(c.bakeLayer(MageModel.LAYER)), 0.42f);
            addLayer(glow(this, "rift_mage"));
        }
        @Override public void render(RiftMobs.RiftMage e, float yaw, float partial, com.mojang.blaze3d.vertex.PoseStack pose,
                                     net.minecraft.client.renderer.MultiBufferSource buffers, int light) {
            emerge(e, partial, pose, buffers);
            super.render(e, yaw, partial, pose, buffers, light);
        }
        @Override protected void scale(RiftMobs.RiftMage e, com.mojang.blaze3d.vertex.PoseStack pose, float partial) {
            float k = Mth.clamp((e.tickCount + partial - 10) / (RiftMonster.EMERGE - 10f), 0.02f, 1f);
            pose.scale(k, k, k);
        }
        @Override public ResourceLocation getTextureLocation(RiftMobs.RiftMage e) { return texture("rift_mage"); }
    }

    static final class ExecutionerModel extends RiftModel<RiftMobs.RiftExecutioner> {
        static final ModelLayerLocation LAYER = layer("rift_executioner");
        ExecutionerModel(ModelPart root) { super(root); }
        static LayerDefinition createBodyLayer() {
            MeshDefinition mesh = new MeshDefinition();
            PartDefinition r = mesh.getRoot();
            r.addOrReplaceChild("body", CubeListBuilder.create()
                    .texOffs(20, 0).addBox(-8f, 0f, -5f, 16f, 9f, 9f)
                    .texOffs(0, 59).addBox(-6f, 9f, -3f, 12f, 7f, 6f)
                    .texOffs(64, 72).addBox(-7f, 16f, -4f, 14f, 3f, 8f)
                    .texOffs(0, 84).addBox(-4f, 19f, -4f, 8f, 8f, 1f),
                    PartPose.offset(0f, -6f, 0f));
            r.addOrReplaceChild("head", CubeListBuilder.create()
                    .texOffs(84, 26).addBox(-4f, -8f, -4f, 8f, 8f, 8f)
                    .texOffs(36, 59).addBox(-5f, -10f, -5f, 10f, 3f, 10f)
                    .texOffs(18, 84).addBox(-8f, -12f, -1f, 3f, 7f, 2f)
                    .texOffs(28, 84).addBox(5f, -12f, -1f, 3f, 7f, 2f)
                    .texOffs(38, 84).addBox(-10f, -16f, -1f, 2f, 5f, 2f)
                    .texOffs(46, 84).addBox(8f, -16f, -1f, 2f, 5f, 2f),
                    PartPose.offset(0f, -6f, -1f));
            r.addOrReplaceChild("right_arm", CubeListBuilder.create()
                    .texOffs(70, 0).addBox(-7f, -5f, -5f, 8f, 7f, 10f)
                    .texOffs(0, 43).addBox(-5f, 2f, -3f, 5f, 10f, 6f)
                    .texOffs(44, 43).addBox(-6f, 12f, -4f, 7f, 7f, 8f)
                    .texOffs(76, 59).addBox(-3f, 15f, -14f, 2f, 2f, 11f)
                    .texOffs(0, 0).addBox(-3f, 8f, -22f, 1f, 17f, 9f),
                    PartPose.offset(-9f, -3f, 0f));
            r.addOrReplaceChild("left_arm", CubeListBuilder.create()
                    .texOffs(0, 26).addBox(-1f, -5f, -5f, 8f, 7f, 10f)
                    .texOffs(88, 59).addBox(0f, 2f, -3f, 5f, 10f, 6f)
                    .texOffs(108, 72).addBox(0f, 12f, -4f, 7f, 7f, 8f)
                    .texOffs(24, 43).addBox(1f, 15f, -14f, 2f, 2f, 11f)
                    .texOffs(40, 43).addBox(2f, 8f, -22f, 1f, 17f, 9f),
                    PartPose.offset(9f, -3f, 0f));
            r.addOrReplaceChild("left_leg", CubeListBuilder.create()
                    .texOffs(40, 0).addBox(-4f, -2f, -3f, 8f, 12f, 6f)
                    .texOffs(96, 0).addBox(-4f, 10f, -3f, 8f, 8f, 6f),
                    PartPose.offset(4f, 10f, 0f));
            r.addOrReplaceChild("right_leg", CubeListBuilder.create()
                    .texOffs(72, 84).addBox(-4f, -2f, -3f, 8f, 12f, 6f)
                    .texOffs(104, 0).addBox(-4f, 10f, -3f, 8f, 8f, 6f),
                    PartPose.offset(-4f, 10f, 0f));
            r.addOrReplaceChild("cape", CubeListBuilder.create()
                    .texOffs(0, 106).addBox(-7f, -7f, 3f, 14f, 20f, 1f),
                    PartPose.offset(0f, -3f, 0f));
            return LayerDefinition.create(mesh, 128, 128);
        }
    }

    static final class ExecutionerRenderer extends MobRenderer<RiftMobs.RiftExecutioner, ExecutionerModel> {
        ExecutionerRenderer(EntityRendererProvider.Context c) {
            super(c, new ExecutionerModel(c.bakeLayer(ExecutionerModel.LAYER)), 0.58f);
            addLayer(glow(this, "rift_executioner"));
        }
        @Override public void render(RiftMobs.RiftExecutioner e, float yaw, float partial, com.mojang.blaze3d.vertex.PoseStack pose,
                                     net.minecraft.client.renderer.MultiBufferSource buffers, int light) {
            emerge(e, partial, pose, buffers);
            super.render(e, yaw, partial, pose, buffers, light);
        }
        @Override protected void scale(RiftMobs.RiftExecutioner e, com.mojang.blaze3d.vertex.PoseStack pose, float partial) {
            float k = Mth.clamp((e.tickCount + partial - 10) / (RiftMonster.EMERGE - 10f), 0.02f, 1f);
            pose.scale(k, k, k);
        }
        @Override public ResourceLocation getTextureLocation(RiftMobs.RiftExecutioner e) { return texture("rift_executioner"); }
    }

    static final class SentinelModel extends RiftModel<RiftMobs.RiftSentinel> {
        static final ModelLayerLocation LAYER = layer("rift_sentinel");
        SentinelModel(ModelPart root) { super(root); }
        static LayerDefinition createBodyLayer() {
            MeshDefinition mesh = new MeshDefinition();
            PartDefinition r = mesh.getRoot();
            r.addOrReplaceChild("body", CubeListBuilder.create()
                    .texOffs(0, 0).addBox(-6f, 0f, -3f, 12f, 15f, 6f)
                    .texOffs(40, 0).addBox(-7f, 2f, -4f, 14f, 2f, 8f)
                    .texOffs(40, 10).addBox(-8f, 13f, -5f, 16f, 3f, 10f)
                    .texOffs(92, 0).addBox(-5f, 16f, -3f, 10f, 5f, 6f),
                    PartPose.offset(0f, -7f, 0f));
            r.addOrReplaceChild("head", CubeListBuilder.create()
                    .texOffs(64, 20).addBox(-4f, -8f, -4f, 8f, 8f, 8f)
                    .texOffs(80, 20).addBox(-5f, -10f, -5f, 10f, 2f, 10f)
                    .texOffs(0, 30).addBox(-2f, -3f, -5f, 4f, 2f, 1f)
                    .texOffs(10, 30).addBox(-1f, -8f, -5f, 2f, 5f, 1f)
                    .texOffs(24, 30).addBox(-5f, -12f, -2f, 3f, 3f, 3f)
                    .texOffs(36, 30).addBox(2f, -12f, -2f, 3f, 3f, 3f),
                    PartPose.offset(0f, -7f, 0f));
            r.addOrReplaceChild("right_arm", CubeListBuilder.create()
                    .texOffs(40, 24).addBox(-4f, -3f, -3f, 4f, 13f, 6f)
                    .texOffs(60, 30).addBox(-5f, 8f, -4f, 6f, 5f, 8f)
                    .texOffs(88, 28).addBox(-3f, 13f, -3f, 4f, 5f, 6f),
                    PartPose.offset(-7f, -5f, 0f));
            r.addOrReplaceChild("left_arm", CubeListBuilder.create()
                    .texOffs(20, 40).addBox(0f, -3f, -3f, 4f, 13f, 6f)
                    .texOffs(0, 40).addBox(-1f, 8f, -4f, 6f, 5f, 8f)
                    .texOffs(96, 30).addBox(-1f, 13f, -3f, 4f, 5f, 6f),
                    PartPose.offset(7f, -5f, 0f));
            r.addOrReplaceChild("right_leg", CubeListBuilder.create()
                    .texOffs(0, 18).addBox(-3f, -2f, -3f, 6f, 10f, 6f),
                    PartPose.offset(-4f, 10f, 0f));
            r.addOrReplaceChild("left_leg", CubeListBuilder.create()
                    .texOffs(84, 10).addBox(-3f, -2f, -3f, 6f, 10f, 6f),
                    PartPose.offset(4f, 10f, 0f));
            return LayerDefinition.create(mesh, 128, 128);
        }
    }

    static final class SentinelRenderer extends MobRenderer<RiftMobs.RiftSentinel, SentinelModel> {
        SentinelRenderer(EntityRendererProvider.Context c) {
            super(c, new SentinelModel(c.bakeLayer(SentinelModel.LAYER)), 0.5f);
            addLayer(glow(this, "rift_sentinel"));
        }
        @Override public void render(RiftMobs.RiftSentinel e, float yaw, float partial, com.mojang.blaze3d.vertex.PoseStack pose,
                                     net.minecraft.client.renderer.MultiBufferSource buffers, int light) {
            emerge(e, partial, pose, buffers);
            super.render(e, yaw, partial, pose, buffers, light);
        }
        @Override protected void scale(RiftMobs.RiftSentinel e, com.mojang.blaze3d.vertex.PoseStack pose, float partial) {
            float k = Mth.clamp((e.tickCount + partial - 10) / (RiftMonster.EMERGE - 10f), 0.02f, 1f);
            pose.scale(k, k, k);
        }
        @Override public ResourceLocation getTextureLocation(RiftMobs.RiftSentinel e) { return texture("rift_sentinel"); }
    }

    static final class BladeModel extends RiftModel<RiftMobs.FallenBlade> {
        static final ModelLayerLocation LAYER = layer("fallen_blade");
        BladeModel(ModelPart root) { super(root); }
        static LayerDefinition createBodyLayer() {
            MeshDefinition mesh = new MeshDefinition();
            PartDefinition r = mesh.getRoot();
            r.addOrReplaceChild("body", CubeListBuilder.create()
                    .texOffs(0, 0).addBox(-3f, -1f, -1f, 6f, 15f, 2f)
                    .texOffs(16, 0).addBox(-5f, 3f, -1f, 10f, 8f, 2f)
                    .texOffs(40, 0).addBox(-2f, 14f, -2f, 4f, 2f, 4f),
                    PartPose.offset(0f, -7f, 0f));
            r.addOrReplaceChild("head", CubeListBuilder.create()
                    .texOffs(24, 0).addBox(-3f, -4f, -2f, 6f, 5f, 4f)
                    .texOffs(48, 0).addBox(-6f, 0f, -1f, 12f, 2f, 2f),
                    PartPose.offset(0f, -7f, 0f));
            r.addOrReplaceChild("cape", CubeListBuilder.create()
                    .texOffs(40, 10).addBox(-6f, -5f, 2f, 12f, 17f, 1f),
                    PartPose.offset(0f, -3f, 0f));
            return LayerDefinition.create(mesh, 128, 128);
        }
    }

    static final class BladeRenderer extends MobRenderer<RiftMobs.FallenBlade, BladeModel> {
        BladeRenderer(EntityRendererProvider.Context c) {
            super(c, new BladeModel(c.bakeLayer(BladeModel.LAYER)), 0.4f);
            addLayer(glow(this, "fallen_blade"));
        }
        @Override public void render(RiftMobs.FallenBlade e, float yaw, float partial, com.mojang.blaze3d.vertex.PoseStack pose,
                                     net.minecraft.client.renderer.MultiBufferSource buffers, int light) {
            emerge(e, partial, pose, buffers);
            super.render(e, yaw, partial, pose, buffers, light);
        }
        @Override protected void scale(RiftMobs.FallenBlade e, com.mojang.blaze3d.vertex.PoseStack pose, float partial) {
            float k = Mth.clamp((e.tickCount + partial - 10) / (RiftMonster.EMERGE - 10f), 0.02f, 1f);
            pose.scale(k, k, k);
        }
        @Override public ResourceLocation getTextureLocation(RiftMobs.FallenBlade e) { return texture("fallen_blade"); }
    }

    // --- Devourer: a towering skeletal creature with a hanging rib cage and jaw. ---
    static final class DevourerModel extends HierarchicalModel<Devourer> {
        static final ModelLayerLocation LAYER = layer("devourer");
        private final ModelPart root, head, body, leftArm, rightArm, leftLeg, rightLeg, ribs, lowerJaw;
        DevourerModel(ModelPart root) {
            this.root = root;
            head = root.getChild("head"); body = root.getChild("body");
            leftArm = root.getChild("left_arm"); rightArm = root.getChild("right_arm");
            leftLeg = root.getChild("left_leg"); rightLeg = root.getChild("right_leg");
            ribs = root.getChild("ribs"); lowerJaw = head.getChild("lower_jaw");
        }
        static LayerDefinition createBodyLayer() {
            MeshDefinition mesh = new MeshDefinition();
            PartDefinition r = mesh.getRoot();
            r.addOrReplaceChild("head", CubeListBuilder.create()
                    .texOffs(0, 0).addBox(-5f, -10f, -4f, 10f, 10f, 8f)
                    .texOffs(36, 0).addBox(-4f, -6f, -5f, 8f, 7f, 2f)
                    .texOffs(80, 0).addBox(-5f, -12f, -1f, 3f, 4f, 3f)
                    .texOffs(92, 0).addBox(2f, -12f, -1f, 3f, 4f, 3f),
                    PartPose.offset(0f, -7f, 0f));
            r.getChild("head").addOrReplaceChild("lower_jaw", CubeListBuilder.create()
                    .texOffs(52, 0).addBox(-3f, -1f, -5f, 6f, 3f, 5f),
                    PartPose.offset(0f, -1f, -2f));
            r.addOrReplaceChild("body", CubeListBuilder.create()
                    .texOffs(0, 20).addBox(-5f, -6f, -3f, 10f, 11f, 6f)
                    .texOffs(32, 20).addBox(-4f, 5f, -2f, 8f, 8f, 4f),
                    PartPose.offset(0f, -6f, 0f));
            r.addOrReplaceChild("ribs", CubeListBuilder.create()
                    .texOffs(70, 20).addBox(-6f, -6f, -4f, 12f, 11f, 8f),
                    PartPose.offset(0f, -6f, 0f));
            r.addOrReplaceChild("left_arm", CubeListBuilder.create()
                    .texOffs(40, 35).addBox(-3f, -2f, -3f, 5f, 15f, 5f)
                    .texOffs(80, 35).addBox(-2f, 12f, -2f, 3f, 10f, 3f),
                    PartPose.offset(6f, -4f, 0f));
            r.addOrReplaceChild("right_arm", CubeListBuilder.create()
                    .texOffs(60, 35).addBox(-2f, -2f, -3f, 5f, 15f, 5f)
                    .texOffs(92, 35).addBox(-1f, 12f, -2f, 3f, 10f, 3f),
                    PartPose.offset(-6f, -4f, 0f));
            r.addOrReplaceChild("left_leg", CubeListBuilder.create()
                    .texOffs(0, 48).addBox(-3f, -1f, -3f, 6f, 13f, 6f),
                    PartPose.offset(3f, 8f, 0f));
            r.addOrReplaceChild("right_leg", CubeListBuilder.create()
                    .texOffs(24, 48).addBox(-3f, -1f, -3f, 6f, 13f, 6f),
                    PartPose.offset(-3f, 8f, 0f));
            return LayerDefinition.create(mesh, 128, 128);
        }
        @Override public ModelPart root() { return root; }
        @Override public void setupAnim(Devourer e, float swing, float amount, float age, float yaw, float pitch) {
            head.yRot = yaw * Mth.DEG_TO_RAD; head.xRot = pitch * Mth.DEG_TO_RAD;
            float step = Mth.cos(swing * 0.7f) * amount;
            leftLeg.xRot = step; rightLeg.xRot = -step;
            leftArm.xRot = -0.3f - step * 0.4f; rightArm.xRot = -0.3f + step * 0.4f;
            ribs.xRot = 0.03f * Mth.sin(age * 0.09f);
            lowerJaw.xRot = e.isAggressive() ? 0.18f + 0.06f * Mth.sin(age * 0.3f) : 0.02f * Mth.sin(age * 0.09f);
        }
    }
    static final class DevourerRenderer extends MobRenderer<Devourer, DevourerModel> {
        private static final ResourceLocation TEXTURE = texture("devourer");
        DevourerRenderer(EntityRendererProvider.Context context) {
            super(context, new DevourerModel(context.bakeLayer(DevourerModel.LAYER)), 0.8F);
            addLayer(glow(this, "devourer"));
        }
        @Override public void render(Devourer e, float yaw, float partial, com.mojang.blaze3d.vertex.PoseStack pose,
                                     net.minecraft.client.renderer.MultiBufferSource buffers, int light) {
            emerge(e, partial, pose, buffers);
            super.render(e, yaw, partial, pose, buffers, light);
        }
        @Override public ResourceLocation getTextureLocation(Devourer entity) { return TEXTURE; }
    }

    /** Twisted Stalker v2 — hooded three-block wraith with long arms and a torn cloak. */
    static final class StalkerModel extends HierarchicalModel<RiftMobs.RiftStalker> {
        static final ModelLayerLocation LAYER = new ModelLayerLocation(
                ResourceLocation.fromNamespaceAndPath(RiftLord.ID, "rift_stalker"), "main");
        private final ModelPart root, head, body, leftArm, rightArm, leftLeg, rightLeg, mantle, robe;

        StalkerModel(ModelPart root) {
            this.root = root;
            this.head = root.getChild("head");
            this.body = root.getChild("body");
            this.leftArm = root.getChild("left_arm");
            this.rightArm = root.getChild("right_arm");
            this.leftLeg = root.getChild("left_leg");
            this.rightLeg = root.getChild("right_leg");
            this.mantle = root.getChild("mantle");
            this.robe = root.getChild("robe");
        }

        static LayerDefinition createBodyLayer() {
            MeshDefinition mesh = new MeshDefinition();
            PartDefinition r = mesh.getRoot();

            // Hooded skull (the face, eyes and maw are painted on the front face),
            // hood brow and cheeks, a tall hood tip and two pairs of crown horns.
            r.addOrReplaceChild("head", CubeListBuilder.create()
                    .texOffs(0, 0).addBox(-4.0F, -12.0F, -4.0F, 8.0F, 12.0F, 8.0F)
                    .texOffs(0, 76).addBox(-4.5F, -11.0F, -5.0F, 9.0F, 2.0F, 1.0F)
                    .texOffs(68, 34).addBox(3.5F, -10.0F, -4.0F, 1.0F, 8.0F, 3.0F)
                    .texOffs(76, 34).addBox(-4.5F, -10.0F, -4.0F, 1.0F, 8.0F, 3.0F)
                    .texOffs(88, 20).addBox(-4.5F, -11.0F, 4.0F, 9.0F, 11.0F, 1.0F)
                    .texOffs(52, 45).addBox(-2.0F, -17.0F, -1.0F, 4.0F, 5.0F, 4.0F)
                    .texOffs(104, 54).addBox(-1.0F, -23.0F, 0.0F, 2.0F, 6.0F, 2.0F)
                    .texOffs(40, 69).addBox(4.0F, -17.0F, -1.0F, 2.0F, 4.0F, 2.0F)
                    .texOffs(48, 69).addBox(6.0F, -21.0F, -1.0F, 2.0F, 4.0F, 2.0F)
                    .texOffs(56, 69).addBox(-6.0F, -17.0F, -1.0F, 2.0F, 4.0F, 2.0F)
                    .texOffs(64, 69).addBox(-8.0F, -21.0F, -1.0F, 2.0F, 4.0F, 2.0F)
                    .texOffs(100, 69).addBox(-1.0F, -15.0F, -5.0F, 2.0F, 3.0F, 1.0F),
                    PartPose.offset(0.0F, -6.0F, 0.0F));
            r.addOrReplaceChild("body", CubeListBuilder.create()
                    .texOffs(88, 0).addBox(-5.0F, -14.0F, -3.0F, 10.0F, 8.0F, 6.0F)
                    .texOffs(0, 45).addBox(-4.0F, -6.0F, -3.0F, 8.0F, 4.0F, 5.0F)
                    .texOffs(92, 34).addBox(-4.0F, -2.0F, -3.0F, 8.0F, 4.0F, 6.0F)
                    .texOffs(34, 62).addBox(-6.0F, -14.0F, -2.0F, 12.0F, 3.0F, 4.0F)
                    .texOffs(66, 62).addBox(-4.0F, -13.0F, 3.0F, 8.0F, 5.0F, 2.0F),
                    PartPose.offset(0.0F, 8.0F, 0.0F));
            r.addOrReplaceChild("left_arm", CubeListBuilder.create()
                    .texOffs(0, 34).addBox(-3.0F, -4.0F, -3.0F, 6.0F, 5.0F, 6.0F)
                    .texOffs(86, 62).addBox(-2.0F, 1.0F, -3.0F, 5.0F, 2.0F, 5.0F)
                    .texOffs(72, 69).addBox(0.0F, -8.0F, -1.0F, 2.0F, 4.0F, 2.0F)
                    .texOffs(40, 20).addBox(-2.0F, 1.0F, -2.0F, 4.0F, 10.0F, 4.0F)
                    .texOffs(106, 62).addBox(-2.5F, 11.0F, -2.5F, 5.0F, 2.0F, 5.0F)
                    .texOffs(0, 20).addBox(-2.5F, 13.0F, -2.5F, 5.0F, 9.0F, 5.0F)
                    .texOffs(40, 54).addBox(-2.0F, 22.0F, -2.0F, 4.0F, 4.0F, 4.0F)
                    .texOffs(106, 69).addBox(-2.0F, 26.0F, -2.0F, 1.0F, 3.0F, 1.0F)
                    .texOffs(110, 69).addBox(1.0F, 26.0F, -2.0F, 1.0F, 3.0F, 1.0F)
                    .texOffs(88, 69).addBox(-1.0F, 26.0F, 1.0F, 2.0F, 4.0F, 1.0F),
                    PartPose.offset(7.0F, -4.0F, 0.0F));
            r.addOrReplaceChild("right_arm", CubeListBuilder.create()
                    .texOffs(24, 34).addBox(-3.0F, -4.0F, -3.0F, 6.0F, 5.0F, 6.0F)
                    .texOffs(0, 69).addBox(-3.0F, 1.0F, -3.0F, 5.0F, 2.0F, 5.0F)
                    .texOffs(80, 69).addBox(-2.0F, -8.0F, -1.0F, 2.0F, 4.0F, 2.0F)
                    .texOffs(56, 20).addBox(-2.0F, 1.0F, -2.0F, 4.0F, 10.0F, 4.0F)
                    .texOffs(20, 69).addBox(-2.5F, 11.0F, -2.5F, 5.0F, 2.0F, 5.0F)
                    .texOffs(20, 20).addBox(-2.5F, 13.0F, -2.5F, 5.0F, 9.0F, 5.0F)
                    .texOffs(56, 54).addBox(-2.0F, 22.0F, -2.0F, 4.0F, 4.0F, 4.0F)
                    .texOffs(114, 69).addBox(1.0F, 26.0F, -2.0F, 1.0F, 3.0F, 1.0F)
                    .texOffs(118, 69).addBox(-2.0F, 26.0F, -2.0F, 1.0F, 3.0F, 1.0F)
                    .texOffs(94, 69).addBox(-1.0F, 26.0F, 1.0F, 2.0F, 4.0F, 1.0F),
                    PartPose.offset(-7.0F, -4.0F, 0.0F));
            r.addOrReplaceChild("left_leg", CubeListBuilder.create()
                    .texOffs(48, 0).addBox(-2.5F, 0.0F, -2.5F, 5.0F, 10.0F, 5.0F)
                    .texOffs(76, 45).addBox(-2.5F, 10.0F, -2.5F, 5.0F, 3.0F, 5.0F)
                    .texOffs(72, 54).addBox(-2.0F, 13.0F, -2.0F, 4.0F, 4.0F, 4.0F)
                    .texOffs(96, 45).addBox(-2.0F, 17.0F, -3.0F, 4.0F, 2.0F, 6.0F)
                    .texOffs(20, 76).addBox(-1.0F, 18.0F, -4.0F, 2.0F, 1.0F, 1.0F),
                    PartPose.offset(3.0F, 8.0F, 0.0F));
            r.addOrReplaceChild("right_leg", CubeListBuilder.create()
                    .texOffs(68, 0).addBox(-2.5F, 0.0F, -2.5F, 5.0F, 10.0F, 5.0F)
                    .texOffs(0, 54).addBox(-2.5F, 10.0F, -2.5F, 5.0F, 3.0F, 5.0F)
                    .texOffs(88, 54).addBox(-2.0F, 13.0F, -2.0F, 4.0F, 4.0F, 4.0F)
                    .texOffs(20, 54).addBox(-2.0F, 17.0F, -3.0F, 4.0F, 2.0F, 6.0F)
                    .texOffs(26, 76).addBox(-1.0F, 18.0F, -4.0F, 2.0F, 1.0F, 1.0F),
                    PartPose.offset(-3.0F, 8.0F, 0.0F));
            r.addOrReplaceChild("mantle", CubeListBuilder.create()
                    .texOffs(0, 62).addBox(-7.0F, -2.0F, -1.0F, 14.0F, 4.0F, 3.0F)
                    .texOffs(26, 45).addBox(-6.0F, 2.0F, 0.0F, 12.0F, 8.0F, 1.0F)
                    .texOffs(80, 20).addBox(-6.0F, 10.0F, 0.0F, 3.0F, 12.0F, 1.0F)
                    .texOffs(32, 0).addBox(-3.0F, 10.0F, 0.0F, 3.0F, 17.0F, 1.0F)
                    .texOffs(40, 0).addBox(0.0F, 10.0F, 0.0F, 3.0F, 15.0F, 1.0F)
                    .texOffs(72, 20).addBox(3.0F, 10.0F, 0.0F, 3.0F, 13.0F, 1.0F)
                    .texOffs(112, 54).addBox(6.0F, 0.0F, 0.0F, 2.0F, 7.0F, 1.0F)
                    .texOffs(118, 54).addBox(-8.0F, 0.0F, 0.0F, 2.0F, 7.0F, 1.0F),
                    PartPose.offset(0.0F, -6.0F, 3.0F));
            r.addOrReplaceChild("robe", CubeListBuilder.create()
                    .texOffs(68, 45).addBox(-4.0F, 0.0F, -3.0F, 3.0F, 8.0F, 1.0F)
                    .texOffs(84, 34).addBox(1.0F, 0.0F, -3.0F, 3.0F, 10.0F, 1.0F)
                    .texOffs(108, 20).addBox(-4.0F, 0.0F, 2.0F, 3.0F, 11.0F, 1.0F)
                    .texOffs(120, 34).addBox(1.0F, 0.0F, 2.0F, 3.0F, 9.0F, 1.0F)
                    .texOffs(48, 34).addBox(4.0F, 0.0F, -2.0F, 1.0F, 7.0F, 4.0F)
                    .texOffs(58, 34).addBox(-5.0F, 0.0F, -2.0F, 1.0F, 7.0F, 4.0F),
                    PartPose.offset(0.0F, 8.0F, 0.0F));

            return LayerDefinition.create(mesh, 128, 128);
        }

        @Override public ModelPart root() { return root; }

        @Override public void setupAnim(RiftMobs.RiftStalker entity, float limbSwing, float limbSwingAmount,
                                        float ageInTicks, float netHeadYaw, float headPitch) {
            head.yRot = netHeadYaw * Mth.DEG_TO_RAD;
            head.xRot = headPitch * Mth.DEG_TO_RAD * 0.62F + 0.05F * Mth.sin(ageInTicks * 0.06F);
            head.zRot = 0.05F * Mth.sin(ageInTicks * 0.045F);

            float walk = Mth.cos(limbSwing * 0.46F) * limbSwingAmount;
            leftLeg.xRot = walk * 0.72F;
            rightLeg.xRot = -walk * 0.72F;

            // Long dangling arms: counter-swing, slow breathing sway and idle claw drift.
            leftArm.xRot = -0.18F - walk * 0.34F + 0.06F * Mth.sin(ageInTicks * 0.09F);
            rightArm.xRot = -0.22F + walk * 0.34F - 0.06F * Mth.sin(ageInTicks * 0.09F);
            leftArm.zRot = 0.07F + 0.05F * Mth.sin(ageInTicks * 0.07F);
            rightArm.zRot = -0.07F - 0.05F * Mth.sin(ageInTicks * 0.07F + 0.9F);

            body.xRot = 0.045F + 0.02F * Mth.sin(ageInTicks * 0.08F);
            body.yRot = 0.03F * Mth.sin(ageInTicks * 0.05F);

            // Torn cloak: idle wind + drag from movement so it streams behind.
            float wind = 0.09F * Mth.sin(ageInTicks * 0.10F) + 0.04F * Mth.cos(ageInTicks * 0.19F);
            mantle.xRot = 0.08F + wind + limbSwingAmount * 0.28F;
            mantle.yRot = 0.05F * Mth.sin(ageInTicks * 0.07F);
            mantle.zRot = 0.04F * Mth.sin(ageInTicks * 0.06F + 1.3F);

            robe.xRot = -0.03F + wind * 0.5F - limbSwingAmount * 0.10F;
            robe.zRot = 0.03F * Mth.sin(ageInTicks * 0.08F + 0.5F);
        }
    }

    static final class StalkerRenderer extends MobRenderer<RiftMobs.RiftStalker, StalkerModel> {
        private static final ResourceLocation TEXTURE = ResourceLocation.fromNamespaceAndPath(
                RiftLord.ID, "textures/entity/rift_stalker.png");
        StalkerRenderer(EntityRendererProvider.Context context) {
            super(context, new StalkerModel(context.bakeLayer(StalkerModel.LAYER)), 0.64F);
            this.addLayer(RiftMobClientModels.glow(this, "rift_stalker"));
        }
        @Override protected void scale(RiftMobs.RiftStalker entity,
                                       com.mojang.blaze3d.vertex.PoseStack poseStack,
                                       float partialTick) {
            // 27 model pixels are the ground line at this scale; the crown reaches 3.1 blocks.
            poseStack.scale(0.889F, 0.889F, 0.889F);
        }

        @Override public ResourceLocation getTextureLocation(RiftMobs.RiftStalker entity) { return TEXTURE; }
    }
}

## Source: AbyssalArmorLayer.java

### java/com/example/riftlord/AbyssalArmorLayer.java (14361 bytes)

package com.example.riftlord;

import com.mojang.blaze3d.vertex.PoseStack;
import net.minecraft.client.model.PlayerModel;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.client.model.geom.PartPose;
import net.minecraft.client.model.geom.builders.CubeListBuilder;
import net.minecraft.client.model.geom.builders.LayerDefinition;
import net.minecraft.client.model.geom.builders.MeshDefinition;
import net.minecraft.client.model.geom.builders.PartDefinition;
import net.minecraft.client.player.AbstractClientPlayer;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.entity.layers.RenderLayer;
import net.minecraft.client.renderer.entity.RenderLayerParent;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.EquipmentSlot;

/**
 * Abyss armor ("Броня Бездны") — real 3D plates rendered on top of the player model:
 * horned crown-helm with a glowing cross visor, layered pauldrons with spikes,
 * a cross-marked breastplate, a swaying tabard and a torn, glowing cape.
 * The whole mesh is packed into 128x128 atlases (abyssal_geometry.png / _glow.png);
 * the vanilla armor layer textures are intentionally transparent so only this
 * geometry is drawn (no doubled armor and no z-fighting).
 */
final class AbyssalArmorLayer extends RenderLayer<AbstractClientPlayer, PlayerModel<AbstractClientPlayer>> {
    private static final ResourceLocation ARMOR_TEXTURE =
            ResourceLocation.fromNamespaceAndPath(RiftLord.ID, "textures/models/armor/abyssal_geometry.png");
    private static final ResourceLocation GLOW_TEXTURE =
            ResourceLocation.fromNamespaceAndPath(RiftLord.ID, "textures/models/armor/abyssal_geometry_glow.png");

    private final ModelPart headBase, headGlow;
    private final ModelPart bodyBase, bodyGlow;
    private ModelPart armBase, armGlow;
    private final ModelPart rightArmBase, rightArmGlow, leftArmBase, leftArmGlow;
    private final ModelPart legBase, legGlow;
    private final ModelPart bootBase, bootGlow;
    private final ModelPart tabard, tabardGlow, cape, capeGlow;

    AbyssalArmorLayer(RenderLayerParent<AbstractClientPlayer, PlayerModel<AbstractClientPlayer>> parent) {
        super(parent);
        ModelPart root = createGeometry().bakeRoot();
        headBase = root.getChild("head_base");
        headGlow = root.getChild("head_glow");
        bodyBase = root.getChild("body_base");
        bodyGlow = root.getChild("body_glow");
        rightArmBase = root.getChild("arm_right_base");
        rightArmGlow = root.getChild("arm_right_glow");
        leftArmBase = root.getChild("arm_left_base");
        leftArmGlow = root.getChild("arm_left_glow");
        armBase = rightArmBase;
        armGlow = rightArmGlow;
        legBase = root.getChild("leg_base");
        legGlow = root.getChild("leg_glow");
        bootBase = root.getChild("boot_base");
        bootGlow = root.getChild("boot_glow");
        tabard = bodyBase.getChild("body_tabard");
        tabardGlow = bodyGlow.getChild("body_tabard_glow");
        cape = bodyBase.getChild("body_cape");
        capeGlow = bodyGlow.getChild("body_cape_glow");
    }

    private static LayerDefinition createGeometry() {
        MeshDefinition mesh = new MeshDefinition();
        PartDefinition root = mesh.getRoot();

        // ---- helm: crown crest, twin horns, brow, cheek guards and chin plate ----
        root.addOrReplaceChild("head_base", CubeListBuilder.create()
                .texOffs(0, 0).addBox(-5.0F, -9.0F, -5.0F, 10.0F, 10.0F, 10.0F)
                .texOffs(12, 58).addBox(-5.0F, -7.0F, -6.0F, 10.0F, 2.0F, 1.0F)
                .texOffs(84, 53).addBox(-3.0F, -3.0F, -6.0F, 6.0F, 3.0F, 1.0F)
                .texOffs(42, 38).addBox(-6.0F, -6.0F, -5.0F, 1.0F, 5.0F, 3.0F)
                .texOffs(50, 38).addBox(5.0F, -6.0F, -5.0F, 1.0F, 5.0F, 3.0F)
                .texOffs(88, 20).addBox(-4.0F, -10.0F, 4.0F, 8.0F, 8.0F, 1.0F)
                .texOffs(106, 20).addBox(-1.0F, -14.0F, -2.0F, 2.0F, 5.0F, 4.0F)
                .texOffs(114, 46).addBox(-2.0F, -12.0F, -1.0F, 4.0F, 3.0F, 2.0F)
                .texOffs(32, 46).addBox(-6.0F, -12.0F, -1.0F, 2.0F, 4.0F, 2.0F)
                .texOffs(98, 53).addBox(-8.0F, -14.0F, -1.0F, 2.0F, 2.0F, 2.0F)
                .texOffs(40, 46).addBox(4.0F, -12.0F, -1.0F, 2.0F, 4.0F, 2.0F)
                .texOffs(106, 53).addBox(6.0F, -14.0F, -1.0F, 2.0F, 2.0F, 2.0F)
                .texOffs(58, 38).addBox(-4.0F, 1.0F, 1.0F, 8.0F, 3.0F, 4.0F),
                PartPose.ZERO);
        // ---- glowing visor cross, crest and horn cores ----
        root.addOrReplaceChild("head_glow", CubeListBuilder.create()
                .texOffs(56, 46).addBox(-1.0F, -8.0F, -5.05F, 2.0F, 5.0F, 1.0F)
                .texOffs(86, 58).addBox(-3.0F, -5.0F, -5.05F, 6.0F, 1.0F, 1.0F)
                .texOffs(32, 53).addBox(-1.0F, -13.0F, -2.05F, 2.0F, 4.0F, 1.0F)
                .texOffs(38, 53).addBox(-1.0F, -13.0F, 1.05F, 2.0F, 4.0F, 1.0F)
                .texOffs(62, 58).addBox(-8.0F, -14.0F, -1.05F, 2.0F, 2.0F, 1.0F)
                .texOffs(68, 58).addBox(6.0F, -14.0F, -1.05F, 2.0F, 2.0F, 1.0F),
                PartPose.ZERO);
        // ---- breastplate, belt, collar and hip plates ----
        root.addOrReplaceChild("body_base", CubeListBuilder.create()
                .texOffs(40, 0).addBox(-5.0F, 0.0F, -3.0F, 10.0F, 6.0F, 6.0F)
                .texOffs(32, 30).addBox(-4.0F, 6.0F, -3.0F, 8.0F, 3.0F, 5.0F)
                .texOffs(0, 30).addBox(-5.0F, 9.0F, -3.0F, 10.0F, 2.0F, 6.0F)
                .texOffs(68, 46).addBox(-4.0F, -1.0F, -2.0F, 8.0F, 1.0F, 4.0F)
                .texOffs(34, 58).addBox(-4.0F, -2.0F, 3.0F, 8.0F, 2.0F, 1.0F)
                .texOffs(22, 20).addBox(-4.0F, 0.0F, 3.0F, 8.0F, 9.0F, 1.0F)
                .texOffs(44, 53).addBox(-5.0F, 9.0F, -4.0F, 2.0F, 4.0F, 1.0F)
                .texOffs(50, 53).addBox(3.0F, 9.0F, -4.0F, 2.0F, 4.0F, 1.0F)
                .texOffs(56, 53).addBox(-5.0F, 9.0F, 3.0F, 2.0F, 4.0F, 1.0F)
                .texOffs(62, 53).addBox(3.0F, 9.0F, 3.0F, 2.0F, 4.0F, 1.0F),
                PartPose.ZERO);
        // ---- chest cross, gem and belt gem ----
        root.addOrReplaceChild("body_glow", CubeListBuilder.create()
                .texOffs(62, 46).addBox(-1.0F, 1.0F, -3.05F, 2.0F, 5.0F, 1.0F)
                .texOffs(100, 58).addBox(-3.0F, 3.0F, -3.05F, 6.0F, 1.0F, 1.0F)
                .texOffs(74, 62).addBox(-1.0F, 3.0F, -3.1F, 2.0F, 1.0F, 1.0F)
                .texOffs(74, 58).addBox(-1.0F, 9.0F, -3.1F, 2.0F, 2.0F, 1.0F),
                PartPose.ZERO);
        // ---- layered pauldrons and bracers (mirrored local spaces) ----
        root.addOrReplaceChild("arm_right_base", CubeListBuilder.create()
                .texOffs(40, 20).addBox(-5.0F, -4.0F, -3.0F, 6.0F, 3.0F, 6.0F)
                .texOffs(0, 38).addBox(-5.0F, -1.0F, -3.0F, 2.0F, 2.0F, 6.0F)
                .texOffs(8, 53).addBox(-6.0F, -7.0F, -1.0F, 2.0F, 3.0F, 2.0F)
                .texOffs(96, 0).addBox(-3.5F, 5.0F, -3.0F, 5.0F, 4.0F, 6.0F)
                .texOffs(82, 38).addBox(-3.5F, 9.0F, -3.0F, 5.0F, 1.0F, 6.0F),
                PartPose.ZERO);
        root.addOrReplaceChild("arm_right_glow", CubeListBuilder.create()
                .texOffs(114, 58).addBox(-5.0F, -2.0F, -3.05F, 6.0F, 1.0F, 1.0F)
                .texOffs(120, 53).addBox(-2.0F, 6.0F, -3.05F, 2.0F, 3.0F, 1.0F),
                PartPose.ZERO);
        root.addOrReplaceChild("arm_left_base", CubeListBuilder.create()
                .texOffs(64, 20).addBox(-1.0F, -4.0F, -3.0F, 6.0F, 3.0F, 6.0F)
                .texOffs(16, 38).addBox(3.0F, -1.0F, -3.0F, 2.0F, 2.0F, 6.0F)
                .texOffs(16, 53).addBox(4.0F, -7.0F, -1.0F, 2.0F, 3.0F, 2.0F)
                .texOffs(0, 20).addBox(-1.5F, 5.0F, -3.0F, 5.0F, 4.0F, 6.0F)
                .texOffs(104, 38).addBox(-1.5F, 9.0F, -3.0F, 5.0F, 1.0F, 6.0F),
                PartPose.ZERO);
        root.addOrReplaceChild("arm_left_glow", CubeListBuilder.create()
                .texOffs(0, 62).addBox(-1.0F, -2.0F, -3.05F, 6.0F, 1.0F, 1.0F)
                .texOffs(0, 58).addBox(0.0F, 6.0F, -3.05F, 2.0F, 3.0F, 1.0F),
                PartPose.ZERO);
        // ---- cuisses, knee spikes and greaves ----
        root.addOrReplaceChild("leg_base", CubeListBuilder.create()
                .texOffs(72, 0).addBox(-3.0F, 1.0F, -3.0F, 6.0F, 5.0F, 6.0F)
                .texOffs(58, 30).addBox(-3.0F, 6.0F, -3.0F, 6.0F, 2.0F, 6.0F)
                .texOffs(24, 53).addBox(-1.0F, 5.0F, -5.0F, 2.0F, 3.0F, 2.0F)
                .texOffs(106, 30).addBox(-2.5F, 8.0F, -3.0F, 5.0F, 2.0F, 6.0F),
                PartPose.ZERO);
        root.addOrReplaceChild("leg_glow", CubeListBuilder.create()
                .texOffs(6, 58).addBox(-1.0F, 2.0F, -3.05F, 2.0F, 3.0F, 1.0F)
                .texOffs(14, 62).addBox(-3.0F, 7.0F, -3.55F, 6.0F, 1.0F, 1.0F)
                .texOffs(80, 58).addBox(-1.0F, 8.0F, -3.05F, 2.0F, 2.0F, 1.0F),
                PartPose.ZERO);
        // ---- armoured boots ----
        root.addOrReplaceChild("boot_base", CubeListBuilder.create()
                .texOffs(82, 30).addBox(-3.0F, 10.0F, -3.0F, 6.0F, 2.0F, 6.0F)
                .texOffs(68, 53).addBox(-3.0F, 10.0F, -5.0F, 6.0F, 2.0F, 2.0F)
                .texOffs(52, 58).addBox(-2.0F, 10.0F, 3.0F, 4.0F, 2.0F, 1.0F),
                PartPose.ZERO);
        root.addOrReplaceChild("boot_glow", CubeListBuilder.create()
                .texOffs(48, 62).addBox(-2.0F, 10.0F, -3.05F, 4.0F, 1.0F, 1.0F)
                .texOffs(80, 62).addBox(-1.0F, 11.0F, -5.05F, 2.0F, 1.0F, 1.0F),
                PartPose.ZERO);
        // ---- swaying tabard and torn cape, parented to the chest ----
        PartDefinition body_tabard_def = root.getChild("body_base").addOrReplaceChild("body_tabard", CubeListBuilder.create()
                .texOffs(32, 38).addBox(-2.0F, 0.0F, -1.0F, 4.0F, 7.0F, 1.0F),
                PartPose.offset(0.0F, 11.0F, -3.5F));
        PartDefinition body_tabard_glow_def = root.getChild("body_glow").addOrReplaceChild("body_tabard_glow", CubeListBuilder.create()
                .texOffs(28, 62).addBox(-2.0F, 6.0F, -1.1F, 4.0F, 1.0F, 1.0F)
                .texOffs(114, 53).addBox(-1.0F, 1.0F, -1.1F, 2.0F, 3.0F, 1.0F),
                PartPose.offset(0.0F, 11.0F, -3.5F));
        PartDefinition body_cape_def = root.getChild("body_base").addOrReplaceChild("body_cape", CubeListBuilder.create()
                .texOffs(10, 46).addBox(-5.0F, 0.0F, 0.0F, 10.0F, 5.0F, 1.0F)
                .texOffs(92, 46).addBox(-5.0F, 5.0F, 0.0F, 10.0F, 4.0F, 1.0F)
                .texOffs(48, 46).addBox(-5.0F, 9.0F, 0.0F, 3.0F, 5.0F, 1.0F)
                .texOffs(0, 46).addBox(-2.0F, 9.0F, 0.0F, 4.0F, 6.0F, 1.0F)
                .texOffs(0, 53).addBox(2.0F, 9.0F, 0.0F, 3.0F, 4.0F, 1.0F),
                PartPose.offset(0.0F, 1.0F, 3.5F));
        PartDefinition body_cape_glow_def = root.getChild("body_glow").addOrReplaceChild("body_cape_glow", CubeListBuilder.create()
                .texOffs(58, 62).addBox(-5.0F, 13.0F, -0.1F, 3.0F, 1.0F, 1.0F)
                .texOffs(38, 62).addBox(-2.0F, 14.0F, -0.1F, 4.0F, 1.0F, 1.0F)
                .texOffs(66, 62).addBox(2.0F, 12.0F, -0.1F, 3.0F, 1.0F, 1.0F),
                PartPose.offset(0.0F, 1.0F, 3.5F));

        return LayerDefinition.create(mesh, 128, 128);
    }

    private static void renderAttached(PoseStack poseStack, MultiBufferSource buffers, int packedLight,
                                       ModelPart anchor, ModelPart base, ModelPart glow) {
        poseStack.pushPose();
        anchor.translateAndRotate(poseStack);
        base.render(poseStack, buffers.getBuffer(RenderType.entityCutoutNoCull(ARMOR_TEXTURE)),
                packedLight, OverlayTexture.NO_OVERLAY);
        glow.render(poseStack, buffers.getBuffer(RenderType.eyes(GLOW_TEXTURE)),
                packedLight, OverlayTexture.NO_OVERLAY);
        poseStack.popPose();
    }

    @Override
    public void render(PoseStack poseStack, MultiBufferSource buffers, int packedLight,
                       AbstractClientPlayer player, float limbSwing, float limbSwingAmount,
                       float partialTick, float ageInTicks, float netHeadYaw, float headPitch) {
        PlayerModel<AbstractClientPlayer> model = getParentModel();

        // Cloth secondary motion: the tabard and the torn cape always sway a little,
        // and the cape lifts with speed so it never clips the legs while sprinting.
        float wind = 0.10F * Mth.sin(ageInTicks * 0.08F) + 0.05F * Mth.cos(ageInTicks * 0.17F);
        float drift = (float) Math.min(0.35D, player.getDeltaMovement().horizontalDistance() * 0.30D);
        tabard.xRot = -0.06F + wind * 0.55F - drift * 0.35F;
        tabardGlow.xRot = tabard.xRot;
        cape.xRot = 0.10F + wind + drift * 0.85F;
        capeGlow.xRot = cape.xRot;

        if (player.getItemBySlot(EquipmentSlot.HEAD).is(RiftLord.ABYSSAL_HELMET.get())) {
            renderAttached(poseStack, buffers, packedLight, model.head, headBase, headGlow);
        }
        if (player.getItemBySlot(EquipmentSlot.CHEST).is(RiftLord.ABYSSAL_ARMOR.get(0).get())) {
            renderAttached(poseStack, buffers, packedLight, model.body, bodyBase, bodyGlow);
            armBase = rightArmBase;
            armGlow = rightArmGlow;
            renderAttached(poseStack, buffers, packedLight, model.rightArm, armBase, armGlow);
            armBase = leftArmBase;
            armGlow = leftArmGlow;
            renderAttached(poseStack, buffers, packedLight, model.leftArm, armBase, armGlow);
        }
        if (player.getItemBySlot(EquipmentSlot.LEGS).is(RiftLord.ABYSSAL_ARMOR.get(1).get())) {
            renderAttached(poseStack, buffers, packedLight, model.rightLeg, legBase, legGlow);
            renderAttached(poseStack, buffers, packedLight, model.leftLeg, legBase, legGlow);
        }
        if (player.getItemBySlot(EquipmentSlot.FEET).is(RiftLord.ABYSSAL_ARMOR.get(2).get())) {
            renderAttached(poseStack, buffers, packedLight, model.leftLeg, bootBase, bootGlow);
            renderAttached(poseStack, buffers, packedLight, model.rightLeg, bootBase, bootGlow);
        }
    }
}

## Source: Devourer.java

### java/com/example/riftlord/Devourer.java (6107 bytes)

package com.example.riftlord;

import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerBossEvent;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.BossEvent;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.ai.attributes.AttributeSupplier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.ai.goal.*;
import net.minecraft.world.entity.ai.goal.target.NearestAttackableTargetGoal;
import net.minecraft.world.entity.monster.Monster;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.Vec3;

/** «Пожиратель Граней», босс разлома. */
final class Devourer extends RiftMonster {
    private final ServerBossEvent bar = new ServerBossEvent(Component.translatable("entity.riftlord.devourer"),
            BossEvent.BossBarColor.PURPLE, BossEvent.BossBarOverlay.NOTCHED_10);
    private int cooldown = 60, windup, attack;
    private Vec3 aim = Vec3.ZERO;
    private boolean secondPhase;

    Devourer(EntityType<? extends Monster> type, Level level) {
        super(type, level);
        xpReward = 500;
    }

    static AttributeSupplier.Builder createAttributes() {
        return Monster.createMonsterAttributes()
                .add(Attributes.MAX_HEALTH, 600).add(Attributes.ARMOR, 10).add(Attributes.ATTACK_DAMAGE, 14)
                .add(Attributes.MOVEMENT_SPEED, 0.26).add(Attributes.FOLLOW_RANGE, 48)
                .add(Attributes.KNOCKBACK_RESISTANCE, 1.0);
    }

    @Override protected void registerGoals() {
        goalSelector.addGoal(2, new MeleeAttackGoal(this, 1.0, true));
        goalSelector.addGoal(3, new LookAtPlayerGoal(this, Player.class, 32f));
        targetSelector.addGoal(1, new NearestAttackableTargetGoal<>(this, Player.class, true));
    }

    @Override public void tick() {
        super.tick();
        if (!(level() instanceof ServerLevel level) || !isAlive()) return;
        bar.setProgress(getHealth() / getMaxHealth());
        if (!secondPhase && getHealth() < getMaxHealth() / 2) {
            secondPhase = true;
            RiftSounds.play(level, blockPosition(), RiftSounds.DEVOURER_ROAR, SoundSource.HOSTILE, 1.8F, 0.78F);
            for (int side : new int[]{-3, 3}) {
                var blade = RiftLord.FALLEN_BLADE.get().create(level);
                if (blade == null) continue;
                blade.moveTo(getX() + side, getY(), getZ(), getYRot(), 0);
                level.addFreshEntity(blade);
            }
        }
        LivingEntity target = getTarget();
        if (emerging() || target == null || !target.isAlive()) {
            windup = 0;
            setWindup(false);
            return;
        }
        if (windup == 0) {
            if (--cooldown > 0) return;
            // 0: удар вокруг себя, 1: луч, 2: дождь разломов (только вторая фаза)
            attack = distanceToSqr(target) < 36 ? 0 : secondPhase && random.nextBoolean() ? 2 : 1;
            aim = target.position();
            windup = 30;
            setWindup(true);
            getNavigation().stop();
            return;
        }
        if (windup % 3 == 0) {
            if (attack == 0) dangerCircle(level, position(), 6);
            else if (attack == 1) dangerLine(level, position(), aim);
            else dangerCircle(level, aim, 3);
        }
        if (--windup > 0) return;
        Vec3 from = position();
        for (LivingEntity e : level.getEntitiesOfClass(LivingEntity.class, getBoundingBox().inflate(32),
                e -> !(e instanceof RiftMonster) && e.isAlive())) {
            boolean hit;
            if (attack == 0) hit = e.distanceToSqr(this) <= 36;
            else if (attack == 2) hit = e.position().distanceToSqr(aim) <= 9;
            else {
                Vec3 line = aim.subtract(from);
                double t = Math.max(0, Math.min(1, e.position().subtract(from).dot(line) / Math.max(0.01, line.lengthSqr())));
                hit = e.position().distanceToSqr(from.add(line.scale(t))) <= 2.5;
            }
            if (hit) e.hurt(damageSources().indirectMagic(this, this), attack == 0 ? 16f : 12f);
        }
        Vec3 boom = attack == 0 ? from : aim;
        level.sendParticles(ParticleTypes.EXPLOSION, boom.x, boom.y + 0.5, boom.z, 10, 2, 0.3, 2, 0);
        if (attack == 1) level.sendParticles(ParticleTypes.SONIC_BOOM, aim.x, aim.y + 1, aim.z, 1, 0, 0, 0, 0);
        RiftSounds.play(level, boom, RiftSounds.DEVOURER_BLAST, SoundSource.HOSTILE, 1.28F, 0.82F);
        setWindup(false);
        cooldown = secondPhase ? 45 : 70;
    }

    @Override public void startSeenByPlayer(ServerPlayer player) { super.startSeenByPlayer(player); bar.addPlayer(player); }
    @Override public void stopSeenByPlayer(ServerPlayer player) { super.stopSeenByPlayer(player); bar.removePlayer(player); }
    @Override public void readAdditionalSaveData(CompoundTag tag) {
        super.readAdditionalSaveData(tag);
        secondPhase = tag.getBoolean("secondPhase");
    }
    @Override public void addAdditionalSaveData(CompoundTag tag) {
        super.addAdditionalSaveData(tag);
        tag.putBoolean("secondPhase", secondPhase);
    }
    @Override protected void dropCustomDeathLoot(ServerLevel level, DamageSource source, boolean recentlyHit) {
        super.dropCustomDeathLoot(level, source, recentlyHit);
        spawnAtLocation(new net.minecraft.world.item.ItemStack(RiftLord.MONARCH_METAL.get(), 4));
        spawnAtLocation(new net.minecraft.world.item.ItemStack(RiftLord.BLOOD_HEART.get()));
        if (random.nextFloat() < 0.05f) spawnAtLocation(RiftLord.RIFT_STAFF.get()); // очень редко: 5%
    }
}

## Source: Fx.java

### java/com/example/riftlord/Fx.java (3197 bytes)

package com.example.riftlord;

import com.mojang.blaze3d.vertex.VertexConsumer;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.resources.ResourceLocation;
import net.neoforged.neoforge.common.ModConfigSpec;

/** Выбор способа отрисовки эффектов: обычный или совместимый с шейдерпаками. */
final class Fx {
    enum Mode { AUTO, COMPATIBLE, NORMAL }
    static final ModConfigSpec SPEC;
    private static final ModConfigSpec.EnumValue<Mode> MODE;
    static {
        var builder = new ModConfigSpec.Builder();
        MODE = builder.comment("AUTO: совместимый режим, когда включён шейдерпак Iris")
                .defineEnum("effects", Mode.AUTO);
        SPEC = builder.build();
    }

    private static final ResourceLocation WHITE =
            ResourceLocation.fromNamespaceAndPath(RiftLord.ID, "textures/misc/white.png");

    private static boolean compatible() {
        if (MODE.get() != Mode.AUTO) return MODE.get() == Mode.COMPATIBLE;
        try { // Iris не обязателен, поэтому через reflection
            Class<?> api = Class.forName("net.irisshaders.iris.api.v0.IrisApi");
            Object instance = api.getMethod("getInstance").invoke(null);
            return (boolean) api.getMethod("isShaderPackInUse").invoke(instance);
        } catch (ReflectiveOperationException e) {
            return false;
        }
    }

    private static RenderType compatType() { return RenderType.entityTranslucentEmissive(WHITE); }

    static VertexConsumer glow(MultiBufferSource buffers) {
        return compatible() ? new Full(buffers.getBuffer(compatType())) : buffers.getBuffer(RenderType.lightning());
    }

    static VertexConsumer dark(MultiBufferSource buffers) {
        return compatible() ? new Full(buffers.getBuffer(compatType())) : buffers.getBuffer(RenderType.debugQuads());
    }

    static void end(MultiBufferSource.BufferSource buffers) {
        buffers.endBatch(compatType());
        buffers.endBatch(RenderType.lightning());
        buffers.endBatch(RenderType.debugQuads());
    }

    /** Дописывает поля вершины, которые нужны формату сущностей. */
    private record Full(VertexConsumer out) implements VertexConsumer {
        @Override public VertexConsumer addVertex(float x, float y, float z) { out.addVertex(x, y, z); return this; }
        @Override public VertexConsumer setColor(int r, int g, int b, int a) {
            out.setColor(r, g, b, a).setUv(0.5f, 0.5f).setOverlay(OverlayTexture.NO_OVERLAY)
                    .setLight(0xF000F0).setNormal(0, 1, 0);
            return this;
        }
        @Override public VertexConsumer setUv(float u, float v) { return this; }
        @Override public VertexConsumer setUv1(int u, int v) { return this; }
        @Override public VertexConsumer setUv2(int u, int v) { return this; }
        @Override public VertexConsumer setNormal(float x, float y, float z) { return this; }
    }
}

## Source: DomainRender.java

### java/com/example/riftlord/DomainRender.java (7860 bytes)

package com.example.riftlord;

import com.mojang.blaze3d.vertex.VertexConsumer;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.world.phys.Vec3;
import org.joml.Matrix4f;

/** Купол, трещины, красное солнце, ударная волна и частицы: всё рисуется на клиенте. */
final class DomainRender {
    private static final double R = CrimsonDimension.RADIUS;

    static void draw(Matrix4f m, Vec3 c, float age) {
        Minecraft mc = Minecraft.getInstance();
        var buffers = mc.renderBuffers().bufferSource();
        double rise = smooth((age - 48.0) / 62.0);
        if (rise > 0) {
            VertexConsumer dark = Fx.dark(buffers);
            for (int i = 0; i < 40; i++)
                for (int j = 0; j < 12; j++) {
                    double a0 = i * Math.PI / 20, a1 = (i + 1) * Math.PI / 20;
                    double b0 = j * Math.PI / 24 * rise, b1 = (j + 1) * Math.PI / 24 * rise;
                    quad(dark, m, dome(c, a0, b0, R), dome(c, a1, b0, R), dome(c, a1, b1, R), dome(c, a0, b1, R),
                            14, 2, 6, 238);
                }
            Fx.end(buffers);
        }
        VertexConsumer glow = Fx.glow(buffers);
        int pulse = (int) (170 + 60 * Math.sin(age * 0.12));
        // трещины на куполе
        for (int s = 0; s < 10 && rise > 0; s++) {
            Vec3 last = dome(c, s * Math.PI / 5, 0, R - 0.3);
            for (int k = 1; k <= 14; k++) {
                double b = k * Math.PI / 32 * rise;
                Vec3 next = dome(c, s * Math.PI / 5 + Math.sin(k * 2.3 + s) * 0.09, b, R - 0.3);
                line(glow, m, last, next, new Vec3(0, 0, 0.0).add(next.subtract(c).cross(next.subtract(last)).normalize()),
                        0.22, 210, 8, 24, pulse);
                last = next;
            }
        }
        // светящиеся трещины на полу разбегаются от центра
        double spread = Math.min(1, age / 110.0) * (R - 1);
        for (int s = 0; s < 8; s++) {
            Vec3 last = c.add(0, 0.04, 0);
            for (double d = 3; d <= spread; d += 3) {
                double a = s * Math.PI / 4 + Math.sin(d * 0.7 + s) * 0.07;
                Vec3 next = c.add(Math.cos(a) * d, 0.04, Math.sin(a) * d);
                Vec3 side = next.subtract(last).cross(new Vec3(0, 1, 0)).normalize();
                line(glow, m, last, next, side, 0.14, 255, 20, 30, pulse);
                last = next;
            }
        }
        // ударная волна при запечатывании
        float wave = (age - 104) / 16f;
        if (wave >= 0 && wave < 1) ring(glow, m, c.add(0, 0.6, 0), R * wave, 2.5, (int) (255 * (1 - wave)));
        // красное солнце в зените
        if (rise >= 1) {
            Vec3 top = c.add(0, R - 4, 0);
            for (int i = 0; i < 32; i++) {
                double a0 = i * Math.PI / 16, a1 = (i + 1) * Math.PI / 16;
                Vec3 p0 = top.add(Math.cos(a0) * 7, 0, Math.sin(a0) * 7);
                Vec3 p1 = top.add(Math.cos(a1) * 7, 0, Math.sin(a1) * 7);
                quad(glow, m, top, p0, p1, top, 230, 25, 25, 200);
            }
            ring(glow, m, top, 8 + Math.sin(age * 0.08), 0.6, 160);
        }
        // вращающиеся кольца рун на полу
        if (age > 60) {
            for (int k = 0; k < 3; k++) {
                double radius = 8 + k * 14, turn = age * 0.006 * (k % 2 == 0 ? 1 : -1);
                ring(glow, m, c.add(0, 0.05 + k * 0.005, 0), radius, 0.18, 150);
                ring(glow, m, c.add(0, 0.05 + k * 0.005, 0), radius + 1.2, 0.08, 120);
                for (int i = 0; i < 12 + k * 8; i++) {
                    double a = turn + i * Math.PI * 2 / (12 + k * 8);
                    Vec3 in = c.add(Math.cos(a) * radius, 0.06, Math.sin(a) * radius);
                    Vec3 out = c.add(Math.cos(a + 0.05) * (radius + 1.2), 0.06, Math.sin(a + 0.05) * (radius + 1.2));
                    line(glow, m, in, out, out.subtract(in).cross(new Vec3(0, 1, 0)).normalize(), 0.09, 255, 40, 60, 170);
                }
            }
        }
        Fx.end(buffers);
        if (rise >= 1) shards(buffers, m, c, age);
    }

    /** Огромные чёрные обломки, медленно парящие по периметру. */
    private static void shards(net.minecraft.client.renderer.MultiBufferSource.BufferSource buffers,
                               Matrix4f m, Vec3 c, float age) {
        VertexConsumer dark = Fx.dark(buffers);
        for (int i = 0; i < 14; i++) {
            double a = i * Math.PI / 7 + age * 0.0015;
            Vec3 p = c.add(Math.cos(a) * (R - 9), 9 + (i * 7) % 16 + Math.sin(age * 0.03 + i), Math.sin(a) * (R - 9));
            Vec3 up = new Vec3(Math.sin(i) * 1.2, 4 + i % 3, Math.cos(i) * 1.2);
            Vec3 side = new Vec3(-Math.sin(a), 0, Math.cos(a)).scale(1.1);
            quad(dark, m, p.add(up), p.add(side), p.subtract(up), p.subtract(side), 8, 4, 10, 255);
        }
        Fx.end(buffers);
        VertexConsumer glow = Fx.glow(buffers);
        for (int i = 0; i < 14; i++) {
            double a = i * Math.PI / 7 + age * 0.0015;
            Vec3 p = c.add(Math.cos(a) * (R - 9.2), 9 + (i * 7) % 16 + Math.sin(age * 0.03 + i), Math.sin(a) * (R - 9.2));
            Vec3 up = new Vec3(Math.sin(i) * 1.2, 4 + i % 3, Math.cos(i) * 1.2);
            line(glow, m, p.add(up), p.subtract(up), new Vec3(-Math.sin(a), 0, Math.cos(a)), 0.09, 255, 30, 55, 210);
        }
        Fx.end(buffers);
    }

    static void particles(Vec3 c) {
        var mc = Minecraft.getInstance();
        if (mc.level == null || mc.player == null || mc.player.position().distanceToSqr(c) > R * R) return;
        var random = mc.level.random;
        for (int i = 0; i < 6; i++) {
            double x = mc.player.getX() + (random.nextDouble() - 0.5) * 24;
            double z = mc.player.getZ() + (random.nextDouble() - 0.5) * 24;
            mc.level.addParticle(ParticleTypes.ASH, x, c.y + 2 + random.nextDouble() * 10, z, 0, -0.04, 0);
            if (i % 2 == 0)
                mc.level.addParticle(CrimsonDimension.scarletDust(0.8f), x, c.y + 0.2, z, 0, 0.08, 0);
        }
    }

    private static double smooth(double value) {
        double x = Math.max(0.0, Math.min(1.0, value));
        return x * x * (3.0 - 2.0 * x);
    }

    private static Vec3 dome(Vec3 c, double a, double b, double r) {
        return c.add(Math.cos(b) * Math.cos(a) * r, Math.sin(b) * r, Math.cos(b) * Math.sin(a) * r);
    }

    static void ring(VertexConsumer vc, Matrix4f m, Vec3 c, double r, double width, int alpha) {
        for (int i = 0; i < 64; i++) {
            double a0 = i * Math.PI / 32, a1 = (i + 1) * Math.PI / 32;
            quad(vc, m, c.add(Math.cos(a0) * r, 0, Math.sin(a0) * r), c.add(Math.cos(a1) * r, 0, Math.sin(a1) * r),
                    c.add(Math.cos(a1) * (r + width), 0, Math.sin(a1) * (r + width)),
                    c.add(Math.cos(a0) * (r + width), 0, Math.sin(a0) * (r + width)), 255, 30, 40, alpha);
        }
    }

    static void line(VertexConsumer vc, Matrix4f m, Vec3 a, Vec3 b, Vec3 side, double w,
                     int r, int g, int bl, int alpha) {
        Vec3 o = side.scale(w);
        quad(vc, m, a.subtract(o), a.add(o), b.add(o), b.subtract(o), r, g, bl, alpha);
    }

    /** Квад с обеих сторон. */
    static void quad(VertexConsumer vc, Matrix4f m, Vec3 a, Vec3 b, Vec3 c, Vec3 d,
                     int r, int g, int bl, int alpha) {
        for (Vec3 v : new Vec3[]{a, b, c, d, d, c, b, a})
            vc.addVertex(m, (float) v.x, (float) v.y, (float) v.z).setColor(r, g, bl, alpha);
    }
}

## Source: WolfGravestoneItem.java

### java/com/example/riftlord/WolfGravestoneItem.java (392 bytes)

package com.example.riftlord;

import net.minecraft.world.item.Item;
import net.minecraft.world.item.SwordItem;
import net.minecraft.world.item.Tiers;

final class WolfGravestoneItem extends SwordItem {
    WolfGravestoneItem(Item.Properties properties) {
        super(Tiers.NETHERITE, properties.attributes(
                SwordItem.createAttributes(Tiers.NETHERITE, 4, -2.55F)));
    }
}

## Source: AbyssalAbilityManager.java

### java/com/example/riftlord/AbyssalAbilityManager.java (32680 bytes)

package com.example.riftlord;

import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.projectile.Projectile;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.phys.Vec3;

import java.util.ArrayList;
import java.util.ArrayDeque;
import java.util.Deque;
import java.util.Iterator;
import java.util.HashMap;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.UUID;

final class AbyssalAbilityManager {
    private static final int PORTAL_COUNT = 8;
    private static final int MAX_DURATION = 600; // 30 seconds in the Reverse.
    private static final int COOLDOWN = 900;     // 45 seconds after the effect ends.
    private static final double PORTAL_RING = 5.25;
    private static final double BARRIER_RADIUS = 7.0;
    private static final int FLIGHT_TICKS = 8;
    private static final float BLADE_DAMAGE = 5.0F; // One portal click = one balanced blade strike.

    private static final Map<UUID, State> ACTIVE = new HashMap<>();
    private static final Map<UUID, Long> READY_AT = new HashMap<>();

    private static final int ECHO_COUNT = 6;
    private static final int ECHO_DELAY_TICKS = 5;
    private static final int ECHO_FOLLOW_SPACING_TICKS = 5;
    private static final int ECHO_TRAIL_LENGTH = ECHO_DELAY_TICKS + (ECHO_COUNT - 1) * ECHO_FOLLOW_SPACING_TICKS;
    private static final int ECHO_STRIKE_INTERVAL_TICKS = 6;
    private static final int ECHO_ATTACK_TICKS = 5;
    private static final int ECHO_BASE_DURATION = 1000; // 50 seconds (+20 seconds).
    private static final int ECHO_CORE_DURATION = 1080; // 54 seconds (+20 seconds).
    private static final int ECHO_BASE_COOLDOWN = 700;
    private static final int ECHO_CORE_COOLDOWN = 900;
    private static final Map<UUID, EchoState> ECHOES = new HashMap<>();
    private static final Map<UUID, Long> ECHO_READY_AT = new HashMap<>();
    private static final Set<UUID> ECHO_REPLAYING = new HashSet<>();

    private record EchoPose(Vec3 position, float yaw, float pitch) {}
    private record EchoStrike(int targetId, UUID targetUuid, float damage, long dueTick, int echoIndex) {}

    private static final class EchoState {
        final ServerPlayer owner;
        final ServerLevel level;
        final List<RiftEchoEntity> echoes;
        final long endTick;
        final int maxStrikes;
        final float damageScale;
        final float damageCap;
        final boolean coreEmpowered;
        final Deque<EchoPose> trail = new ArrayDeque<>();
        final List<EchoStrike> strikes = new ArrayList<>();
        final long[] attackUntil;
        final Vec3[] attackStart;
        final Vec3[] attackEnd;
        int recorded;

        EchoState(ServerPlayer owner, ServerLevel level, List<RiftEchoEntity> echoes,
                  long endTick, boolean coreEmpowered) {
            this.owner = owner;
            this.level = level;
            this.echoes = List.copyOf(echoes);
            this.endTick = endTick;
            this.coreEmpowered = coreEmpowered;
            this.maxStrikes = coreEmpowered ? 10 : 6;
            this.damageScale = coreEmpowered ? 0.60F : 0.40F;
            this.damageCap = coreEmpowered ? 12.0F : 8.0F;
            this.attackUntil = new long[echoes.size()];
            this.attackStart = new Vec3[echoes.size()];
            this.attackEnd = new Vec3[echoes.size()];
        }
    }

    private static final class Flight {
        final RiftWolfRift blade;
        final Vec3 from;
        final Vec3 to;
        final Set<UUID> hit = new HashSet<>();
        int age;
        Flight(RiftWolfRift blade, Vec3 from, Vec3 to) { this.blade = blade; this.from = from; this.to = to; }
    }

    private static final class State {
        final ServerPlayer owner;
        final ServerLevel level;
        final LivingEntity target;
        final Vec3 center;
        final boolean wasInvisible;
        final RiftWolfRift[] portals = new RiftWolfRift[PORTAL_COUNT];
        final boolean[] used = new boolean[PORTAL_COUNT];
        final long started;
        Flight flight;
        State(ServerPlayer owner, ServerLevel level, LivingEntity target, Vec3 center) {
            this.owner = owner; this.level = level; this.target = target; this.center = center;
            this.wasInvisible = owner.isInvisible(); this.started = level.getGameTime();
        }
    }

    private AbyssalAbilityManager() {}

    static void init() {
        net.neoforged.neoforge.common.NeoForge.EVENT_BUS.addListener(
                (net.neoforged.neoforge.event.entity.living.LivingIncomingDamageEvent event)
                        -> recordEchoStrike(event));
    }

    static boolean fullSet(Player p) {
        return p.getItemBySlot(EquipmentSlot.HEAD).is(RiftLord.ABYSSAL_HELMET.get())
                && p.getItemBySlot(EquipmentSlot.CHEST).is(RiftLord.ABYSSAL_ARMOR.get(0).get())
                && p.getItemBySlot(EquipmentSlot.LEGS).is(RiftLord.ABYSSAL_ARMOR.get(1).get())
                && p.getItemBySlot(EquipmentSlot.FEET).is(RiftLord.ABYSSAL_ARMOR.get(2).get());
    }

    static void handle(Player player, int action, int portalEntityId) {
        if (!(player instanceof ServerPlayer owner) || !(owner.level() instanceof ServerLevel level)) return;
        State active = ACTIVE.get(owner.getUUID());
        if (action == 0) {
            if (active != null) {
                finish(active, "Ты покинул Изнанку.");
            } else {
                begin(owner, level);
            }
        } else if (action == 1) {
            choosePortal(owner, active, portalEntityId);
        } else if (action == 2) {
            beginEcho(owner);
        } else if (action == 3) {
            Abilities.useCollapse(owner);
        }
    }

    private static void begin(ServerPlayer owner, ServerLevel level) {
        if (!owner.isAlive() || owner.isSpectator() || !fullSet(owner)) {
            owner.displayClientMessage(Component.literal("Для этой способности нужен полный комплект Бездны."), true);
            return;
        }
        long now = level.getGameTime();
        long ready = READY_AT.getOrDefault(owner.getUUID(), 0L);
        if (now < ready) {
            owner.displayClientMessage(Component.literal("Изнанка восстанавливается: "
                    + Math.max(1, (ready - now + 19) / 20) + " сек."), true);
            return;
        }
        LivingEntity target = findTarget(owner, level);
        if (target == null) {
            owner.displayClientMessage(Component.literal("Наведи прицел на живую цель в пределах 24 блоков."), true);
            return;
        }

        Vec3 center = target.position();
        State state = new State(owner, level, target, center);
        ACTIVE.put(owner.getUUID(), state);
        SpatialInstability.add(owner);
        owner.setInvisible(true);
        for (int i = 0; i < PORTAL_COUNT; i++) {
            double angle = (Math.PI * 2.0 * i) / PORTAL_COUNT;
            double x = center.x + Math.cos(angle) * PORTAL_RING;
            double z = center.z + Math.sin(angle) * PORTAL_RING;
            double y = target.getY() + Math.max(0.8, target.getBbHeight() * 0.55);
            RiftWolfRift portal = RiftLord.RIFT_WOLF_RIFT.get().create(level);
            if (portal == null) continue;
            portal.setVisualType(RiftWolfRift.TYPE_ABYSSAL);
            portal.setLifetime(MAX_DURATION + 24);
            portal.setAbyssalPortal(owner.getId(), i);
            portal.moveTo(x, y, z, (float)Math.toDegrees(angle) - 90.0F, 0.0F);
            portal.setNoGravity(true);
            portal.setInvulnerable(true);
            if (level.addFreshEntity(portal)) state.portals[i] = portal;
        }
        for (RiftWolfRift portal : state.portals) {
            if (portal == null) {
                finish(state, "Не удалось сомкнуть барьер разломов.");
                return;
            }
        }
        level.playSound(null, owner.blockPosition(), SoundEvents.RESPAWN_ANCHOR_CHARGE,
                SoundSource.PLAYERS, 0.8F, 0.55F);
        level.playSound(null, target.blockPosition(), SoundEvents.END_PORTAL_SPAWN,
                SoundSource.PLAYERS, 0.8F, 0.75F);
        owner.displayClientMessage(Component.literal("Изнанка раскрыта. Нажми ПКМ по любому разлому — меч вылетит из него прямо к цели."), true);
    }

    private static Vec3 echoPosition(Vec3 origin, float yaw, int index) {
        Vec3 forward = Vec3.directionFromRotation(0.0F, yaw).normalize();
        // No lateral offsets: each afterimage occupies the same trail, one behind another.
        double back = 0.75 + index * 0.36;
        return origin.subtract(forward.scale(back));
    }

    private static void beginEcho(ServerPlayer owner) {
        if (!owner.isAlive() || owner.isSpectator() || !fullSet(owner)) {
            owner.displayClientMessage(Component.literal("Для Эха разлома нужен полный комплект Брони Бездны."), true);
            return;
        }
        EchoState activeEcho = ECHOES.get(owner.getUUID());
        if (activeEcho != null) {
            finishEcho(activeEcho, "Эхо разлома рассеялось по твоему приказу.");
            return;
        }

        ServerLevel level = owner.serverLevel();
        long now = level.getGameTime();
        long ready = ECHO_READY_AT.getOrDefault(owner.getUUID(), 0L);
        if (now < ready) {
            owner.displayClientMessage(Component.literal("Эхо разлома восстанавливается: "
                    + Math.max(1, (ready - now + 19) / 20) + " сек."), true);
            return;
        }

        boolean coreEmpowered = RiftGear.equippedArtifact(owner, RiftLord.RIFT_CORE.get());
        List<RiftEchoEntity> echoes = new ArrayList<>(ECHO_COUNT);
        for (int i = 0; i < ECHO_COUNT; i++) {
            RiftEchoEntity echo = RiftLord.RIFT_ECHO.get().create(level);
            if (echo == null) {
                for (RiftEchoEntity spawned : echoes) spawned.discard();
                owner.displayClientMessage(Component.literal("Не удалось открыть всю цепочку Эха разлома."), true);
                return;
            }

            Vec3 spawn = echoPosition(owner.position(), owner.getYRot(), i);
            echo.moveTo(spawn.x, spawn.y, spawn.z, owner.getYRot(), owner.getXRot());
            echo.setYHeadRot(owner.getYRot());
            echo.setYBodyRot(owner.getYRot());
            echo.setNoAi(true);
            echo.setNoGravity(true);
            echo.setSilent(true);
            echo.setInvulnerable(true);
            echo.noPhysics = true;
            if (!level.addFreshEntity(echo)) {
                echo.discard();
                for (RiftEchoEntity spawned : echoes) spawned.discard();
                owner.displayClientMessage(Component.literal("Не удалось закрепить цепочку Эха в пространстве."), true);
                return;
            }
            echoes.add(echo);
        }

        int duration = coreEmpowered ? ECHO_CORE_DURATION : ECHO_BASE_DURATION;
        ECHO_READY_AT.put(owner.getUUID(), now + (coreEmpowered ? ECHO_CORE_COOLDOWN : ECHO_BASE_COOLDOWN));
        EchoState state = new EchoState(owner, level, echoes, now + duration, coreEmpowered);
        for (int i = 0; i <= ECHO_TRAIL_LENGTH; i++)
            state.trail.addLast(new EchoPose(owner.position(), owner.getYRot(), owner.getXRot()));
        ECHOES.put(owner.getUUID(), state);
        SpatialInstability.add(owner);
        for (RiftEchoEntity echo : echoes) {
            level.sendParticles(ParticleTypes.REVERSE_PORTAL,
                    echo.getX(), echo.getY() + 0.9, echo.getZ(), 18, 0.28, 0.55, 0.28, 0.045);
        }
        level.playSound(null, owner.blockPosition(), SoundEvents.END_PORTAL_SPAWN,
                SoundSource.PLAYERS, 0.70F, coreEmpowered ? 0.72F : 0.90F);
        owner.displayClientMessage(Component.literal(coreEmpowered
                ? "Эхо усилено Ядром: 54 секунды, 6 копий цепочкой, удары по очереди."
                : "Эхо разлома открыто: 50 секунд, 6 копий цепочкой, удары по очереди."), true);
    }

    private static void recordEchoStrike(
            net.neoforged.neoforge.event.entity.living.LivingIncomingDamageEvent event) {
        Entity source = event.getSource().getEntity();
        ServerPlayer owner = source instanceof ServerPlayer player ? player : null;
        if (owner == null && event.getSource().getDirectEntity() instanceof Projectile projectile
                && projectile.getOwner() instanceof ServerPlayer player) owner = player;
        if (owner == null || ECHO_REPLAYING.contains(owner.getUUID())) return;

        EchoState state = ECHOES.get(owner.getUUID());
        if (state == null || state.owner != owner || state.level != owner.level()
                || !owner.isAlive() || !fullSet(owner) || state.recorded >= state.maxStrikes) return;

        LivingEntity victim = event.getEntity();
        if (victim == owner || !victim.isAlive() || victim.level() != state.level
                || victim.isAlliedTo(owner) || event.getAmount() < 0.75F) return;

        float recordedDamage = Math.min(event.getAmount(), 32.0F);
        long due = state.level.getGameTime() + ECHO_DELAY_TICKS;
        for (int i = 0; i < state.echoes.size(); i++) {
            state.strikes.add(new EchoStrike(victim.getId(), victim.getUUID(),
                    recordedDamage, due + i * ECHO_STRIKE_INTERVAL_TICKS, i));
            RiftEchoEntity echo = state.echoes.get(i);
            state.level.sendParticles(ParticleTypes.REVERSE_PORTAL,
                    echo.getX(), echo.getY() + 1.0, echo.getZ(),
                    3, 0.12, 0.35, 0.12, 0.025);
        }
        state.recorded++;
    }

    private static void tickEcho(Player player) {
        EchoState state = ECHOES.get(player.getUUID());
        if (state == null) return;
        if (!(player instanceof ServerPlayer owner) || owner != state.owner
                || !owner.isAlive() || owner.isSpectator() || owner.level() != state.level
                || !fullSet(owner) || state.echoes.isEmpty()
                || state.echoes.stream().anyMatch(Entity::isRemoved)) {
            finishEcho(state, "Эхо разлома рассеялось.");
            return;
        }

        state.trail.addLast(new EchoPose(owner.position(), owner.getYRot(), owner.getXRot()));
        while (state.trail.size() > ECHO_TRAIL_LENGTH + 1) state.trail.removeFirst();
        EchoPose[] poses = state.trail.toArray(new EchoPose[0]);
        long now = state.level.getGameTime();
        for (int i = 0; i < state.echoes.size(); i++) {
            RiftEchoEntity echo = state.echoes.get(i);
            int delay = ECHO_DELAY_TICKS + i * ECHO_FOLLOW_SPACING_TICKS;
            EchoPose delayed = poses[Math.max(0, poses.length - 1 - delay)];
            Vec3 following = echoPosition(delayed.position(), delayed.yaw(), i);
            Vec3 position = following;
            if (state.attackUntil[i] > now && state.attackStart[i] != null && state.attackEnd[i] != null) {
                float progress = 1.0F - (float)(state.attackUntil[i] - now) / ECHO_ATTACK_TICKS;
                progress = Math.max(0.0F, Math.min(1.0F, progress));
                float arc = (float)Math.sin(progress * Math.PI) * 0.38F;
                position = state.attackStart[i].lerp(state.attackEnd[i], progress).add(0.0, arc, 0.0);
            }
            echo.moveTo(position.x, position.y, position.z, delayed.yaw(), delayed.pitch());
            echo.setYHeadRot(delayed.yaw());
            echo.setYBodyRot(delayed.yaw());
            echo.setDeltaMovement(Vec3.ZERO);
            echo.setNoGravity(true);
            echo.noPhysics = true;
        }

        Iterator<EchoStrike> iterator = state.strikes.iterator();
        while (iterator.hasNext()) {
            EchoStrike strike = iterator.next();
            if (strike.dueTick() > now) continue;
            Entity entity = state.level.getEntity(strike.targetId());
            if (entity instanceof LivingEntity victim && victim.isAlive()
                    && victim.getUUID().equals(strike.targetUuid()) && victim != owner
                    && !victim.isAlliedTo(owner)) {
                float replayDamage = Math.min(strike.damage() * state.damageScale, state.damageCap);
                RiftEchoEntity attackingEcho = state.echoes.get(strike.echoIndex());
                int echoIndex = strike.echoIndex();
                state.attackStart[echoIndex] = attackingEcho.position();
                Vec3 towardVictim = victim.position().subtract(attackingEcho.position());
                Vec3 attackDirection = towardVictim.lengthSqr() < 1.0E-5
                        ? Vec3.directionFromRotation(0.0F, attackingEcho.getYRot())
                        : towardVictim.normalize();
                state.attackEnd[echoIndex] = victim.position().add(0.0, victim.getBbHeight() * 0.45, 0.0)
                        .subtract(attackDirection.scale(0.72));
                state.attackUntil[echoIndex] = now + ECHO_ATTACK_TICKS;
                ECHO_REPLAYING.add(owner.getUUID());
                boolean hit;
                try {
                    victim.invulnerableTime = 0;
                    hit = victim.hurt(state.level.damageSources().playerAttack(owner), replayDamage);
                } finally {
                    ECHO_REPLAYING.remove(owner.getUUID());
                }
                if (hit) {
                    state.level.sendParticles(ParticleTypes.REVERSE_PORTAL,
                            victim.getX(), victim.getY(0.55), victim.getZ(),
                            18, 0.24, 0.34, 0.24, 0.045);
                    state.level.sendParticles(ParticleTypes.CRIT,
                            victim.getX(), victim.getY(0.55), victim.getZ(),
                            8, 0.18, 0.26, 0.18, 0.11);
                    state.level.sendParticles(ParticleTypes.REVERSE_PORTAL,
                            attackingEcho.getX(), attackingEcho.getY() + 0.9, attackingEcho.getZ(),
                            10, 0.18, 0.32, 0.18, 0.035);
                    state.level.playSound(null, victim.blockPosition(), SoundEvents.ENDERMAN_HURT,
                            SoundSource.PLAYERS, 0.42F, 1.45F);
                }
            }
            iterator.remove();
        }

        if ((now % 3L) == 0L) {
            for (RiftEchoEntity echo : state.echoes) {
                state.level.sendParticles(ParticleTypes.REVERSE_PORTAL,
                        echo.getX(), echo.getY() + 0.85, echo.getZ(),
                        3, 0.20, 0.55, 0.20, 0.018);
            }
        }
        if (now >= state.endTick && state.strikes.isEmpty())
            finishEcho(state, "Эхо разлома завершило повтор твоих ударов.");
    }

    private static void finishEcho(EchoState state, String message) {
        ECHOES.remove(state.owner.getUUID());
        state.strikes.clear();
        for (RiftEchoEntity echo : state.echoes)
            if (!echo.isRemoved()) echo.discard();
        if (state.owner.isAlive()) state.owner.displayClientMessage(Component.literal(message), true);
        state.level.sendParticles(ParticleTypes.REVERSE_PORTAL,
                state.owner.getX(), state.owner.getY() + 0.9, state.owner.getZ(),
                22, 0.35, 0.65, 0.35, 0.055);
        state.level.playSound(null, state.owner.blockPosition(), SoundEvents.ENDERMAN_TELEPORT,
                SoundSource.PLAYERS, 0.62F, 0.72F);
    }

    private static LivingEntity findTarget(ServerPlayer owner, ServerLevel level) {
        Vec3 from = owner.getEyePosition();
        Vec3 direction = owner.getLookAngle();
        Vec3 to = from.add(direction.scale(24.0));
        AABB search = owner.getBoundingBox().expandTowards(direction.scale(24.0)).inflate(1.4);
        LivingEntity best = null;
        Vec3 bestHit = null;
        double bestDistance = Double.MAX_VALUE;
        for (LivingEntity candidate : level.getEntitiesOfClass(LivingEntity.class, search,
                e -> e != owner && e.isAlive() && !e.isSpectator() && !e.isAlliedTo(owner))) {
            var hit = candidate.getBoundingBox().inflate(0.28).clip(from, to);
            if (hit.isEmpty()) continue;
            double distance = from.distanceToSqr(hit.get());
            if (distance < bestDistance) { bestDistance = distance; best = candidate; bestHit = hit.get(); }
        }
        if (best == null) return null;
        BlockHitResult block = level.clip(new ClipContext(from, to,
                ClipContext.Block.COLLIDER, ClipContext.Fluid.NONE, owner));
        if (block.getType() != net.minecraft.world.phys.HitResult.Type.MISS && from.distanceToSqr(block.getLocation()) + 0.01 < bestDistance)
            return null;
        return best;
    }

    private static void choosePortal(ServerPlayer owner, State state, int entityId) {
        if (state == null || state.owner != owner || state.level != owner.level() || !owner.isInvisible()) {
            owner.displayClientMessage(Component.literal("Использовать разломы можно только находясь в Изнанке."), true);
            return;
        }
        if (state.flight != null) {
            owner.displayClientMessage(Component.literal("Меч ещё летит. Дождись завершения удара."), true);
            return;
        }
        if (entityId < 0 || !(state.level.getEntity(entityId) instanceof RiftWolfRift portal)
                || portal.getVisualType() != RiftWolfRift.TYPE_ABYSSAL
                || portal.getAbyssalOwner() != owner.getId()) {
            owner.displayClientMessage(Component.literal("Наведи прицел на один из восьми разломов и нажми ПКМ."), true);
            return;
        }
        int index = portal.getPortalIndex();
        if (index < 0 || index >= PORTAL_COUNT || state.portals[index] != portal) {
            owner.displayClientMessage(Component.literal("Этот разлом больше не связан с твоей Изнанкой."), true);
            return;
        }
        if (state.used[index]) {
            owner.displayClientMessage(Component.literal("Этот разлом уже использован. Выбери другой."), true);
            return;
        }
        if (!launchBlade(state, index)) {
            owner.displayClientMessage(Component.literal("Не удалось открыть траекторию меча. Попробуй другой разлом."), true);
            return;
        }
        state.used[index] = true;
        portal.setAbyssalState(true, false);
        owner.displayClientMessage(Component.literal("Разлом выстрелил мечом прямо в цель!"), true);
    }

    private static void orientBlade(RiftWolfRift blade, Vec3 direction) {
        Vec3 dir = direction.normalize();
        float yaw = (float) Math.toDegrees(Math.atan2(-dir.x, dir.z));
        float pitch = (float) -Math.toDegrees(Math.atan2(dir.y,
                Math.sqrt(dir.x * dir.x + dir.z * dir.z)));
        blade.setYRot(yaw);
        blade.setXRot(pitch);
    }

    private static Vec3 portalCenter(RiftWolfRift portal) {
        // RiftWolfRiftRenderer draws the Abyssal portal quad at y + 1.62.
        return portal.position().add(0.0, 1.62, 0.0);
    }

    private static boolean launchBlade(State state, int entry) {
        RiftWolfRift portal = state.portals[entry];
        if (portal == null || !portal.isAlive() || state.target == null || !state.target.isAlive()) return false;

        Vec3 from = portalCenter(portal);
        Vec3 to = state.target.position().add(0.0,
                Math.max(0.8, state.target.getBbHeight() * 0.55), 0.0);
        Vec3 direction = to.subtract(from);
        if (direction.lengthSqr() < 1.0E-5) return false;

        RiftWolfRift blade = RiftLord.RIFT_WOLF_RIFT.get().create(state.level);
        if (blade == null) return false;
        blade.setVisualType(RiftWolfRift.TYPE_ABYSSAL_BLADE);
        blade.setLifetime(FLIGHT_TICKS + 4);
        blade.setNoGravity(true);
        blade.setInvulnerable(true);
        blade.moveTo(from.x, from.y, from.z, 0.0F, 0.0F);
        orientBlade(blade, direction);
        if (!state.level.addFreshEntity(blade)) return false;

        state.flight = new Flight(blade, from, to);
        state.level.playSound(null, BlockPos.containing(from), SoundEvents.TRIDENT_THROW.value(),
                SoundSource.PLAYERS, 0.9F, 0.72F);
        state.level.sendParticles(ParticleTypes.REVERSE_PORTAL, from.x, from.y, from.z,
                28, 0.25, 0.30, 0.25, 0.06);
        return true;
    }

    static void tick(Player player) {
        if (player.level().isClientSide) return;
        tickEcho(player);
        State state = ACTIVE.get(player.getUUID());
        if (state == null) return;
        if (!(player instanceof ServerPlayer owner) || owner != state.owner || !owner.isAlive()
                || owner.isSpectator() || owner.level() != state.level || !fullSet(owner)) {
            finish(state, "Изнанка схлопнулась.");
            return;
        }
        LivingEntity target = state.target;
        if (target == null || !target.isAlive() || target.level() != state.level) {
            finish(state, "Цель уничтожена — Изнанка закрывается.");
            return;
        }
        double dx = target.getX() - state.center.x;
        double dz = target.getZ() - state.center.z;
        double dy = Math.abs(target.getY() - state.center.y);
        double radial = Math.sqrt(dx * dx + dz * dz);
        if (radial > BARRIER_RADIUS || dy > 5.0) {
            finish(state, "Цель вырвалась из барьера разломов!");
            return;
        }
        // The portals form a soft spatial cage: movement is resisted near the rim,
        // but a sufficiently strong target can still break free and end the skill.
        if (radial > 5.55 && radial > 0.001) {
            Vec3 inward = new Vec3(-dx / radial, 0.0, -dz / radial);
            target.setDeltaMovement(target.getDeltaMovement().add(inward.scale(0.13)));
            target.hurtMarked = true;
        }
        long elapsed = state.level.getGameTime() - state.started;
        if (elapsed >= MAX_DURATION) {
            finish(state, "Время Изнанки истекло.");
            return;
        }
        if ((elapsed % 4) == 0) {
            for (RiftWolfRift rift : state.portals) {
                if (rift == null || !rift.isAlive()) continue;
                state.level.sendParticles(ParticleTypes.REVERSE_PORTAL,
                        rift.getX(), rift.getY() + 1.2, rift.getZ(), 3, 0.18, 0.32, 0.18, 0.02);
            }
            state.level.sendParticles(ParticleTypes.PORTAL, owner.getX(), owner.getY() + 1.0, owner.getZ(),
                    2, 0.25, 0.55, 0.25, 0.02);
        }
        tickFlight(state);
        boolean allUsed = true;
        for (boolean used : state.used) if (!used) { allUsed = false; break; }
        if (allUsed && state.flight == null) finish(state, "Все разломы исчерпаны. Изнанка закрывается.");
    }

    private static void tickFlight(State state) {
        Flight f = state.flight;
        if (f == null) return;
        if (f.blade.isRemoved()) { state.flight = null; return; }
        f.age++;
        double t = Math.min(1.0, f.age / (double)FLIGHT_TICKS);
        Vec3 next = f.from.lerp(f.to, t);
        Vec3 last = f.from.lerp(f.to, Math.max(0.0, (f.age - 1) / (double)FLIGHT_TICKS));
        Vec3 dir = f.to.subtract(f.from).normalize();
        float yaw = (float) Math.toDegrees(Math.atan2(-dir.x, dir.z));
        float pitch = (float) -Math.toDegrees(Math.atan2(dir.y,
                Math.sqrt(dir.x * dir.x + dir.z * dir.z)));
        f.blade.moveTo(next.x, next.y, next.z, yaw, pitch);
        AABB swept = new AABB(last, next).inflate(0.62);
        for (LivingEntity victim : state.level.getEntitiesOfClass(LivingEntity.class, swept,
                e -> e != state.owner && e.isAlive() && !e.isAlliedTo(state.owner))) {
            if (!f.hit.add(victim.getUUID())) continue;
            victim.invulnerableTime = 0;
            victim.hurt(state.level.damageSources().playerAttack(state.owner), BLADE_DAMAGE);
            Vec3 push = dir.scale(0.34).add(0.0, 0.12, 0.0);
            victim.setDeltaMovement(victim.getDeltaMovement().add(push));
            victim.hurtMarked = true;
            state.level.sendParticles(ParticleTypes.CRIT, victim.getX(), victim.getY(0.55), victim.getZ(),
                    16, 0.26, 0.38, 0.26, 0.18);
            state.level.sendParticles(ParticleTypes.REVERSE_PORTAL, victim.getX(), victim.getY(0.55), victim.getZ(),
                    12, 0.22, 0.30, 0.22, 0.05);
        }
        if ((f.age % 2) == 0) state.level.sendParticles(ParticleTypes.REVERSE_PORTAL,
                next.x, next.y, next.z, 7, 0.12, 0.12, 0.12, 0.04);
        if (f.age >= FLIGHT_TICKS) {
            f.blade.discard();
            state.flight = null;
            state.level.playSound(null, BlockPos.containing(f.to), SoundEvents.ENDERMAN_TELEPORT,
                    SoundSource.PLAYERS, 0.65F, 0.8F);
            state.level.sendParticles(ParticleTypes.REVERSE_PORTAL, f.to.x, f.to.y, f.to.z,
                    24, 0.24, 0.30, 0.24, 0.05);
            state.owner.displayClientMessage(Component.literal("Меч прошил цель. Можешь запустить следующий из оставшихся разломов."), true);
        }
    }

    private static void finish(State state, String message) {
        ACTIVE.remove(state.owner.getUUID());
        for (RiftWolfRift portal : state.portals)
            if (portal != null && !portal.isRemoved()) portal.discard();
        if (state.flight != null && !state.flight.blade.isRemoved()) state.flight.blade.discard();
        state.owner.setInvisible(state.wasInvisible);
        READY_AT.put(state.owner.getUUID(), state.level.getGameTime() + COOLDOWN);
        if (state.owner.isAlive()) state.owner.displayClientMessage(Component.literal(message), true);
        state.level.playSound(null, state.owner.blockPosition(), SoundEvents.RESPAWN_ANCHOR_DEPLETE.value(),
                SoundSource.PLAYERS, 0.7F, 0.75F);
    }

    static void forget(Player player) {
        UUID id = player.getUUID();
        State state = ACTIVE.get(id);
        if (state != null) finish(state, "Изнанка закрылась после выхода из мира.");
        EchoState echo = ECHOES.get(id);
        if (echo != null) finishEcho(echo, "Эхо разлома исчезло после выхода из мира.");
        READY_AT.remove(id);
        ECHO_READY_AT.remove(id);
    }

    static void clearLevel(ServerLevel level) {
        for (State state : new ArrayList<>(ACTIVE.values())) if (state.level == level)
            finish(state, "Изнанка закрылась.");
        for (EchoState state : new ArrayList<>(ECHOES.values())) if (state.level == level)
            finishEcho(state, "Эхо разлома рассеялось.");
    }

    static void clearAll() {
        for (State state : new ArrayList<>(ACTIVE.values())) finish(state, "Изнанка закрылась.");
        for (EchoState state : new ArrayList<>(ECHOES.values())) finishEcho(state, "Эхо разлома рассеялось.");
        ACTIVE.clear();
        ECHOES.clear();
        ECHO_REPLAYING.clear();
    }
}

## Source: Abilities.java

### java/com/example/riftlord/Abilities.java (81317 bytes)

package com.example.riftlord;

import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.Display.BlockDisplay;
import net.minecraft.world.phys.Vec3;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.LiquidBlock;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.neoforged.neoforge.network.PacketDistributor;
import org.joml.Quaternionf;
import org.joml.Vector3f;
import net.minecraft.core.BlockPos;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.FloatTag;
import net.minecraft.nbt.ListTag;
import net.minecraft.nbt.NbtUtils;
import net.minecraft.world.InteractionHand;
import net.neoforged.neoforge.common.NeoForge;
import net.neoforged.neoforge.event.level.BlockEvent;
import java.util.*;
import java.util.concurrent.ThreadLocalRandom;

final class Abilities {
    // Порядок: разрез, двойной, пространственный, территория (в тиках)
    private static final int[] COOLDOWN = {20, 60, 300, 1200, 0, 12, 900}; // 6 — Коллапс (45 секунд)
    private static final Map<UUID, long[]> READY = new HashMap<>();
    private static final Map<UUID, Domain> DOMAINS = new HashMap<>();
    private static final Map<UUID, Activation> ACTIVATIONS = new HashMap<>();
    private static final Map<UUID, CollapseActivation> COLLAPSES = new HashMap<>();
    private static final double DOMAIN_RADIUS = CrimsonDimension.RADIUS;
    private static final Map<UUID, Long> MELEE_READY = new HashMap<>();
    private record MiniHit(ServerLevel level, UUID owner, int targetId, long dueTick) {}
    private static final List<MiniHit> MINI_HITS = new ArrayList<>();
    private static final Map<UUID, Long> SCYTHE_PULL_READY = new HashMap<>();
    private static final Map<UUID, Long> SCYTHE_SLASH_READY = new HashMap<>();
    private static final List<ScythePull> SCYTHE_PULLS = new ArrayList<>();
    private static int NEXT_SCYTHE_RIFT_ID = 1_000_000;
    private static final int DOMAIN_ACTIVATION_TICKS = 120; // 6 секунд, кинематографическое раскрытие
    private static final int DOMAIN_DURATION_TICKS = 1200; // 60 секунд после активации
    private static long serverClock;

    private static final class Activation {
        final ServerLevel level;
        final Vec3 center;
        final long started;
        final List<Entity> visuals = new ArrayList<>();
        int lastShellBand = -1;
        boolean floorCreated;
        boolean islandsCreated;
        boolean pillarsCreated;
        boolean rimCreated;

        Activation(ServerLevel level, Vec3 center, long started) {
            this.level = level;
            this.center = center;
            this.started = started;
        }
    }

    private static final class CollapseDebris {
        final BlockDisplay display;
        Vec3 velocity;
        final float yawSpin;
        final float pitchSpin;
        final int maxAge;
        int age;
        boolean inward;

        CollapseDebris(BlockDisplay display, Vec3 velocity, float yawSpin, float pitchSpin,
                       int maxAge, boolean inward) {
            this.display = display;
            this.velocity = velocity;
            this.yawSpin = yawSpin;
            this.pitchSpin = pitchSpin;
            this.maxAge = maxAge;
            this.inward = inward;
        }
    }

    private static final class CollapseActivation {
        final ServerLevel level;
        final Vec3 center;
        final long started;
        final List<CollapseDebris> debris = new ArrayList<>();
        final Set<Long> debrisSources = new HashSet<>();
        boolean detonated;

        CollapseActivation(ServerLevel level, Vec3 center, long started) {
            this.level = level;
            this.center = center;
            this.started = started;
        }
    }

    private static final class Domain {
        final ServerLevel level;
        final Vec3 center;
        final long end;
        final UUID ownerId;
        final List<Entity> visuals = new ArrayList<>();
        final Set<UUID> contained = new HashSet<>();
        final List<Long> changed = new ArrayList<>();
        final Set<Long> floorPositions = new HashSet<>();
        int column;
        long lastDamageTick;
        boolean collapsing;
        long collapseStarted;

        Domain(ServerLevel level, Vec3 center, long end, Player owner) {
            this.level = level;
            this.center = center;
            this.end = end;
            this.ownerId = owner.getUUID();
            this.lastDamageTick = serverClock;
            this.contained.add(owner.getUUID());
        }
    }

    static boolean fullSet(Player p) {
        if (!p.getItemBySlot(EquipmentSlot.HEAD).is(RiftLord.HELMET.get())) return false;
        EquipmentSlot[] slots = {EquipmentSlot.CHEST, EquipmentSlot.LEGS, EquipmentSlot.FEET};
        for (int i = 0; i < slots.length; i++)
            if (!p.getItemBySlot(slots[i]).is(RiftLord.ARMOR.get(i).get())) return false;
        return true;
    }

    static void init() {
        NeoForge.EVENT_BUS.addListener((net.neoforged.neoforge.event.entity.player.AttackEntityEvent e) -> miniSlash(e));
        NeoForge.EVENT_BUS.addListener((net.neoforged.neoforge.event.entity.player.PlayerInteractEvent.RightClickItem e) -> {
            if (e.getLevel().isClientSide || e.getHand() != InteractionHand.MAIN_HAND) return;
            if (e.getItemStack().is(RiftLord.RIFT_SCYTHE.get())) {
                e.setCanceled(true);
                castScythePull(e.getEntity());
            }
        });
        // Пол арены принадлежит территории: игроки не могут разрушать его вручную.
        NeoForge.EVENT_BUS.addListener((BlockEvent.BreakEvent e) -> {
            long key = e.getPos().asLong();
            for (Domain domain : DOMAINS.values()) {
                if (domain.level == e.getLevel() && domain.floorPositions.contains(key)) {
                    e.setCanceled(true);
                    return;
                }
            }
        });
        // Не даём взрывам удалять созданный территорией пол.
        NeoForge.EVENT_BUS.addListener((net.neoforged.neoforge.event.level.ExplosionEvent.Detonate e) -> {
            e.getAffectedBlocks().removeIf(pos -> {
                long key = pos.asLong();
                for (Domain domain : DOMAINS.values()) {
                    if (domain.level == e.getLevel() && domain.floorPositions.contains(key)) return true;
                }
                return false;
            });
        });
    }

    /** Распространяем анимацию на всех игроков, которые видят владельца способности. */
    static void playPose(Player player, int animation) {
        if (!(player.level() instanceof ServerLevel level)) return;
        PacketDistributor.sendToPlayersTrackingEntityAndSelf(player,
                new PosePayload(player.getId(), animation, level.getGameTime()));
    }

    private static void miniSlash(net.neoforged.neoforge.event.entity.player.AttackEntityEvent event) {
        Player player = event.getEntity();
        if (!(player.level() instanceof ServerLevel level) || !player.isAlive()
                || !fullSet(player) || Phase.active(player) || !player.getMainHandItem().isEmpty()) return;
        if (!(event.getTarget() instanceof LivingEntity target) || target == player || !target.isAlive()) return;
        long now = level.getGameTime();
        if (now < MELEE_READY.getOrDefault(player.getUUID(), 0L)) return;
        MELEE_READY.put(player.getUUID(), now + 6L);

        Vec3 center = target.getBoundingBox().getCenter();
        Vec3 direction = player.getLookAngle().normalize();
        PacketDistributor.sendToPlayersTrackingEntityAndSelf(player,
                new MeleeSlashPayload(center, direction));
        playPose(player, 0); // короткий удар кулаком
        MINI_HITS.add(new MiniHit(level, player.getUUID(), target.getId(), now + 1L));
    }

    static void use(Player p, int id) {
        if (id == 4) { Phase.use(p); return; }
        if (id == 6) return; // Коллапс доступен только в полном комплекте Бездны.
        if (Phase.active(p)) return;
        if (id == 10) { scytheAirSlash(p); return; }
        if (id < 0 || id >= COOLDOWN.length || !p.isAlive() || p.isSpectator()) return;
        if (!(p.level() instanceof ServerLevel level) || !fullSet(p)) return;
        long now = level.getGameTime();

        // Pressing the territory key again closes an active domain, or cancels its reveal.
        if (id == 3) {
            Activation pending = ACTIVATIONS.remove(p.getUUID());
            if (pending != null) {
                PacketDistributor.sendToPlayersTrackingEntityAndSelf(p,
                        new DomainFxPayload(p.getId(), 1, pending.center.x, pending.center.y,
                                pending.center.z, level.getGameTime()));
                discardVisuals(pending.visuals);
                p.displayClientMessage(Component.literal("Алая территория отменена."), true);
                return;
            }
            Domain active = DOMAINS.get(p.getUUID());
            if (active != null) {
                if (active.level != level) {
                    DOMAINS.remove(p.getUUID());
                    clearDomain(active);
                    return;
                }
                if (!active.collapsing) {
                    active.collapsing = true;
                    active.collapseStarted = serverClock;
                    PacketDistributor.sendToPlayersTrackingEntityAndSelf(p,
                            new DomainFxPayload(p.getId(), 4, active.center.x, active.center.y,
                                    active.center.z, level.getGameTime(), 0));
                    CrimsonDimension.collapse(active.level, active.center);
                }
                p.displayClientMessage(Component.literal("Алая территория закрывается."), true);
                return;
            }
        }

        if (id == 6 && COLLAPSES.containsKey(p.getUUID())) return;

        long[] ready = READY.computeIfAbsent(p.getUUID(), u -> new long[COOLDOWN.length]);
        if (now < ready[id]) {
            long remaining = ready[id] - now;
            if (id == 2) {
                syncWorldSlashCooldown(p);
                p.displayClientMessage(Component.literal("Мировой слэш на перезарядке: "
                        + Math.max(1, (remaining + 19) / 20) + " с"), true);
            } else {
                p.displayClientMessage(Component.translatable("msg.riftlord.cooldown",
                        (remaining + 19) / 20), true);
            }
            return;
        }

        if (id == 3 && overlapsExistingDomain(level, p.position(), p.getUUID())) {
            p.displayClientMessage(Component.literal("Алая территория рядом уже активна."), true);
            return;
        }

        long cooldownTicks = RiftGear.has(p, RiftLord.RIFT_WEAVE.get())
                ? COOLDOWN[id] * 3L / 4 : COOLDOWN[id];
        ready[id] = now + cooldownTicks;
        if (id == 2) syncWorldSlashCooldown(p);
        if (id == 3) SpatialInstability.add(p);
        if (id == 0) playPose(p, 1);
        else if (id == 1) playPose(p, 2);
        else if (id == 2) playPose(p, 3);
        switch (id) {
            case 0 -> {
                launch(level, p, 22, 3.6, 2.4, 0, 12f, true, false);
            }
            case 1 -> {
                launch(level, p, 26, 3.6, 2.8, -10, 10f, true, false);
                launch(level, p, 26, 3.6, 2.8, 10, 10f, true, false);
            }
            case 2 -> {
                launch(level, p, 160, 8.0, 12.0, 0, 100f, true, true, 0);
            }
            case 3 -> {
                Activation old = ACTIVATIONS.remove(p.getUUID());
                if (old != null) discardVisuals(old.visuals);
                Activation activation = new Activation(level, p.position(), now);
                ACTIVATIONS.put(p.getUUID(), activation);
                PacketDistributor.sendToPlayersTrackingEntityAndSelf(p,
                        new DomainFxPayload(p.getId(), 0, p.getX(), p.getY(), p.getZ(), now));
            }
            case 5 -> {
                // Отдельная цепная резня: серия небольших разрезов с короткими интервалами.
                for (int i = 0; i < 7; i++) {
                    int tilt = ThreadLocalRandom.current().nextInt(-22, 23);
                    launch(level, p, 19 + ThreadLocalRandom.current().nextDouble(-2, 2),
                            5.2, 0.95 + ThreadLocalRandom.current().nextDouble(0.0, 0.45),
                            tilt, 3.5f, false, false, i * 2);
                }
                playPose(p, 1);
            }
        }
        RiftSounds.play(level, p.blockPosition(), id == 3 ? RiftSounds.DOMAIN_OPEN
                        : id == 2 ? RiftSounds.SPATIAL_CUT : RiftSounds.RIFT_SLASH,
                SoundSource.PLAYERS, id == 3 ? 0.92F : 0.78F, id == 2 ? 0.72F : 1.0F);
    }

    private static void startCollapse(ServerLevel level, Player player, long now) {
        Vec3 from = player.getEyePosition();
        Vec3 to = from.add(player.getLookAngle().scale(12.0));
        BlockHitResult hit = level.clip(new ClipContext(from, to,
                ClipContext.Block.COLLIDER, ClipContext.Fluid.NONE, player));
        Vec3 center = hit.getType() == net.minecraft.world.phys.HitResult.Type.BLOCK
                ? hit.getLocation().add(0.0, 0.22, 0.0)
                : from.add(player.getLookAngle().scale(8.0));
        double y = Math.max(level.getMinBuildHeight() + 2.0,
                Math.min(level.getMaxBuildHeight() - 3.0, center.y));
        center = new Vec3(center.x, y, center.z);
        COLLAPSES.put(player.getUUID(), new CollapseActivation(level, center, now));
        playPose(player, 9);
        player.displayClientMessage(Component.literal("Пространство сжимается…"), true);
        level.playSound(null, BlockPos.containing(center.x, center.y, center.z),
                SoundEvents.WARDEN_HEARTBEAT, SoundSource.PLAYERS, 1.35F, 0.55F);
    }

    private static void tickCollapse(Player owner, CollapseActivation collapse, long now) {
        int age = (int) Math.max(0L, now - collapse.started);
        Vec3 center = collapse.center;
        ServerLevel level = collapse.level;

        // A broad, three-ring vortex visibly drags the surrounding space inward.
        if (age < 36) {
            double progress = age / 36.0;
            double radius = 13.5 - 12.0 * progress;
            for (int ring = 0; ring < 3; ring++) {
                double ringRadius = radius * (1.0 + ring * 0.19);
                int points = 20;
                for (int i = 0; i < points; i++) {
                    double angle = i * Math.PI * 2.0 / points
                            + age * (ring == 1 ? -0.22 : 0.18) + ring * 0.7;
                    double x = center.x + Math.cos(angle) * ringRadius;
                    double y = center.y + 0.4 + Math.sin(angle * 2.0 + age * 0.12) * (0.65 + ring * 0.25);
                    double z = center.z + Math.sin(angle) * ringRadius;
                    level.sendParticles(ParticleTypes.REVERSE_PORTAL, x, y, z,
                            1, 0.025, 0.035, 0.025, 0.025);
                    if ((i + ring) % 2 == 0)
                        level.sendParticles(CrimsonDimension.scarletDust(1.45F + ring * 0.2F),
                                x, y, z, 1, 0.018, 0.025, 0.018, 0.018);
                    if (i % 5 == 0)
                        level.sendParticles(ParticleTypes.ELECTRIC_SPARK, x, y, z,
                                1, 0.035, 0.06, 0.035, 0.0);
                }
            }
            if (age % 6 == 0) sendCollapseBlockDebris(level, collapse, center, true, 12);
            if (age % 3 == 0) {
                level.sendParticles(ParticleTypes.SMOKE, center.x, center.y + 0.5, center.z,
                        18, 2.0, 1.0, 2.0, 0.025);
                level.sendParticles(CrimsonDimension.scarletDust(2.0F),
                        center.x, center.y + 0.8, center.z, 22, 2.4, 1.2, 2.4, 0.045);
            }
            if (age % 8 == 0)
                level.playSound(null, BlockPos.containing(center), SoundEvents.WARDEN_HEARTBEAT,
                        SoundSource.PLAYERS, 0.8F, (float)(0.55F + progress * 0.45F));
        }

        if (age >= 36 && !collapse.detonated) {
            collapse.detonated = true;
            detonateCollapse(owner, level, center, collapse);
        }
        tickCollapseDebris(collapse);
        if (age >= 82) {
            COLLAPSES.remove(owner.getUUID(), collapse);
            discardCollapseDebris(collapse);
        }
    }

    private static void detonateCollapse(Player owner, ServerLevel level, Vec3 center, CollapseActivation collapse) {
        BlockPos at = BlockPos.containing(center.x, center.y, center.z);
        level.playSound(null, at, SoundEvents.GENERIC_EXPLODE.value(),
                SoundSource.PLAYERS, 3.2F, 0.48F);
        level.sendParticles(ParticleTypes.FLASH, center.x, center.y + 0.5, center.z,
                1, 0.0, 0.0, 0.0, 0.0);
        level.sendParticles(ParticleTypes.EXPLOSION_EMITTER, center.x, center.y + 0.5, center.z,
                1, 0.0, 0.0, 0.0, 0.0);
        level.sendParticles(ParticleTypes.EXPLOSION, center.x, center.y + 0.5, center.z,
                100, 4.2, 2.2, 4.2, 0.48);
        level.sendParticles(ParticleTypes.SMOKE, center.x, center.y + 0.7, center.z,
                150, 4.6, 2.2, 4.6, 0.25);
        level.sendParticles(CrimsonDimension.scarletDust(3.4F), center.x, center.y + 0.45, center.z,
                220, 5.2, 2.4, 5.2, 0.11);
        level.sendParticles(ParticleTypes.CRIT, center.x, center.y + 0.5, center.z,
                100, 4.4, 2.0, 4.4, 0.65);
        level.sendParticles(ParticleTypes.POOF, center.x, center.y + 0.4, center.z,
                90, 4.0, 1.8, 4.0, 0.22);
        releaseCollapseDebris(collapse, center);
        sendCollapseBlockDebris(level, collapse, center, false, 88);

        // Two expanding scarlet shock fronts give the blast a readable silhouette.
        for (int ring = 0; ring < 2; ring++) {
            double radius = ring == 0 ? 13.0 : 18.0;
            for (int i = 0; i < 96; i++) {
                double angle = i * Math.PI * 2.0 / 96.0 + ring * 0.035;
                double x = center.x + Math.cos(angle) * radius;
                double z = center.z + Math.sin(angle) * radius;
                level.sendParticles(CrimsonDimension.scarletDust(ring == 0 ? 2.5F : 1.65F),
                        x, center.y + 0.18 + ring * 0.12, z,
                        2, 0.12, 0.22, 0.12, 0.035);
                if ((i & 1) == 0)
                    level.sendParticles(ParticleTypes.SWEEP_ATTACK,
                            x, center.y + 0.12, z, 1, 0.04, 0.12, 0.04, 0.0);
            }
        }

        for (LivingEntity target : level.getEntitiesOfClass(LivingEntity.class,
                new net.minecraft.world.phys.AABB(center.x - 17.0, center.y - 8.0, center.z - 17.0,
                        center.x + 17.0, center.y + 12.0, center.z + 17.0),
                entity -> entity.isAlive() && entity != owner)) {
            Vec3 offset = target.position().add(0.0, target.getBbHeight() * 0.35, 0.0).subtract(center);
            double distance = offset.length();
            if (distance > 15.0) continue;
            Vec3 outward = distance < 0.001 ? owner.getLookAngle().scale(-1.0) : offset.scale(1.0 / distance);
            double strength = 1.0 - distance / 15.0;
            target.invulnerableTime = 0;
            target.hurt(level.damageSources().magic(), 16.0F);
            target.setDeltaMovement(target.getDeltaMovement().add(outward.x * (3.3 + strength * 1.5),
                    1.3 + strength * 1.3, outward.z * (3.3 + strength * 1.5)));
            target.hurtMarked = true;
            target.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, 50, 2, true, false));
        }
    }

    /** Spawn non-colliding 3D block copies. The world block at each source position is untouched. */
    private static void sendCollapseBlockDebris(ServerLevel level, CollapseActivation collapse,
                                                 Vec3 center, boolean inward, int maximum) {
        int room = Math.max(0, 120 - collapse.debris.size());
        if (room == 0) return;
        BlockPos origin = BlockPos.containing(center.x, center.y, center.z);
        List<BlockPos> candidates = new ArrayList<>();
        for (int x = -10; x <= 10; x++) for (int y = -9; y <= 5; y++) for (int z = -10; z <= 10; z++) {
            if (x * x + z * z > 100) continue;
            BlockPos pos = origin.offset(x, y, z);
            if (!level.hasChunkAt(pos)) continue;
            var state = level.getBlockState(pos);
            if (state.isAir() || !state.getFluidState().isEmpty() || state.hasBlockEntity()
                    || !state.blocksMotion() || isProtectedBlock(state)) continue;
            float hardness = state.getDestroySpeed(level, pos);
            if (hardness < 0.0F || hardness >= 50.0F || collapse.debrisSources.contains(pos.asLong())) continue;
            candidates.add(pos.immutable());
        }
        Collections.shuffle(candidates, ThreadLocalRandom.current());
        int amount = Math.min(Math.min(maximum, room), candidates.size());
        for (int i = 0; i < amount; i++) {
            BlockPos sourcePos = candidates.get(i);
            var state = level.getBlockState(sourcePos);
            if (state.isAir() || !collapse.debrisSources.add(sourcePos.asLong())) continue;
            Vec3 source = Vec3.atCenterOf(sourcePos);
            Vec3 radial = source.subtract(center);
            if (radial.lengthSqr() < 1.0E-5) radial = new Vec3(0.0, 1.0, 0.0);
            radial = radial.normalize();
            Vec3 velocity = inward
                    ? center.subtract(source).normalize().scale(0.28 + ThreadLocalRandom.current().nextDouble() * 0.22)
                        .add(0.0, 0.10, 0.0)
                    : radial.scale(2.2 + ThreadLocalRandom.current().nextDouble() * 1.8)
                        .add(0.0, 1.45 + ThreadLocalRandom.current().nextDouble() * 1.2, 0.0);
            spawnCollapseDisplay(level, collapse, state, source, velocity, inward);
        }

        // If the target is over an empty void, use mod blocks as a visual fallback.
        if (amount == 0 && candidates.isEmpty() && room > 0) {
            var fallback = new BlockPos[]{
                    BlockPos.ZERO, BlockPos.ZERO, BlockPos.ZERO, BlockPos.ZERO
            };
            var states = new net.minecraft.world.level.block.state.BlockState[]{
                    RiftLord.RIFT_BRICK.get().defaultBlockState(),
                    RiftLord.RIFT_CRYSTAL.get().defaultBlockState(),
                    Blocks.POLISHED_BLACKSTONE.defaultBlockState(),
                    Blocks.NETHER_BRICKS.defaultBlockState()
            };
            int fallbackCount = Math.min(Math.min(4, maximum), room);
            for (int i = 0; i < fallbackCount; i++) {
                double angle = (i / (double)Math.max(1, fallbackCount)) * Math.PI * 2.0;
                Vec3 source = center.add(Math.cos(angle) * (4.0 + i), -1.0 + i * 0.6, Math.sin(angle) * (4.0 + i));
                Vec3 radial = source.subtract(center).normalize();
                Vec3 velocity = inward ? radial.scale(-0.45).add(0.0, 0.12, 0.0)
                        : radial.scale(2.6).add(0.0, 2.0, 0.0);
                spawnCollapseDisplay(level, collapse, states[i], source, velocity, inward);
            }
        }
    }

    private static void spawnCollapseDisplay(ServerLevel level, CollapseActivation collapse,
                                             net.minecraft.world.level.block.state.BlockState state,
                                             Vec3 position, Vec3 velocity, boolean inward) {
        BlockDisplay display = EntityType.BLOCK_DISPLAY.create(level);
        if (display == null) return;
        float sx = 0.38F + ThreadLocalRandom.current().nextFloat() * 0.52F;
        float sy = 0.38F + ThreadLocalRandom.current().nextFloat() * 0.58F;
        float sz = 0.38F + ThreadLocalRandom.current().nextFloat() * 0.52F;
        CompoundTag tag = new CompoundTag();
        tag.put("block_state", NbtUtils.writeBlockState(state));
        CompoundTag transform = new CompoundTag();
        transform.put("translation", collapseVectorTag(-sx * 0.5F, -sy * 0.5F, -sz * 0.5F));
        transform.put("left_rotation", collapseQuaternionTag(new Quaternionf()));
        transform.put("scale", collapseVectorTag(sx, sy, sz));
        transform.put("right_rotation", collapseQuaternionTag(new Quaternionf()));
        tag.put("transformation", transform);
        tag.putFloat("view_range", 3.5F);
        tag.putFloat("width", 2.0F);
        tag.putFloat("height", 2.0F);
        tag.putFloat("shadow_radius", 0.0F);
        tag.putFloat("shadow_strength", 0.0F);
        display.load(tag);
        display.setPos(position.x, position.y, position.z);
        display.setNoGravity(true);
        display.setInvulnerable(true);
        display.setSilent(true);
        display.noPhysics = true;
        display.addTag("riftlord_collapse_debris");
        if (!level.addFreshEntity(display)) {
            display.discard();
            return;
        }
        collapse.debris.add(new CollapseDebris(display, velocity,
                (ThreadLocalRandom.current().nextFloat() - 0.5F) * 22.0F,
                (ThreadLocalRandom.current().nextFloat() - 0.5F) * 18.0F,
                58 + ThreadLocalRandom.current().nextInt(24), inward));
    }

    private static ListTag collapseVectorTag(float x, float y, float z) {
        ListTag tag = new ListTag();
        tag.add(FloatTag.valueOf(x));
        tag.add(FloatTag.valueOf(y));
        tag.add(FloatTag.valueOf(z));
        return tag;
    }

    private static ListTag collapseQuaternionTag(Quaternionf q) {
        ListTag tag = new ListTag();
        tag.add(FloatTag.valueOf(q.x));
        tag.add(FloatTag.valueOf(q.y));
        tag.add(FloatTag.valueOf(q.z));
        tag.add(FloatTag.valueOf(q.w));
        return tag;
    }

    private static void tickCollapseDebris(CollapseActivation collapse) {
        for (int i = collapse.debris.size() - 1; i >= 0; i--) {
            CollapseDebris piece = collapse.debris.get(i);
            if (piece.display.isRemoved() || ++piece.age >= piece.maxAge) {
                if (!piece.display.isRemoved()) piece.display.discard();
                collapse.debris.remove(i);
                continue;
            }
            Vec3 velocity = piece.velocity;
            if (piece.inward && !collapse.detonated) {
                Vec3 pull = collapse.center.subtract(piece.display.position());
                if (pull.lengthSqr() > 0.001) velocity = velocity.scale(0.91).add(pull.normalize().scale(0.055));
                velocity = velocity.add(0.0, 0.014, 0.0);
            } else {
                velocity = velocity.add(0.0, -0.045, 0.0).scale(0.986);
            }
            piece.velocity = velocity;
            Vec3 next = piece.display.position().add(velocity);
            piece.display.setPos(next.x, next.y, next.z);
            piece.display.setYRot(piece.display.getYRot() + piece.yawSpin);
            piece.display.setXRot(piece.display.getXRot() + piece.pitchSpin);
        }
    }

    private static void releaseCollapseDebris(CollapseActivation collapse, Vec3 center) {
        for (CollapseDebris piece : collapse.debris) {
            if (!piece.inward || piece.display.isRemoved()) continue;
            Vec3 radial = piece.display.position().subtract(center);
            if (radial.lengthSqr() < 1.0E-5) radial = new Vec3(0.0, 1.0, 0.0);
            radial = radial.normalize();
            piece.velocity = radial.scale(2.5).add(0.0, 1.8, 0.0);
            piece.inward = false;
        }
    }

    private static void discardCollapseDebris(CollapseActivation collapse) {
        for (CollapseDebris piece : collapse.debris)
            if (!piece.display.isRemoved()) piece.display.discard();
        collapse.debris.clear();
        collapse.debrisSources.clear();
    }

    static void useCollapse(Player p) {
        if (Phase.active(p) || !p.isAlive() || p.isSpectator()
                || !(p.level() instanceof ServerLevel level)
                || !AbyssalAbilityManager.fullSet(p)) return;
        if (COLLAPSES.containsKey(p.getUUID())) return;
        long now = level.getGameTime();
        long[] ready = READY.computeIfAbsent(p.getUUID(), u -> new long[COOLDOWN.length]);
        if (now < ready[6]) {
            p.displayClientMessage(Component.literal("Коллапс на перезарядке: "
                    + Math.max(1, (ready[6] - now + 19) / 20) + " с"), true);
            return;
        }
        ready[6] = now + COOLDOWN[6];
        SpatialInstability.add(p);
        startCollapse(level, p, now);
    }

    static void syncWorldSlashCooldown(Player player) {
        if (!(player instanceof ServerPlayer serverPlayer)
                || !(player.level() instanceof ServerLevel level)) return;
        long[] cooldowns = READY.get(player.getUUID());
        long remaining = cooldowns == null ? 0L
                : Math.max(0L, cooldowns[2] - level.getGameTime());
        PacketDistributor.sendToPlayer(serverPlayer,
                new WorldSlashCooldownPayload((int) Math.min(Integer.MAX_VALUE, remaining)));
    }

    private static boolean overlapsExistingDomain(ServerLevel level, Vec3 center, UUID sameOwner) {
        double minDistance = DOMAIN_RADIUS * 2.0;
        for (Domain domain : DOMAINS.values()) {
            if (domain.level == level && !domain.ownerId.equals(sameOwner)
                    && domain.center.distanceTo(center) < minDistance) return true;
        }
        for (Map.Entry<UUID, Activation> entry : ACTIVATIONS.entrySet()) {
            Activation activation = entry.getValue();
            if (!entry.getKey().equals(sameOwner) && activation.level == level
                    && activation.center.distanceTo(center) < minDistance) return true;
        }
        return false;
    }

    private static void discardVisuals(List<Entity> visuals) {
        for (Entity entity : visuals) {
            if (entity != null && !entity.isRemoved()) entity.discard();
        }
        visuals.clear();
    }

    private static void tickActivation(Player p, Activation activation, long now) {
        int elapsed = (int) Math.max(0, now - activation.started);
        if (!activation.floorCreated) {
            CrimsonDimension.createFloor(activation.level, activation.center, activation.visuals);
            activation.floorCreated = true;
        }

        // The shell rises only in phase 3 (seconds 2–4), rather than appearing during the hand charge.
        int desiredBand = elapsed < 50 ? -1 : Math.min(8, (elapsed - 50) / 8);
        while (activation.lastShellBand < desiredBand) {
            activation.lastShellBand++;
                        double latitude = Math.toRadians(5.0 + activation.lastShellBand * 10.0);
            activation.level.sendParticles(CrimsonDimension.scarletDust(2.0f),
                    activation.center.x, activation.center.y + DOMAIN_RADIUS * Math.sin(latitude),
                    activation.center.z, 32, 4.0, 0.6, 4.0, 0.025);
        }
        if (elapsed >= 68 && !activation.islandsCreated) {
            CrimsonDimension.createFloatingIslands(activation.level, activation.center, activation.visuals);
            activation.islandsCreated = true;
        }
        if (elapsed >= 82 && !activation.pillarsCreated) {
            CrimsonDimension.createPillars(activation.level, activation.center, activation.visuals);
            activation.pillarsCreated = true;
        }
        if (elapsed >= 104 && !activation.rimCreated) {
                        activation.rimCreated = true;
        }

        // Four-second hand charge and an expanding ground fracture ring.
        Vec3 hand = p.getEyePosition().add(p.getLookAngle().scale(0.55)).add(0, -0.28, 0);
        var red = CrimsonDimension.scarletDust(1.25f + elapsed / 160.0f);
        for (int i = 0; i < 5; i++) {
            double a = i * Math.PI * 2.0 / 5.0 + elapsed * 0.16;
            double r = 0.18 + elapsed * 0.008;
            activation.level.sendParticles(red, hand.x + Math.cos(a) * r,
                    hand.y + Math.sin(a) * r, hand.z + Math.sin(a * 1.7) * r,
                    2, 0.03, 0.03, 0.03, 0.006);
        }
        if (elapsed >= 20 && elapsed % 2 == 0) {
            double ring = DOMAIN_RADIUS * Math.min(1.0,
                    (elapsed - 20) / (double) (DOMAIN_ACTIVATION_TICKS - 20));
            for (int i = 0; i < 24; i++) {
                double a = i * Math.PI * 2.0 / 24.0 + elapsed * 0.015;
                double x = activation.center.x + Math.cos(a) * ring;
                double z = activation.center.z + Math.sin(a) * ring;
                activation.level.sendParticles(red, x, activation.center.y + 0.12, z,
                        2, 0.05, 0.12, 0.05, 0.008);
                if (i % 4 == 0) activation.level.sendParticles(ParticleTypes.ELECTRIC_SPARK,
                        x, activation.center.y + 0.18, z, 1, 0.08, 0.1, 0.08, 0.005);
            }
        }

        if (elapsed >= DOMAIN_ACTIVATION_TICKS) {
            ACTIVATIONS.remove(p.getUUID());
            Domain domain = new Domain(activation.level, activation.center,
                    serverClock + DOMAIN_DURATION_TICKS, p);
            domain.visuals.addAll(activation.visuals);
            activation.visuals.clear();
            // Clear the arena in one pass as the six-second reveal completes.
            // The real terrain surface is deliberately retained as the walkable floor.
            DOMAINS.put(p.getUUID(), domain);
            PacketDistributor.sendToPlayersTrackingEntityAndSelf(p, new DomainFxPayload(p.getId(), 2,
                    activation.center.x, activation.center.y, activation.center.z,
                    activation.level.getGameTime(), DOMAIN_DURATION_TICKS));
            RiftSounds.play(activation.level, activation.center, RiftSounds.DOMAIN_OPEN,
                    SoundSource.PLAYERS, 1.35F, 0.82F);
            activation.level.sendParticles(ParticleTypes.FLASH, activation.center.x,
                    activation.center.y + 3.0, activation.center.z, 1, 0, 0, 0, 0);
            activation.level.sendParticles(CrimsonDimension.scarletDust(3.0f),
                    activation.center.x, activation.center.y + 4.0, activation.center.z,
                    120, 8.0, 5.0, 8.0, 0.06);
        }
    }

    private static final List<Flying> FLYING = new ArrayList<>();

    private static final class Flying {
        ServerLevel level; Player owner; Vec3 start, dir, across;
        double done, range, speed, width; float damage; boolean breaks, big, stopOnCollision, chaotic;
        double chaosPhase;
        long startTick;
        final Set<UUID> hit = new HashSet<>();
    }

    private static final class ScythePull {
        final ServerLevel level;
        final Player owner;
        final Vec3 direction;
        final ItemEntity scythe;
        Vec3 tip;
        Vec3 initialRift;
        Vec3 rearRift;
        Vec3 victimStart;
        Vec3 victimEnd;
        Mob victim;
        int stage; // 0 flight, 1 open, 2 absorb, 3 emerge/pull, 4 stun, 5 close
        int age;
        boolean oldNoGravity;
        boolean oldNoAi;
        boolean oldInvisible;
        final int flightRiftId;
        final int originRiftId;
        final int rearRiftId;
        final Set<Integer> openRifts = new HashSet<>();

        ScythePull(ServerLevel level, Player owner, Vec3 start, Vec3 direction, ItemEntity scythe) {
            this.level = level;
            this.owner = owner;
            this.tip = start;
            this.initialRift = start;
            this.direction = direction;
            this.scythe = scythe;
            this.flightRiftId = NEXT_SCYTHE_RIFT_ID++;
            this.originRiftId = NEXT_SCYTHE_RIFT_ID++;
            this.rearRiftId = NEXT_SCYTHE_RIFT_ID++;
        }
    }

    private static void castScythePull(Player player) {
        if (!(player.level() instanceof ServerLevel level) || !player.isAlive()
                || player.isSpectator() || !player.getMainHandItem().is(RiftLord.RIFT_SCYTHE.get())) return;
        long now = level.getGameTime();
        long ready = SCYTHE_PULL_READY.getOrDefault(player.getUUID(), 0L);
        if (now < ready) {
            player.displayClientMessage(Component.literal("Коса Разлома перезаряжается: "
                    + Math.max(1, (ready - now + 19) / 20) + " с"), true);
            return;
        }

        Vec3 direction = player.getLookAngle().normalize();
        Vec3 start = player.getEyePosition().add(direction.scale(0.75));
        ItemEntity scythe = new ItemEntity(level, start.x, start.y, start.z,
                new ItemStack(RiftLord.RIFT_SCYTHE.get()));
        scythe.setNoGravity(true);
        scythe.setPickUpDelay(32767);
        scythe.setDeltaMovement(Vec3.ZERO);
        if (!level.addFreshEntity(scythe)) return;

        SCYTHE_PULL_READY.put(player.getUUID(), now + 260L);
        ScythePull pull = new ScythePull(level, player, start, direction, scythe);
        SCYTHE_PULLS.add(pull);
        SpatialInstability.add(player);
        syncScytheRift(pull, pull.originRiftId, start, 1.15, 2.25, true);
        player.swing(InteractionHand.MAIN_HAND, true);
        playPose(player, 7);
        RiftSounds.play(level, player.blockPosition(), RiftSounds.SCYTHE_THROW,
                SoundSource.PLAYERS, 0.92F, 0.88F);
        RiftSounds.play(level, start, RiftSounds.SCYTHE_RIFT, SoundSource.PLAYERS, 0.52F, 1.08F);
    }

    private static void scytheAirSlash(Player player) {
        if (!(player.level() instanceof ServerLevel level) || !player.isAlive()
                || player.isSpectator() || !player.getMainHandItem().is(RiftLord.RIFT_SCYTHE.get())) return;
        // The slash is a charged attack, just like a fully recovered vanilla sword swing.
        // Client enforces the full sword-indicator charge before sending the request.
        long now = level.getGameTime();
        if (now < SCYTHE_SLASH_READY.getOrDefault(player.getUUID(), 0L)) return;
        SCYTHE_SLASH_READY.put(player.getUUID(), now + 9L);

        Vec3 direction = player.getLookAngle().normalize();
        Vec3 start = player.getEyePosition().add(direction.scale(0.72));
        Vec3 side = direction.cross(new Vec3(0, 1, 0));
        if (side.lengthSqr() < 1.0e-4) side = Vec3.directionFromRotation(0, player.getYRot() + 90);
        else side = side.normalize();

        Flying slash = new Flying();
        slash.level = level;
        slash.owner = player;
        slash.start = start;
        slash.dir = direction;
        slash.across = side;
        slash.range = 34.0;
        slash.speed = 1.55;
        slash.width = 0.82;
        slash.chaotic = false;
        slash.chaosPhase = (Math.sin(start.x * 11.7 + start.y * 7.9 + start.z * 5.3) * 0.5 + 0.5)
                * Math.PI * 2.0;
        slash.damage = (float) Math.max(1.0, player.getAttributeValue(Attributes.ATTACK_DAMAGE));
        slash.breaks = false;
        slash.big = false;
        slash.stopOnCollision = true;
        slash.startTick = now;
        FLYING.add(slash);
        player.resetAttackStrengthTicker();
        player.swing(InteractionHand.MAIN_HAND, true);
        playPose(player, 8);
        PacketDistributor.sendToPlayersTrackingEntityAndSelf(player,
                new FxPayload(start, direction, (float) slash.range, 99, false));
        RiftSounds.play(level, start, RiftSounds.SCYTHE_SLASH, SoundSource.PLAYERS, 0.96F, 0.92F);
    }

    private static Vec3 lerp(Vec3 from, Vec3 to, double amount) {
        double t = Math.max(0.0, Math.min(1.0, amount));
        return from.add(to.subtract(from).scale(t));
    }

    private static Vec3 chaoticSlashPoint(Flying f, double distance) {
        Vec3 up = f.dir.cross(f.across).normalize();
        double a = Math.sin(distance * 0.58 + f.chaosPhase) * 0.78
                + Math.sin(distance * 1.31 - f.chaosPhase * 1.7) * 0.24;
        double b = Math.sin(distance * 0.83 + f.chaosPhase * 0.63) * 0.36
                + Math.cos(distance * 1.73 - f.chaosPhase) * 0.13;
        return f.start.add(f.dir.scale(distance)).add(f.across.scale(a)).add(up.scale(b));
    }

    private static void moveMobCenter(Mob mob, Vec3 center) {
        mob.setPos(center.x, center.y - mob.getBbHeight() * 0.5, center.z);
        mob.setDeltaMovement(Vec3.ZERO);
        mob.hurtMarked = true;
    }

    private static void openScytheRift(ServerLevel level, Vec3 center, Vec3 direction,
                                       double halfWidth, double halfHeight, int age) {
        Vec3 side = new Vec3(-direction.z, 0.0, direction.x);
        if (side.lengthSqr() < 1.0e-5) side = new Vec3(1.0, 0.0, 0.0);
        else side = side.normalize();
        for (int i = 0; i < 28; i++) {
            double a = i * Math.PI * 2.0 / 28.0;
            double pulse = 0.88 + 0.12 * Math.sin(age * 0.42 + i * 0.7);
            Vec3 point = center.add(side.scale(Math.cos(a) * halfWidth * pulse))
                    .add(0.0, Math.sin(a) * halfHeight * pulse, 0.0);
            level.sendParticles(ParticleTypes.REVERSE_PORTAL,
                    point.x, point.y, point.z, 1, 0.015, 0.02, 0.015, 0.025);
            if ((i & 1) == 0) level.sendParticles(CrimsonDimension.scarletDust(1.15F),
                    point.x, point.y, point.z, 1, 0.01, 0.015, 0.01, 0.008);
        }
        for (int i = 0; i < 8; i++) {
            double y = (i / 7.0 - 0.5) * halfHeight * 1.6;
            Vec3 point = center.add(0.0, y, 0.0);
            level.sendParticles(ParticleTypes.ELECTRIC_SPARK,
                    point.x, point.y, point.z, 1, 0.02, 0.025, 0.02, 0.002);
        }
    }

    private static void drawScytheChain(ScythePull pull) {
        Vec3 from = pull.owner.getEyePosition().add(0.0, -0.28, 0.0)
                .add(pull.owner.getLookAngle().scale(0.38));
        Vec3 to = pull.victim != null && pull.victim.isAlive()
                ? pull.victim.getBoundingBox().getCenter() : pull.tip;
        Vec3 delta = to.subtract(from);
        double length = delta.length();
        int points = Math.max(2, Math.min(24, (int) (length * 2.2)));
        for (int i = 0; i <= points; i++) {
            Vec3 point = from.add(delta.scale(i / (double) points));
            if ((i & 1) == 0) {
                pull.level.sendParticles(CrimsonDimension.scarletDust(0.78F),
                        point.x, point.y, point.z, 1, 0.006, 0.006, 0.006, 0.0);
            } else {
                pull.level.sendParticles(ParticleTypes.CRIT,
                        point.x, point.y, point.z, 1, 0.004, 0.004, 0.004, 0.0);
            }
        }
    }

    private static void syncScytheRift(ScythePull pull, int id, Vec3 center,
                                       double fullWidth, double fullHeight, boolean open) {
        if (open) pull.openRifts.add(id);
        else if (pull.openRifts.remove(id)) SpatialInstability.riftClosed(pull.owner);
        float widthScale = (float) Math.max(0.42, Math.min(2.4, fullWidth / 1.9));
        float heightScale = (float) Math.max(0.42, Math.min(2.2, fullHeight / 3.4));
        PacketDistributor.sendToPlayersTrackingEntityAndSelf(pull.owner,
                new ScytheRiftPayload(id, open ? 0 : 2, center, pull.owner.getYRot(),
                        widthScale, heightScale));
    }

    private static void syncAllScytheRifts(ScythePull pull, boolean open) {
        syncScytheRift(pull, pull.flightRiftId, pull.tip, 1.15, 2.25, open);
        syncScytheRift(pull, pull.originRiftId, pull.initialRift, 1.15, 2.25, open);
        if (pull.rearRift != null) {
            double w = pull.victim == null ? 1.15 : pull.victim.getBbWidth() + 0.8;
            double h = pull.victim == null ? 2.25 : pull.victim.getBbHeight() + 0.8;
            syncScytheRift(pull, pull.rearRiftId, pull.rearRift, w, h, open);
        }
    }

    private static void captureWithScythe(ScythePull pull, Mob victim, Vec3 impact) {
        pull.victim = victim;
        pull.victimStart = victim.position().add(0.0, victim.getBbHeight() * 0.5, 0.0);
        pull.initialRift = new Vec3(pull.initialRift.x, pull.victimStart.y, pull.initialRift.z);
        double behind = Math.max(1.0, victim.getBbWidth() * 0.5 + 0.85);
        pull.rearRift = pull.victimStart.add(pull.direction.scale(behind));
        pull.oldNoGravity = victim.isNoGravity();
        pull.oldNoAi = victim.isNoAi();
        pull.oldInvisible = victim.isInvisible();
        victim.setInvisible(true);
        victim.setNoGravity(true);
        victim.setNoAi(true);
        victim.setDeltaMovement(Vec3.ZERO);
        pull.scythe.discard();
        syncScytheRift(pull, pull.flightRiftId, pull.tip, 1.15, 2.25, false);
        syncScytheRift(pull, pull.rearRiftId, pull.rearRift,
                victim.getBbWidth() + 0.8, victim.getBbHeight() + 0.8, true);
        pull.stage = 1;
        pull.age = 0;
        RiftSounds.play(pull.level, pull.initialRift, RiftSounds.SCYTHE_RIFT,
                SoundSource.PLAYERS, 0.86F, 0.78F);
    }

    private static void releaseScytheVictim(ScythePull pull, boolean stun) {
        Mob victim = pull.victim;
        if (victim == null || victim.isRemoved()) return;
        victim.setInvisible(pull.oldInvisible);
        victim.setNoGravity(pull.oldNoGravity);
        victim.setNoAi(pull.oldNoAi);
        victim.setDeltaMovement(Vec3.ZERO);
        if (stun && victim.isAlive()) {
            victim.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, 10, 5, true, false));
            victim.addEffect(new MobEffectInstance(MobEffects.JUMP, 10, 250, true, false));
        }
    }

    private static void cancelScythePull(ScythePull pull) {
        if (pull.scythe != null && !pull.scythe.isRemoved()) pull.scythe.discard();
        releaseScytheVictim(pull, false);
        syncAllScytheRifts(pull, false);
    }

    private static void tickScythePulls() {
        Iterator<ScythePull> iterator = SCYTHE_PULLS.iterator();
        while (iterator.hasNext()) {
            ScythePull pull = iterator.next();
            if (pull.owner.isRemoved() || !pull.owner.isAlive() || pull.owner.level() != pull.level
                   ) {
                cancelScythePull(pull);
                iterator.remove();
                continue;
            }

            drawScytheChain(pull);
            if (pull.stage == 0) {
                Vec3 from = pull.tip;
                Vec3 to = from.add(pull.direction.scale(1.55));
                BlockHitResult blockHit = pull.level.clip(new ClipContext(from, to,
                        ClipContext.Block.COLLIDER, ClipContext.Fluid.NONE, pull.owner));
                double blockDistance = blockHit.getType() == net.minecraft.world.phys.HitResult.Type.MISS
                        ? Double.POSITIVE_INFINITY : from.distanceTo(blockHit.getLocation());

                Mob target = pull.level.getEntitiesOfClass(Mob.class,
                                new net.minecraft.world.phys.AABB(from, to).inflate(0.9, 0.85, 0.9),
                                mob -> mob.isAlive() && !mob.isAlliedTo(pull.owner))
                        .stream()
                        .filter(mob -> from.distanceTo(mob.getBoundingBox().getCenter()) <= blockDistance + 0.15)
                        .min(Comparator.comparingDouble(mob -> from.distanceToSqr(mob.getBoundingBox().getCenter())))
                        .orElse(null);

                if (target != null) {
                    Vec3 impact = from.add(pull.direction.scale(Math.min(1.55,
                            from.distanceTo(target.getBoundingBox().getCenter()))));
                    captureWithScythe(pull, target, impact);
                    continue;
                }
                if (blockHit.getType() != net.minecraft.world.phys.HitResult.Type.MISS) {
                    pull.tip = blockHit.getLocation();
                    pull.scythe.discard();
                    pull.stage = 5;
                    pull.age = 0;
                    continue;
                }

                pull.tip = to;
                openScytheRift(pull.level, pull.initialRift, pull.direction, 0.58, 0.78, pull.age);
                if ((pull.age & 1) == 0) {
                    syncScytheRift(pull, pull.flightRiftId, to, 1.15, 2.25, true);
                }
                syncScytheRift(pull, pull.originRiftId, pull.initialRift, 1.15, 2.25, true);
                pull.scythe.setPos(to.x, to.y, to.z);
                pull.scythe.setDeltaMovement(Vec3.ZERO);
                openScytheRift(pull.level, to.add(pull.direction.scale(0.28)),
                        pull.direction, 0.58, 0.78, pull.age++);
                if (pull.owner.position().distanceToSqr(to) > 34.0 * 34.0) {
                    pull.scythe.discard();
                    pull.stage = 5;
                    pull.age = 0;
                }
                continue;
            }

            if (pull.stage == 1) {
                if (pull.victim == null || !pull.victim.isAlive()) {
                    pull.stage = 5;
                    pull.age = 0;
                    continue;
                }
                double width = 0.58 + pull.victim.getBbWidth() * 0.15;
                double height = 0.9 + pull.victim.getBbHeight() * 0.12;
                openScytheRift(pull.level, pull.initialRift, pull.direction, 0.62, 0.82, pull.age);
                openScytheRift(pull.level, pull.rearRift, pull.direction, width, height, pull.age);
                syncScytheRift(pull, pull.originRiftId, pull.initialRift, 1.15, 2.25, true);
                syncScytheRift(pull, pull.rearRiftId, pull.rearRift,
                        pull.victim.getBbWidth() + 0.8, pull.victim.getBbHeight() + 0.8, true);
                if (++pull.age >= 8) {
                    pull.stage = 2;
                    pull.age = 0;
                }
                continue;
            }

            if (pull.victim == null || !pull.victim.isAlive()) {
                cancelScythePull(pull);
                iterator.remove();
                continue;
            }

            if (pull.stage == 2) {
                double progress = ++pull.age / 12.0;
                double width = 0.72 + pull.victim.getBbWidth() * 0.5 * progress;
                double height = 1.0 + pull.victim.getBbHeight() * 0.5 * progress;
                openScytheRift(pull.level, pull.initialRift, pull.direction, 0.62, 0.82, pull.age);
                openScytheRift(pull.level, pull.rearRift, pull.direction, width, height, pull.age);
                syncScytheRift(pull, pull.originRiftId, pull.initialRift, 1.15, 2.25, true);
                syncScytheRift(pull, pull.rearRiftId, pull.rearRift,
                        pull.victim.getBbWidth() + 0.8 + progress * 0.65,
                        pull.victim.getBbHeight() + 0.8 + progress * 0.8, true);
                moveMobCenter(pull.victim, lerp(pull.victimStart, pull.rearRift, progress));
                if (pull.age >= 12) {
                    moveMobCenter(pull.victim, pull.initialRift);
                    pull.level.sendParticles(ParticleTypes.PORTAL,
                            pull.initialRift.x, pull.initialRift.y, pull.initialRift.z,
                            55, 0.45, 0.85, 0.45, 0.12);
                    RiftSounds.play(pull.level, pull.initialRift, RiftSounds.SCYTHE_PULL,
                            SoundSource.PLAYERS, 0.92F, 0.96F);
                    syncScytheRift(pull, pull.rearRiftId, pull.rearRift,
                            pull.victim.getBbWidth() + 0.8, pull.victim.getBbHeight() + 0.8, false);
                    pull.victimStart = pull.initialRift;
                    pull.victimEnd = pull.owner.position()
                            .add(0.0, pull.owner.getBbHeight() * 0.55, 0.0)
                            .add(pull.direction.scale(1.15));
                    pull.stage = 3;
                    pull.age = 0;
                }
                continue;
            }

            if (pull.stage == 3) {
                double progress = ++pull.age / 12.0;
                openScytheRift(pull.level, pull.initialRift, pull.direction,
                        0.7, 0.95, pull.age);
                syncScytheRift(pull, pull.originRiftId, pull.initialRift,
                        1.15, 2.25, true);
                moveMobCenter(pull.victim, lerp(pull.victimStart, pull.victimEnd, progress));
                if (pull.age >= 12) {
                    pull.stage = 4;
                    pull.age = 0;
                }
                continue;
            }

            if (pull.stage == 4) {
                // A short, visible 0.5-second stagger after the target exits the first rift.
                if (pull.victim != null && pull.victim.isAlive()) {
                    pull.victim.setDeltaMovement(Vec3.ZERO);
                    pull.victim.hurtMarked = true;
                }
                openScytheRift(pull.level, pull.initialRift, pull.direction,
                        0.5 + (10 - pull.age) * 0.025, 0.75 + (10 - pull.age) * 0.03, pull.age);
                syncScytheRift(pull, pull.originRiftId, pull.initialRift,
                        1.15, 2.25, true);
                if (++pull.age >= 10) {
                    releaseScytheVictim(pull, true);
                    pull.stage = 5;
                    pull.age = 0;
                }
                continue;
            }

            if (pull.stage == 5) {
                if (pull.age++ < 6) {
                    double fade = 1.0 - pull.age / 6.0;
                    openScytheRift(pull.level, pull.tip, pull.direction,
                            0.55 * fade, 0.82 * fade, pull.age);
                    openScytheRift(pull.level, pull.initialRift, pull.direction,
                            0.58 * fade, 0.78 * fade, pull.age);
                    if (pull.rearRift != null) {
                        openScytheRift(pull.level, pull.rearRift, pull.direction,
                                0.65 * fade, 0.85 * fade, pull.age);
                    }
                } else {
                    if (pull.scythe != null && !pull.scythe.isRemoved()) pull.scythe.discard();
                    syncAllScytheRifts(pull, false);
                    iterator.remove();
                }
            }
        }
    }

    private static void launch(ServerLevel level, Player p, double range, double speed, double width,
                               int tilt, float damage, boolean breaks, boolean big) {
        launch(level, p, range, speed, width, tilt, damage, breaks, big, 0);
    }

    private static void launch(ServerLevel level, Player p, double range, double speed, double width,
                               int tilt, float damage, boolean breaks, boolean big, int delay) {
        Vec3 eye = p.getEyePosition(), look = p.getLookAngle().normalize();
        Vec3 right = Vec3.directionFromRotation(0, p.getYRot() + 90).normalize();
        Vec3 shotLook = tilt != 0
                ? look.yRot((float) Math.toRadians(tilt)).normalize() : look;
        Vec3 hand = eye.add(shotLook.scale(0.55)).add(right.scale(tilt == 0 ? 0.0 : Math.signum(tilt) * 0.25));
        Vec3 aim = eye.add(shotLook.scale(range));
        Flying f = new Flying();
        f.level = level; f.owner = p; f.start = hand; f.dir = aim.subtract(hand).normalize();
        f.range = range; f.speed = speed; f.width = width;
        f.damage = damage; f.breaks = breaks; f.big = big; f.startTick = level.getGameTime() + delay;
        Vec3 side = f.dir.cross(new Vec3(0, 1, 0));
        side = side.lengthSqr() < 1e-4 ? right : side.normalize();
        f.across = side;
        FLYING.add(f);
        p.swing(InteractionHand.MAIN_HAND, true);
        PacketDistributor.sendToPlayersTrackingEntityAndSelf(p,
                new FxPayload(hand, f.dir, (float) f.range, tilt, big));
    }

    static void fly() {
        FLYING.removeIf(f -> {
            if (!f.owner.isAlive() || f.owner.isRemoved() || f.owner.level() != f.level) return true;
            if (f.level.getGameTime() < f.startTick) return false;
            double next = Math.min(f.range, f.done + f.speed);
            boolean blocked = false;
            if (f.stopOnCollision) {
                Vec3 from = f.start.add(f.dir.scale(f.done));
                Vec3 to = f.start.add(f.dir.scale(next));
                BlockHitResult obstruction = f.level.clip(new ClipContext(from, to,
                        ClipContext.Block.COLLIDER, ClipContext.Fluid.NONE, f.owner));
                if (obstruction.getType() != net.minecraft.world.phys.HitResult.Type.MISS) {
                    next = Math.max(f.done, Math.min(next,
                            f.done + from.distanceTo(obstruction.getLocation()) - 0.08));
                    blocked = true;
                }
            }

            boolean entityHit = false;
            for (double s = f.done; s <= next; s += 0.5) {
                double w = f.width * Math.min(1, 0.25 + s / 5);
                for (double t = -1; t <= 1; t += 0.5 / Math.max(1, w)) {
                    Vec3 center = f.chaotic ? chaoticSlashPoint(f, s) : f.start.add(f.dir.scale(s));
                    Vec3 up = f.dir.cross(f.across).normalize();
                    Vec3 at = center.add(f.dir.scale(-t * t * w * 0.6))
                            .add(f.across.scale(t * w))
                            .add(up.scale(f.chaotic ? Math.sin(s * 0.92 + f.chaosPhase) * 0.12 : 0.0));
                    if (at.subtract(f.start).dot(f.dir) < 0) continue;
                    strike(f, at);
                    if (f.stopOnCollision && !f.hit.isEmpty()) {
                        entityHit = true;
                        break;
                    }
                    if (f.breaks) {
                        cut(f, BlockPos.containing(at));
                        if (f.big) {
                            cut(f, BlockPos.containing(at.add(f.across.scale(0.7))));
                            cut(f, BlockPos.containing(at.subtract(f.across.scale(0.7))));
                            cut(f, BlockPos.containing(at.add(f.across.scale(1.3))));
                            cut(f, BlockPos.containing(at.subtract(f.across.scale(1.3))));
                            for (int dy = 1; dy <= 3; dy++) {
                                cut(f, BlockPos.containing(at.add(0, dy, 0)));
                                cut(f, BlockPos.containing(at.add(0, -dy, 0)));
                                cut(f, BlockPos.containing(at.add(f.across.scale(0.7)).add(0, dy, 0)));
                                cut(f, BlockPos.containing(at.subtract(f.across.scale(0.7)).add(0, dy, 0)));
                                cut(f, BlockPos.containing(at.add(f.across.scale(0.7)).add(0, -dy, 0)));
                                cut(f, BlockPos.containing(at.subtract(f.across.scale(0.7)).add(0, -dy, 0)));
                            }
                        } else {
                            cut(f, BlockPos.containing(at.add(0, 1, 0)));
                            cut(f, BlockPos.containing(at.add(0, -1, 0)));
                        }
                    }
                    if (f.big && ((int) (s * 2)) % 4 == 0 && Math.abs(t) < 0.8) {
                        f.level.sendParticles(CrimsonDimension.scarletDust(1.3f), at.x, at.y, at.z, 4, 0.18, 0.18, 0.18, 0.012);
                    } else if (!f.big && ((int) (s * 2)) % 6 == 0 && Math.abs(t) < 0.7) {
                        f.level.sendParticles(ParticleTypes.CRIT, at.x, at.y, at.z, 2, 0.12, 0.12, 0.12, 0.12);
                    }
                }
                if (entityHit) break;
            }
            f.done = next;
            return entityHit || blocked || next >= f.range;
        });
    }

    private static void strike(Flying f, Vec3 at) {
        for (LivingEntity e : f.level.getEntitiesOfClass(LivingEntity.class,
                new net.minecraft.world.phys.AABB(at, at).inflate(0.6),
                e -> e != f.owner && e.isAlive() && !e.isAlliedTo(f.owner))) {
            if (!f.hit.add(e.getUUID())) continue;
            e.invulnerableTime = 0;
            e.hurt(f.big ? f.level.damageSources().indirectMagic(f.owner, f.owner)
                    : f.level.damageSources().playerAttack(f.owner), f.damage);
            if (f.chaotic) RiftSounds.play(f.level, e.blockPosition(), RiftSounds.SCYTHE_HIT,
                    SoundSource.PLAYERS, 0.78F, 0.88F + f.level.random.nextFloat() * 0.2F);
            f.level.sendParticles(ParticleTypes.CRIT, e.getX(), e.getY(0.5), e.getZ(), 28, 0.45, 0.55, 0.45, 0.35);
            f.level.sendParticles(CrimsonDimension.scarletDust(1.5f), e.getX(), e.getY(0.5), e.getZ(), 12, 0.35, 0.45, 0.35, 0.018);
        }
    }

    private static void cut(Flying f, BlockPos pos) {
        if (!f.level.isLoaded(pos) || !f.owner.mayBuild() || !f.level.mayInteract(f.owner, pos)) return;
        var state = f.level.getBlockState(pos);
        if (state.isAir()) return;

        // Only the spatial slash (big=true) severs fluids. Waterlogged blocks are
        // dried without destroying their solid block; standalone modded fluids are
        // removed even when their reported hardness is effectively unbreakable.
        if (f.big && !state.getFluidState().isEmpty()) {
            if (state.hasProperty(BlockStateProperties.WATERLOGGED)
                    && state.getValue(BlockStateProperties.WATERLOGGED)) {
                if (NeoForge.EVENT_BUS.post(new BlockEvent.BreakEvent(f.level, pos, state, f.owner)).isCanceled()) return;
                f.level.setBlock(pos, state.setValue(BlockStateProperties.WATERLOGGED, false), Block.UPDATE_CLIENTS);
                return;
            }
            if (!state.hasBlockEntity()) {
                if (NeoForge.EVENT_BUS.post(new BlockEvent.BreakEvent(f.level, pos, state, f.owner)).isCanceled()) return;
                if (state.getBlock() instanceof LiquidBlock || !state.getFluidState().isEmpty()) {
                    f.level.destroyBlock(pos, false, f.owner);
                    return;
                }
            }
        }

        float hardness = state.getDestroySpeed(f.level, pos);
        // Bedrock, obsidian and block entities remain protected for solid blocks.
        if (hardness < 0 || hardness >= 50 || state.hasBlockEntity()) return;
        if (NeoForge.EVENT_BUS.post(new BlockEvent.BreakEvent(f.level, pos, state, f.owner)).isCanceled()) return;
        f.level.destroyBlock(pos, false, f.owner);
    }

    static void tick(Player p) {
        if (!(p.level() instanceof ServerLevel level)) return;
        long now = level.getGameTime();
        if (now % 20 == 0 && fullSet(p)) {
            var effects = List.of(MobEffects.DAMAGE_BOOST, MobEffects.MOVEMENT_SPEED,
                    MobEffects.JUMP, MobEffects.DAMAGE_RESISTANCE, MobEffects.HEALTH_BOOST);
            int[] power = {1, 1, 1, 0, 4};
            for (int i = 0; i < power.length; i++)
                p.addEffect(new MobEffectInstance(effects.get(i), 60, power[i], true, false));
        }
        if (now % 20 == 0 && AbyssalAbilityManager.fullSet(p)) {
            p.addEffect(new MobEffectInstance(MobEffects.DAMAGE_BOOST, 60, 0, true, false));
            p.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SPEED, 60, 0, true, false));
            p.addEffect(new MobEffectInstance(MobEffects.JUMP, 60, 0, true, false));
            p.addEffect(new MobEffectInstance(MobEffects.HEALTH_BOOST, 60, 0, true, false));
        }

        CollapseActivation collapse = COLLAPSES.get(p.getUUID());
        if (collapse != null) {
            if (collapse.level != level || !p.isAlive() || !AbyssalAbilityManager.fullSet(p)) {
                COLLAPSES.remove(p.getUUID());
                discardCollapseDebris(collapse);
            } else {
                tickCollapse(p, collapse, now);
            }
        }

        Activation activation = ACTIVATIONS.get(p.getUUID());
   
... [truncated]

## Source: RiftLord.java

### java/com/example/riftlord/RiftLord.java (28235 bytes)

package com.example.riftlord;

import net.minecraft.core.Holder;
import net.minecraft.core.registries.Registries;
import net.minecraft.world.item.crafting.RecipeType;
import net.minecraft.world.item.crafting.RecipeSerializer;
import net.minecraft.world.item.crafting.SimpleCookingSerializer;
import net.minecraft.world.level.block.entity.BlockEntityType;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.MobCategory;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.item.*;
import net.minecraft.world.item.crafting.Ingredient;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.SoundType;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.fml.common.Mod;
import net.neoforged.fml.loading.FMLEnvironment;
import net.neoforged.neoforge.common.NeoForge;
import net.neoforged.neoforge.event.entity.player.PlayerEvent;
import net.neoforged.neoforge.event.tick.PlayerTickEvent;
import net.neoforged.neoforge.event.level.LevelEvent;
import net.neoforged.neoforge.event.server.ServerStoppingEvent;
import net.minecraft.server.level.ServerLevel;
import net.neoforged.neoforge.network.event.RegisterPayloadHandlersEvent;
import net.neoforged.neoforge.registries.DeferredHolder;
import net.neoforged.neoforge.registries.DeferredRegister;
import java.util.*;

@Mod(RiftLord.ID)
public class RiftLord {
    public static final String ID = "riftlord";
    static final DeferredRegister<Item> ITEMS = DeferredRegister.create(Registries.ITEM, ID);
    static final DeferredRegister<Block> BLOCKS = DeferredRegister.create(Registries.BLOCK, ID);
    static final DeferredRegister<BlockEntityType<?>> BLOCK_ENTITY_TYPES = DeferredRegister.create(Registries.BLOCK_ENTITY_TYPE, ID);
    static final DeferredRegister<EntityType<?>> ENTITY_TYPES = DeferredRegister.create(Registries.ENTITY_TYPE, ID);
    static final DeferredRegister<ArmorMaterial> MATERIALS = DeferredRegister.create(Registries.ARMOR_MATERIAL, ID);
    static final DeferredRegister<RecipeType<?>> RECIPE_TYPES = DeferredRegister.create(Registries.RECIPE_TYPE, ID);
    static final DeferredRegister<RecipeSerializer<?>> RECIPE_SERIALIZERS = DeferredRegister.create(Registries.RECIPE_SERIALIZER, ID);
    static final DeferredHolder<RecipeType<?>, RecipeType<RiftRefiningRecipe>> REFINING_TYPE =
            RECIPE_TYPES.register("refining", () -> RecipeType.<RiftRefiningRecipe>simple(ResourceLocation.fromNamespaceAndPath(ID, "refining")));
    static final DeferredHolder<RecipeSerializer<?>, RecipeSerializer<RiftRefiningRecipe>> REFINING_SERIALIZER =
            RECIPE_SERIALIZERS.register("refining", () -> new SimpleCookingSerializer<>(RiftRefiningRecipe::new, 240));

    static final Holder<ArmorMaterial> RIFT = MATERIALS.register("rift", () -> new ArmorMaterial(
            Map.of(ArmorItem.Type.HELMET, 3, ArmorItem.Type.CHESTPLATE, 8,
                   ArmorItem.Type.LEGGINGS, 6, ArmorItem.Type.BOOTS, 3),
            15, RiftSounds.ARMOR_EQUIP, () -> Ingredient.of(Items.NETHERITE_INGOT),
            List.of(new ArmorMaterial.Layer(ResourceLocation.fromNamespaceAndPath(ID, "rift"))),
            3f, 0.1f));

    // Separate mid-game cosmetic armor set. It has no set bonus or ability.
    static final Holder<ArmorMaterial> ABYSSAL = MATERIALS.register("abyssal", () -> new ArmorMaterial(
            Map.of(ArmorItem.Type.HELMET, 2, ArmorItem.Type.CHESTPLATE, 6,
                   ArmorItem.Type.LEGGINGS, 5, ArmorItem.Type.BOOTS, 2),
            14, RiftSounds.ARMOR_EQUIP, () -> Ingredient.of(Items.AMETHYST_SHARD),
            List.of(new ArmorMaterial.Layer(ResourceLocation.fromNamespaceAndPath(ID, "abyssal"))),
            0.0f, 0.0f));

    // Keep this order stable: Abilities.fullSet uses chestplate, leggings, boots.
    static final List<DeferredHolder<Item, ArmorItem>> ARMOR = List.of(
            armor("rift_chestplate", ArmorItem.Type.CHESTPLATE),
            armor("rift_leggings", ArmorItem.Type.LEGGINGS),
            armor("rift_boots", ArmorItem.Type.BOOTS));
    static final DeferredHolder<Item, ArmorItem> HELMET =
            armor("rift_helmet", ArmorItem.Type.HELMET);

    static DeferredHolder<Item, ArmorItem> abyssalArmor(String name, ArmorItem.Type type) {
        return ITEMS.register(name, () -> new ArmorItem(ABYSSAL, type,
                new Item.Properties().durability(type.getDurability(18))));
    }

    static final List<DeferredHolder<Item, ArmorItem>> ABYSSAL_ARMOR = List.of(
            abyssalArmor("abyssal_chestplate", ArmorItem.Type.CHESTPLATE),
            abyssalArmor("abyssal_leggings", ArmorItem.Type.LEGGINGS),
            abyssalArmor("abyssal_boots", ArmorItem.Type.BOOTS));
    static final DeferredHolder<Item, ArmorItem> ABYSSAL_HELMET =
            abyssalArmor("abyssal_helmet", ArmorItem.Type.HELMET);

    static DeferredHolder<Item, ArmorItem> armor(String name, ArmorItem.Type type) {
        return ITEMS.register(name, () -> new ArmorItem(RIFT, type,
                new Item.Properties().durability(type.getDurability(37))));
    }

    // Blood Monarch progression items.
    static final DeferredHolder<Item, Item> BLOOD_HEART = ITEMS.register("blood_heart",
            () -> new Item(new Item.Properties().fireResistant().stacksTo(1).rarity(Rarity.EPIC)));
    static final DeferredHolder<Item, Item> CRIMSON_SHARD = ITEMS.register("crimson_shard",
            () -> new Item(new Item.Properties().fireResistant().rarity(Rarity.RARE)));
    static final DeferredHolder<Item, Item> RIFT_THREAD = ITEMS.register("rift_thread",
            () -> new Item(new Item.Properties()));
    static final DeferredHolder<Item, Item> EXECUTIONER_BRAND = ITEMS.register("executioner_brand",
            () -> new Item(new Item.Properties()));
    static final DeferredHolder<Item, Item> SENTINEL_CORE = ITEMS.register("sentinel_core",
            () -> new Item(new Item.Properties()));
    static final DeferredHolder<Item, Item> BLADE_SHARD = ITEMS.register("blade_shard",
            () -> new Item(new Item.Properties()));
    static final DeferredHolder<Item, Item> RIFT_WEAVE = ITEMS.register("rift_weave",
            () -> new Item(new Item.Properties().stacksTo(1)));
    static final DeferredHolder<Item, Item> CLEAVER = ITEMS.register("executioner_cleaver",
            () -> new RiftGear.Cleaver());
    static final DeferredHolder<Item, Item> WARD_AMULET = ITEMS.register("ward_amulet",
            () -> new Item(new Item.Properties().stacksTo(1)));
    static final DeferredHolder<Item, Item> DUSK_BLADE = ITEMS.register("dusk_blade",
            () -> new RiftGear.DuskBlade());
    static final DeferredHolder<Item, Item> RIFT_SEAL = ITEMS.register("rift_seal",
            () -> new RiftGear.Seal());
    static final DeferredHolder<EntityType<?>, EntityType<Devourer>> DEVOURER = ENTITY_TYPES.register("devourer",
            () -> EntityType.Builder.of(Devourer::new, MobCategory.MONSTER)
                    .sized(2.2F, 4.0F).clientTrackingRange(12).build("riftlord:devourer"));
    static final DeferredHolder<Item, Item> RIFT_STAFF = ITEMS.register("rift_staff", () -> new RiftStaff());
    static final DeferredHolder<Item, Item> DEVOURER_SPAWN_EGG = ITEMS.register("devourer_spawn_egg",
            () -> new net.neoforged.neoforge.common.DeferredSpawnEggItem(DEVOURER, 0x180C22, 0xCD78FF, new Item.Properties()));
    static final DeferredHolder<Item, Item> RUBY = ITEMS.register("ruby",
            () -> new Item(new Item.Properties().fireResistant().rarity(Rarity.UNCOMMON)));
    static final DeferredHolder<Item, Item> REFINED_NETHERITE = ITEMS.register("refined_netherite",
            () -> new Item(new Item.Properties().fireResistant().rarity(Rarity.RARE)));
    static final DeferredHolder<Item, Item> MONARCH_METAL = ITEMS.register("monarch_metal",
            () -> new Item(new Item.Properties().fireResistant().rarity(Rarity.EPIC)));
    static final DeferredHolder<Item, Item> RIFT_CORE = ITEMS.register("rift_core",
            () -> new Item(new Item.Properties().fireResistant().stacksTo(1).rarity(Rarity.EPIC)));
    static final DeferredHolder<Item, RiftKunaiItem> RIFT_KUNAI = ITEMS.register("rift_kunai",
            () -> new RiftKunaiItem(new Item.Properties().fireResistant().stacksTo(1).rarity(Rarity.EPIC)));
    static final DeferredHolder<Item, RiftScytheItem> RIFT_SCYTHE = ITEMS.register("rift_scythe",
            () -> new RiftScytheItem(new Item.Properties().fireResistant().stacksTo(1).rarity(Rarity.EPIC)));

    // Dedicated machine: refined netherite can only be produced in this block.
    static final DeferredHolder<Block, Block> NETHERITE_REFINERY = BLOCKS.register("netherite_refinery",
            () -> new RiftRefineryBlock(BlockBehaviour.Properties.of().strength(5.0F, 12.0F)
                    .requiresCorrectToolForDrops().sound(SoundType.NETHERITE_BLOCK)
                    .lightLevel(state -> state.getValue(net.minecraft.world.level.block.state.properties.BlockStateProperties.LIT) ? 10 : 0)));
    static final DeferredHolder<Item, Item> NETHERITE_REFINERY_ITEM = ITEMS.register("netherite_refinery",
            () -> new BlockItem(NETHERITE_REFINERY.get(), new Item.Properties()));
    static final DeferredHolder<BlockEntityType<?>, BlockEntityType<RiftRefineryBlockEntity>> NETHERITE_REFINERY_ENTITY =
            BLOCK_ENTITY_TYPES.register("netherite_refinery", () -> BlockEntityType.Builder
                    .of(RiftRefineryBlockEntity::new, NETHERITE_REFINERY.get()).build(null));

    // Custom black/crimson decorative blocks shared by rift arenas and Crimson Bounds.
    static final DeferredHolder<Block, Block> RIFT_BRICK = BLOCKS.register("rift_brick",
            () -> new Block(BlockBehaviour.Properties.of().strength(4.5F, 12.0F).sound(SoundType.DEEPSLATE)));
    static final DeferredHolder<Block, Block> RIFT_RUNE = BLOCKS.register("rift_rune",
            () -> new Block(BlockBehaviour.Properties.of().strength(5.0F, 18.0F)
                    .lightLevel(state -> 6).sound(SoundType.DEEPSLATE)));
    static final DeferredHolder<Block, Block> RIFT_CRYSTAL = BLOCKS.register("rift_crystal",
            () -> new Block(BlockBehaviour.Properties.of().strength(3.0F, 10.0F)
                    .lightLevel(state -> 11).sound(SoundType.AMETHYST)));

    static final DeferredHolder<Item, Item> RIFT_BRICK_ITEM = ITEMS.register("rift_brick",
            () -> new BlockItem(RIFT_BRICK.get(), new Item.Properties()));
    static final DeferredHolder<Item, Item> RIFT_RUNE_ITEM = ITEMS.register("rift_rune",
            () -> new BlockItem(RIFT_RUNE.get(), new Item.Properties()));
    static final DeferredHolder<Item, Item> RIFT_CRYSTAL_ITEM = ITEMS.register("rift_crystal",
            () -> new BlockItem(RIFT_CRYSTAL.get(), new Item.Properties()));

    static final DeferredHolder<Block, Block> RIFT_PORTAL = BLOCKS.register("rift_portal",
            () -> new RiftPortalBlock(BlockBehaviour.Properties.of()
                    .noCollission().noOcclusion().strength(-1.0F, 3_600_000.0F)
                    .lightLevel(state -> state.getValue(RiftPortalBlock.CORE) ? 12 : 0).sound(SoundType.GLASS)));
    static final DeferredHolder<Item, Item> RIFT_PORTAL_ITEM = ITEMS.register("rift_portal",
            () -> new BlockItem(RIFT_PORTAL.get(), new Item.Properties()));
    static final DeferredHolder<BlockEntityType<?>, BlockEntityType<RiftPortalBlockEntity>> RIFT_PORTAL_ENTITY =
            BLOCK_ENTITY_TYPES.register("rift_portal", () -> BlockEntityType.Builder
                    .of(RiftPortalBlockEntity::new, RIFT_PORTAL.get()).build(null));

    static final DeferredHolder<Block, Block> RIFT_CACHE = BLOCKS.register("rift_cache",
            () -> new RiftCacheBlock(BlockBehaviour.Properties.of().strength(7.0F, 1_200.0F)
                    .requiresCorrectToolForDrops().sound(SoundType.NETHERITE_BLOCK).lightLevel(state -> 5)));
    static final DeferredHolder<Item, Item> RIFT_CACHE_ITEM = ITEMS.register("rift_cache",
            () -> new BlockItem(RIFT_CACHE.get(), new Item.Properties().stacksTo(1)));
    static final DeferredHolder<BlockEntityType<?>, BlockEntityType<RiftCacheBlockEntity>> RIFT_CACHE_ENTITY =
            BLOCK_ENTITY_TYPES.register("rift_cache", () -> BlockEntityType.Builder
                    .of(RiftCacheBlockEntity::new, RIFT_CACHE.get()).build(null));

    static final DeferredHolder<EntityType<?>, EntityType<RiftWolfRift>> RIFT_WOLF_RIFT = ENTITY_TYPES.register("rift_wolf_rift",
            () -> EntityType.Builder.of(RiftWolfRift::new, MobCategory.MISC)
                    .sized(2.5F, 3.3F).clientTrackingRange(12).updateInterval(1).build("riftlord:rift_wolf_rift"));

    static final DeferredHolder<EntityType<?>, EntityType<RiftWolf>> RIFT_WOLF = ENTITY_TYPES.register("rift_wolf",
            () -> EntityType.Builder.of(RiftWolf::new, MobCategory.CREATURE)
                    .sized(0.80F, 1.35F).clientTrackingRange(12).build("riftlord:rift_wolf"));
    static final DeferredHolder<EntityType<?>, EntityType<RiftEchoEntity>> RIFT_ECHO = ENTITY_TYPES.register("rift_echo",
            () -> EntityType.Builder.of(RiftEchoEntity::new, MobCategory.MISC)
                    .sized(0.62F, 1.82F).clientTrackingRange(12).updateInterval(1)
                    .build("riftlord:rift_echo"));

    static final DeferredHolder<Item, WolfGravestoneItem> WOLF_GRAVESTONE = ITEMS.register("wolf_gravestone",
            () -> new WolfGravestoneItem(new Item.Properties().fireResistant().stacksTo(1).rarity(Rarity.EPIC)));

    static final DeferredHolder<Item, Item> RIFT_WOLF_CALL = ITEMS.register("rift_wolf_call",
            () -> new RiftWolfSummonItem(new Item.Properties().fireResistant().stacksTo(1).rarity(Rarity.EPIC)));
    static final DeferredHolder<Item, SpawnEggItem> RIFT_WOLF_SPAWN_EGG = ITEMS.register("rift_wolf_spawn_egg",
            () -> new SpawnEggItem(RIFT_WOLF.get(), 0x170D18, 0xD51B3B, new Item.Properties()));

    static final DeferredHolder<EntityType<?>, EntityType<RiftMobs.RiftMage>> RIFT_MAGE = ENTITY_TYPES.register("rift_mage",
            () -> EntityType.Builder.of(RiftMobs.RiftMage::new, MobCategory.MONSTER)
                    .sized(0.82F, 2.10F).clientTrackingRange(10).build("riftlord:rift_mage"));
    static final DeferredHolder<EntityType<?>, EntityType<RiftMobs.RiftExecutioner>> RIFT_EXECUTIONER = ENTITY_TYPES.register("rift_executioner",
            () -> EntityType.Builder.of(RiftMobs.RiftExecutioner::new, MobCategory.MONSTER)
                    .sized(1.18F, 2.90F).clientTrackingRange(12).build("riftlord:rift_executioner"));
    static final DeferredHolder<EntityType<?>, EntityType<RiftMobs.RiftSentinel>> RIFT_SENTINEL = ENTITY_TYPES.register("rift_sentinel",
            () -> EntityType.Builder.of(RiftMobs.RiftSentinel::new, MobCategory.MONSTER)
                    .sized(0.95F, 2.85F).clientTrackingRange(12).build("riftlord:rift_sentinel"));
    static final DeferredHolder<EntityType<?>, EntityType<RiftMobs.FallenBlade>> FALLEN_BLADE = ENTITY_TYPES.register("fallen_blade",
            () -> EntityType.Builder.of(RiftMobs.FallenBlade::new, MobCategory.MONSTER)
                    .sized(0.7F, 1.95F).clientTrackingRange(12).build("riftlord:fallen_blade"));
    static final DeferredHolder<EntityType<?>, EntityType<RiftMobs.RiftStalker>> RIFT_STALKER = ENTITY_TYPES.register("rift_stalker",
            () -> EntityType.Builder.of(RiftMobs.RiftStalker::new, MobCategory.MONSTER)
                    .sized(0.92F, 3.1F).clientTrackingRange(16).build("riftlord:rift_stalker"));
    static final DeferredHolder<EntityType<?>, EntityType<RiftKunaiProjectile>> RIFT_KUNAI_PROJECTILE = ENTITY_TYPES.register("rift_kunai_projectile",
            () -> EntityType.Builder.<RiftKunaiProjectile>of(RiftKunaiProjectile::new, MobCategory.MISC)
                    .sized(0.22F, 0.22F).clientTrackingRange(8).updateInterval(1).build("riftlord:rift_kunai_projectile"));

    static final DeferredHolder<Item, Item> RIFT_MAGE_SPAWN_EGG = ITEMS.register("rift_mage_spawn_egg",
            () -> new SpawnEggItem(RIFT_MAGE.get(), 0x4A0A12, 0xE02040, new Item.Properties()));
    static final DeferredHolder<Item, Item> RIFT_EXECUTIONER_SPAWN_EGG = ITEMS.register("rift_executioner_spawn_egg",
            () -> new SpawnEggItem(RIFT_EXECUTIONER.get(), 0x1A0508, 0xC01830, new Item.Properties()));
    static final DeferredHolder<Item, Item> RIFT_SENTINEL_SPAWN_EGG = ITEMS.register("rift_sentinel_spawn_egg",
            () -> new SpawnEggItem(RIFT_SENTINEL.get(), 0x2A1018, 0xFF3040, new Item.Properties()));
    static final DeferredHolder<Item, Item> FALLEN_BLADE_SPAWN_EGG = ITEMS.register("fallen_blade_spawn_egg",
            () -> new SpawnEggItem(FALLEN_BLADE.get(), 0x180810, 0xFF5060, new Item.Properties()));

    static final DeferredHolder<Item, Item> RIFT_STALKER_SPAWN_EGG = ITEMS.register("rift_stalker_spawn_egg",
            () -> new SpawnEggItem(RIFT_STALKER.get(), 0x160D20, 0xF32B68, new Item.Properties()));
    static final DeferredHolder<EntityType<?>, EntityType<com.example.riftlord.herald.RiftHerald>> RIFT_HERALD =
            ENTITY_TYPES.register("rift_herald", () -> EntityType.Builder.of(
                    com.example.riftlord.herald.RiftHerald::new, MobCategory.MONSTER)
                    .sized(2.0F, 4.2F).clientTrackingRange(8).updateInterval(2).build("riftlord:rift_herald"));
    static final DeferredHolder<Item, Item> RIFT_HERALD_SPAWN_EGG = ITEMS.register("rift_herald_spawn_egg",
            () -> new SpawnEggItem(RIFT_HERALD.get(), 0x17070D, 0xE42A5D, new Item.Properties()));

    static final DeferredRegister<CreativeModeTab> TABS = DeferredRegister.create(Registries.CREATIVE_MODE_TAB, ID);

    static {
        TABS.register("main", () -> CreativeModeTab.builder()
                .title(Component.translatable("itemGroup.riftlord"))
                .icon(() -> new ItemStack(HELMET.get()))
                .displayItems((params, out) -> {
                    out.accept(HELMET.get());
                    ARMOR.forEach(a -> out.accept(a.get()));
                    out.accept(ABYSSAL_HELMET.get());
                    ABYSSAL_ARMOR.forEach(a -> out.accept(a.get()));
                    out.accept(BLOOD_HEART.get());
                    out.accept(CRIMSON_SHARD.get());
                    out.accept(RUBY.get());
                    out.accept(RIFT_THREAD.get());
                    out.accept(EXECUTIONER_BRAND.get());
                    out.accept(SENTINEL_CORE.get());
                    out.accept(BLADE_SHARD.get());
                    out.accept(RIFT_WEAVE.get());
                    out.accept(CLEAVER.get());
                    out.accept(WARD_AMULET.get());
                    out.accept(DUSK_BLADE.get());
                    out.accept(RIFT_SEAL.get());
                    out.accept(REFINED_NETHERITE.get());
                    out.accept(MONARCH_METAL.get());
                    out.accept(RIFT_CORE.get());
                    out.accept(RIFT_KUNAI.get());
                    out.accept(RIFT_SCYTHE.get());
                    out.accept(NETHERITE_REFINERY_ITEM.get());
                    out.accept(RIFT_BRICK_ITEM.get());
                    out.accept(RIFT_RUNE_ITEM.get());
                    out.accept(RIFT_CRYSTAL_ITEM.get());
                    out.accept(RIFT_CACHE_ITEM.get());
                    out.accept(RIFT_MAGE_SPAWN_EGG.get());
                    out.accept(RIFT_EXECUTIONER_SPAWN_EGG.get());
                    out.accept(RIFT_SENTINEL_SPAWN_EGG.get());
                    out.accept(FALLEN_BLADE_SPAWN_EGG.get());
                    out.accept(WOLF_GRAVESTONE.get());
                    out.accept(RIFT_WOLF_CALL.get());
                    out.accept(RIFT_WOLF_SPAWN_EGG.get());
                    out.accept(RIFT_STALKER_SPAWN_EGG.get());
                    out.accept(DEVOURER_SPAWN_EGG.get());
                    out.accept(RIFT_HERALD_SPAWN_EGG.get());
                    out.accept(RIFT_STAFF.get());
                    out.accept(RIFT_PORTAL_ITEM.get());
                })
                .build());
    }


    public RiftLord(IEventBus bus, net.neoforged.fml.ModContainer container) {
        RiftlordDiagnostics.boot();
        RiftWorldgen.register(bus);
        if (FMLEnvironment.dist.isClient()) container.registerConfig(net.neoforged.fml.config.ModConfig.Type.CLIENT, Fx.SPEC);
        RiftGear.init();
        RiftStaff.init();
        RiftSounds.REGISTER.register(bus);
        MATERIALS.register(bus);
        RECIPE_TYPES.register(bus);
        RECIPE_SERIALIZERS.register(bus);
        BLOCKS.register(bus);
        BLOCK_ENTITY_TYPES.register(bus);
        ENTITY_TYPES.register(bus);
        ITEMS.register(bus);
        bus.addListener((net.neoforged.neoforge.event.entity.EntityAttributeCreationEvent e) -> {
            e.put(RIFT_HERALD.get(), com.example.riftlord.herald.RiftHerald.attributes().build());
            e.put(RIFT_WOLF.get(), RiftWolf.createAttributes().build());
            e.put(RIFT_ECHO.get(), RiftEchoEntity.createAttributes().build());
            e.put(RIFT_MAGE.get(), RiftMobs.RiftMage.createAttributes().build());
            e.put(RIFT_EXECUTIONER.get(), RiftMobs.RiftExecutioner.createAttributes().build());
            e.put(RIFT_SENTINEL.get(), RiftMobs.RiftSentinel.createAttributes().build());
            e.put(FALLEN_BLADE.get(), RiftMobs.FallenBlade.createAttributes().build());
            e.put(RIFT_STALKER.get(), RiftMobs.RiftStalker.createAttributes().build());
            e.put(DEVOURER.get(), Devourer.createAttributes().build());
        });
        TABS.register(bus);
        NeoForge.EVENT_BUS.addListener((net.neoforged.neoforge.event.RegisterCommandsEvent e) ->
                RiftlordDiagnostics.register(e));
        NeoForge.EVENT_BUS.addListener((PlayerTickEvent.Post e) -> {
            if (e.getEntity() instanceof net.minecraft.server.level.ServerPlayer player
                    && player.tickCount % 20 == 0
                    && player.getVehicle() instanceof RiftWolf wolf) {
                RiftlordDiagnostics.event("WOLF_RIDE",
                        "player=" + player.getGameProfile().getName()
                                + " wolfId=" + wolf.getId()
                                + " wolfPos=" + wolf.blockPosition()
                                + " onGround=" + wolf.onGround()
                                + " velocity=" + wolf.getDeltaMovement()
                                + " passengers=" + wolf.getPassengers().size());
            }
        });
        NeoForge.EVENT_BUS.addListener((PlayerEvent.PlayerLoggedInEvent e) ->
                RiftlordDiagnostics.event("PLAYER_LOGIN", RiftlordDiagnostics.describe(e.getEntity())));
        NeoForge.EVENT_BUS.addListener((PlayerEvent.PlayerLoggedOutEvent e) ->
                RiftlordDiagnostics.event("PLAYER_LOGOUT", RiftlordDiagnostics.describe(e.getEntity())));
        NeoForge.EVENT_BUS.addListener((net.neoforged.neoforge.event.tick.ServerTickEvent.Pre e) ->
                RiftlordDiagnostics.tickStart());
        NeoForge.EVENT_BUS.addListener((net.neoforged.neoforge.event.tick.ServerTickEvent.Post e) ->
                RiftlordDiagnostics.tickEnd(e.getServer()));
        bus.addListener((RegisterPayloadHandlersEvent e) -> {
            var net = e.registrar("1");
            net.playToClient(RiftIntroPayload.TYPE, RiftIntroPayload.CODEC,
                    (payload, ctx) -> RiftIntroClient.accept(payload));
            net.playToServer(AbyssalAbilityPayload.TYPE, AbyssalAbilityPayload.CODEC, (payload, ctx) -> {
                RiftlordDiagnostics.event("ABYSSAL_ABILITY_PAYLOAD",
                        RiftlordDiagnostics.describe(ctx.player()) + " action=" + payload.action()
                                + " portalEntityId=" + payload.portalEntityId());
                AbyssalAbilityManager.handle(ctx.player(), payload.action(), payload.portalEntityId());
            });
            net.playToServer(UsePayload.TYPE, UsePayload.CODEC, (payload, ctx) -> {
                RiftlordDiagnostics.event("ABILITY_PAYLOAD",
                        RiftlordDiagnostics.describe(ctx.player()) + " ability=" + payload.ability());
                Abilities.use(ctx.player(), payload.ability());
            });
            net.playToClient(WorldSlashCooldownPayload.TYPE, WorldSlashCooldownPayload.CODEC,
                    (payload, ctx) -> ctx.enqueueWork(() -> Client.worldSlashCooldown(payload)));
            net.playToServer(RiftWolfJumpPayload.TYPE, RiftWolfJumpPayload.CODEC,
                    (payload, ctx) -> ctx.enqueueWork(() -> RiftWolf.handleJumpRequest(ctx.player(), payload.press())));
            net.playToClient(FxPayload.TYPE, FxPayload.CODEC,
                    (payload, ctx) -> ctx.enqueueWork(() -> SlashFx.add(payload)));
            net.playToClient(StormFxPayload.TYPE, StormFxPayload.CODEC,
                    (payload, ctx) -> ctx.enqueueWork(() -> StormClient.accept(payload)));
            net.playToClient(PhasePayload.TYPE, PhasePayload.CODEC,
                    (payload, ctx) -> ctx.enqueueWork(() -> PhaseClient.accept(payload)));

            net.playToClient(ScytheRiftPayload.TYPE, ScytheRiftPayload.CODEC, (payload, ctx) -> ScytheRiftClient.accept(payload));
            net.playToClient(PosePayload.TYPE, PosePayload.CODEC,
                    (payload, ctx) -> ctx.enqueueWork(() -> Client.abilityPose(payload)));
            net.playToClient(MeleeSlashPayload.TYPE, MeleeSlashPayload.CODEC,
                    (payload, ctx) -> ctx.enqueueWork(() -> MeleeSlashFx.add(payload)));
            net.playToClient(DomainFxPayload.TYPE, DomainFxPayload.CODEC,
                    (payload, ctx) -> ctx.enqueueWork(() -> Client.domainFx(payload)));
        });
        NeoForge.EVENT_BUS.addListener((PlayerTickEvent.Post e) -> {
            Abilities.tick(e.getEntity());
            AbyssalAbilityManager.tick(e.getEntity());
            SpatialInstability.tick(e.getEntity());
        });
        NeoForge.EVENT_BUS.addListener((PlayerEvent.PlayerLoggedOutEvent e) -> {
            Abilities.forget(e.getEntity());
            AbyssalAbilityManager.forget(e.getEntity());
        });
        NeoForge.EVENT_BUS.addListener((PlayerEvent.PlayerLoggedInEvent e) -> {
            RiftIntro.onLogin(e.getEntity());
            Abilities.syncWorldSlashCooldown(e.getEntity());
        });
        NeoForge.EVENT_BUS.addListener((PlayerTickEvent.Post e) -> RiftIntro.tick(e.getEntity()));
        NeoForge.EVENT_BUS.addListener((PlayerEvent.PlayerLoggedOutEvent e) -> RiftIntro.onLogout(e.getEntity()));
        NeoForge.EVENT_BUS.addListener((net.neoforged.neoforge.event.entity.living.LivingFallEvent e) -> RiftIntro.cancelFall(e));
        NeoForge.EVENT_BUS.addListener((net.neoforged.neoforge.event.tick.ServerTickEvent.Post e) -> {
            Abilities.serverTick(e.getServer());
            RiftWolfSummoning.serverTick(e.getServer());
            RiftArenaManager.serverTick(e.getServer());
            SpatialInstability.tickHerald(e.getServer().overworld());
        });
        NeoForge.EVENT_BUS.addListener((LevelEvent.Unload e) -> {
            if (e.getLevel() instanceof ServerLevel level) {
                Abilities.clearLevel(level);
                AbyssalAbilityManager.clearLevel(level);
            }
        });
        NeoForge.EVENT_BUS.addListener((ServerStoppingEvent e) -> {
            Abilities.clearAllDomains();
            AbyssalAbilityManager.clearAll();
        });
        // восстановить блоки, если прошлый запуск закончился вылетом
        NeoForge.EVENT_BUS.addListener((net.neoforged.neoforge.event.server.ServerStartedEvent e) ->
                e.getServer().getAllLevels().forEach(level -> Journal.of(level).restoreAll(level)));
        Phase.init();
        Abilities.init();
        AbyssalAbilityManager.init();
        RiftArenaManager.init();
        RiftKunaiManager.init();
        RiftStalkerManager.init();
        if (FMLEnvironment.dist.isClient()) Client.init(bus);
    }
}

## Source: Client.java

### java/com/example/riftlord/Client.java (44551 bytes)

package com.example.riftlord;

import com.mojang.blaze3d.platform.InputConstants;
import net.minecraft.client.DeltaTracker;
import net.minecraft.client.KeyMapping;
import net.minecraft.client.Minecraft;
import net.minecraft.client.model.PlayerModel;
import net.minecraft.client.renderer.entity.player.PlayerRenderer;
import net.neoforged.neoforge.client.event.EntityRenderersEvent;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.phys.Vec3;
import net.minecraft.world.phys.EntityHitResult;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.neoforged.neoforge.client.event.RegisterGuiLayersEvent;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.client.event.ClientTickEvent;
import net.neoforged.neoforge.client.event.RegisterKeyMappingsEvent;
import net.neoforged.neoforge.client.event.ViewportEvent;
import net.neoforged.neoforge.common.NeoForge;
import net.neoforged.neoforge.network.PacketDistributor;
import java.util.HashMap;
import java.util.Map;

final class Client {
    private record DomainAnimation(long startTick, Vec3 center) {}
    private record AbilityAnimation(int animation, long startTick) {}
    private static final Map<Integer, AbilityAnimation> ABILITY_ANIMATIONS = new HashMap<>();
    private record ActiveDomain(Vec3 center, ResourceLocation dimension, long lastSeenTick, long since, int remainingTicks, boolean collapsing) {}
    private static final Map<Integer, DomainAnimation> DOMAIN_ANIMATIONS = new HashMap<>();
    private static final Map<Integer, ActiveDomain> ACTIVE_DOMAINS = new HashMap<>();
    static void abilityPose(PosePayload payload) {
        Minecraft mc = Minecraft.getInstance();
        if (mc.level == null) return;
        ABILITY_ANIMATIONS.put(payload.entityId(), new AbilityAnimation(payload.animation(), payload.serverTick()));
    }

    private static float abilityTick(int entityId, double partial) {
        Minecraft mc = Minecraft.getInstance();
        if (mc.level == null) return -1.0f;
        AbilityAnimation animation = ABILITY_ANIMATIONS.get(entityId);
        if (animation == null) return -1.0f;
        return (float) (mc.level.getGameTime() - animation.startTick()) + (float) partial;
    }

    static void domainFx(DomainFxPayload payload) {
        Minecraft mc = Minecraft.getInstance();
        if (mc.level == null) return;
        Vec3 center = new Vec3(payload.centerX(), payload.centerY(), payload.centerZ());
        switch (payload.action()) {
            case 0 -> DOMAIN_ANIMATIONS.put(payload.entityId(), new DomainAnimation(payload.serverTick(), center));
            case 1 -> DOMAIN_ANIMATIONS.remove(payload.entityId());
            case 2 -> {
                DOMAIN_ANIMATIONS.remove(payload.entityId());
                ActiveDomain old = ACTIVE_DOMAINS.get(payload.entityId());
                ACTIVE_DOMAINS.put(payload.entityId(), new ActiveDomain(center, mc.level.dimension().location(),
                        mc.level.getGameTime(), old == null ? mc.level.getGameTime() : old.since(),
                        payload.remainingTicks(), false));
            }
            case 3 -> {
                DOMAIN_ANIMATIONS.remove(payload.entityId());
                ACTIVE_DOMAINS.remove(payload.entityId());
            }
            case 4 -> {
                ActiveDomain old = ACTIVE_DOMAINS.get(payload.entityId());
                if (old != null) {
                    ACTIVE_DOMAINS.put(payload.entityId(), new ActiveDomain(old.center(), old.dimension(),
                            mc.level.getGameTime(), old.since(), 0, true));
                }
            }
            default -> { }
        }
    }

    /** Deep black-crimson fog while the camera is inside a synchronized arena. */
    private static void darkenDomainFog(ViewportEvent.ComputeFogColor event) {
        Minecraft mc = Minecraft.getInstance();
        if (mc.player == null || mc.level == null) return;
        Vec3 cameraPosition = event.getCamera().getPosition();
        for (ActiveDomain active : ACTIVE_DOMAINS.values()) {
            if (active.dimension().equals(mc.level.dimension().location())
                    && mc.level.getGameTime() - active.lastSeenTick() <= 80L
                    && cameraPosition.distanceToSqr(active.center())
                    <= CrimsonDimension.RADIUS * CrimsonDimension.RADIUS) {
                event.setRed(event.getRed() * 0.12f + 0.055f);
                event.setGreen(event.getGreen() * 0.035f + 0.002f);
                event.setBlue(event.getBlue() * 0.035f + 0.004f);
                return;
            }
        }
    }

    private static float animationTickForLocalPlayer(double partialTick) {
        Minecraft mc = Minecraft.getInstance();
        if (mc.player == null || mc.level == null) return -1.0f;
        DomainAnimation animation = DOMAIN_ANIMATIONS.get(mc.player.getId());
        if (animation == null) return -1.0f;
        return (float) (mc.level.getGameTime() - animation.startTick()) + (float) partialTick;
    }

    private static void animateCamera(ViewportEvent.ComputeCameraAngles event) {
        if (RiftIntroClient.overrideCamera(event)) return;
        Minecraft mc = Minecraft.getInstance();
        if (mc.level != null) {
            float since = mc.level.getGameTime() - releaseTick + (float) event.getPartialTick();
            if (since < 10) {
                float kick = (1 - since / 10) * (float) Math.sin(since * 2.6);
                event.setRoll(event.getRoll() + kick * 2.5f);
                event.setPitch(event.getPitch() - (1 - since / 10) * 3f);
            }
        }
        float phaseTick = abilityTick(mc.player == null ? -1 : mc.player.getId(), event.getPartialTick());
        AbilityAnimation localAnimation = mc.player == null ? null : ABILITY_ANIMATIONS.get(mc.player.getId());
        if (localAnimation != null && localAnimation.animation() == 9 && phaseTick >= 0.0f && phaseTick < 42.0f) {
            float gather = smooth(phaseTick / 25.0f);
            float blast = smooth((phaseTick - 24.0f) / 2.2f)
                    * (1.0f - smooth((phaseTick - 30.0f) / 11.0f));
            float tremor = (float) Math.sin((phaseTick - 26.0f) * 3.4f) * blast;
            event.setPitch(event.getPitch() - 1.5f * gather + 3.4f * blast + tremor * 0.8f);
            event.setYaw(event.getYaw() + (float) Math.sin(phaseTick * 0.24f) * 1.2f * blast);
            event.setRoll(event.getRoll() + (float) Math.cos((phaseTick - 26.0f) * 2.7f) * 1.7f * blast);
        }
        if (mc.options.getCameraType().isFirstPerson()) return;
        if (localAnimation != null && phaseTick >= 0) {
            if (localAnimation.animation() == 7 && phaseTick < 120.0f) {
                // Staff cutscene: gather, raise the relic, follow the sky tear, then hit the reveal.
                float gather = smooth(phaseTick / 24.0f);
                float raise = smooth((phaseTick - 18.0f) / 42.0f);
                float reveal = smooth((phaseTick - 58.0f) / 34.0f);
                float seal = smooth((phaseTick - 104.0f) / 16.0f);
                float orbit = (float) Math.sin(phaseTick * 0.035f) * (1.0f + 2.0f * reveal);
                event.setYaw(event.getYaw() + orbit + 4.5f * reveal * (1.0f - seal));
                event.setPitch(event.getPitch() - 2.5f * gather - 11.0f * raise
                        + 4.0f * seal + 1.2f * (float) Math.sin(phaseTick * 0.55f) * reveal);
                event.setRoll(event.getRoll() + 1.6f * (float) Math.sin(phaseTick * 0.75f) * reveal
                        + 2.2f * (float) Math.sin((phaseTick - 112.0f) * 1.4f) * (1.0f - seal));
            } else if (phaseTick < 15.0f) {
                float p = smooth(phaseTick / 15.0f);
                if (localAnimation.animation() == 5) {
                    event.setPitch(event.getPitch() - 2.5f * p);
                    event.setYaw(event.getYaw() + 1.8f * (float) Math.sin(p * Math.PI));
                    event.setRoll(event.getRoll() + 0.6f * (float) Math.sin(p * Math.PI));
                } else if (localAnimation.animation() == 6) {
                    event.setPitch(event.getPitch() + 2.0f * p);
                    event.setRoll(event.getRoll() - 0.7f * (float) Math.sin(p * Math.PI));
                }
            }
        }
        float tick = animationTickForLocalPlayer(event.getPartialTick());
        if (tick < 0.0f || tick >= 120.0f) return;

        // Cinematic camera language inspired by God Wand's cutscene presentation:
        // a slow push-in, a small orbit during the reveal, then a short sealing impact.
        float gather = smooth(tick / 28.0f);
        float reveal = smooth((tick - 28.0f) / 30.0f);
        float rise = smooth((tick - 58.0f) / 34.0f);
        float seal = smooth((tick - 92.0f) / 22.0f);
        float impact = smooth((tick - 114.0f) / 6.0f);

        // A slow shoulder-level orbit, then a decisive upward tilt as the crimson shell opens.
        float orbit = (float) Math.sin(tick * 0.032f) * (0.8f + reveal * 2.4f);
        event.setYaw(event.getYaw() + orbit + 3.8f * reveal * (1.0f - seal));
        event.setPitch(event.getPitch() - 1.8f * gather - 4.8f * rise
                + 1.4f * seal + (float) Math.cos(tick * 1.65f) * 1.1f * impact);
        event.setRoll(event.getRoll() + (float) Math.sin(tick * 2.1f) * 0.9f * impact);
    }

    private static void zoomCamera(ViewportEvent.ComputeFov event) {
        Minecraft mc = Minecraft.getInstance();
        float phaseTick = mc.player == null ? -1.0f : abilityTick(mc.player.getId(), event.getPartialTick());
        AbilityAnimation localAnimation = mc.player == null ? null : ABILITY_ANIMATIONS.get(mc.player.getId());
        if (localAnimation != null && localAnimation.animation() == 9 && phaseTick >= 0.0f && phaseTick < 42.0f) {
            float gather = smooth(phaseTick / 25.0f);
            float blast = smooth((phaseTick - 24.0f) / 2.2f)
                    * (1.0f - smooth((phaseTick - 30.0f) / 11.0f));
            event.setFOV(event.getFOV() * (1.0f - 0.10f * gather + 0.055f * blast));
        }
        if (mc.options.getCameraType().isFirstPerson()) return;
        if (localAnimation != null && phaseTick >= 0 && phaseTick < 15
                && (localAnimation.animation() == 5 || localAnimation.animation() == 6)) {
            float amount = (float) Math.sin(Math.PI * phaseTick / 15.0f);
            event.setFOV(event.getFOV() * (1.0 - 0.035 * amount));
        }
        if (localAnimation != null && localAnimation.animation() == 7
                && phaseTick >= 0.0f && phaseTick < 120.0f) {
            float gather = smooth(phaseTick / 22.0f);
            float reveal = smooth((phaseTick - 44.0f) / 44.0f);
            float fade = 1.0f - smooth((phaseTick - 108.0f) / 12.0f);
            event.setFOV(event.getFOV() * (1.0 - 0.13 * gather * reveal * fade));
            return;
        }
        float tick = animationTickForLocalPlayer(event.getPartialTick());
        if (tick < 0.0f || tick >= 120.0f) return;
        float approach = smooth(tick / 30.0f);
        float release = 1.0f - smooth((tick - 92.0f) / 28.0f);
        float amount = Math.min(approach, release);
        event.setFOV(event.getFOV() * (1.0 - 0.09 * amount));
    }

    private static float smooth(float value) {
        float x = Math.max(0.0f, Math.min(1.0f, value));
        return x * x * (3.0f - 2.0f * x);
    }

    private static long releaseTick = -100;

    static boolean hasDomains() { return !DOMAIN_ANIMATIONS.isEmpty() || !ACTIVE_DOMAINS.isEmpty(); }

    static void drawDomains(org.joml.Matrix4f m, float partial) {
        var level = Minecraft.getInstance().level;
        if (level == null) return;
        long now = level.getGameTime();
        DOMAIN_ANIMATIONS.values().forEach(a -> DomainRender.draw(m, a.center(), now - a.startTick() + partial));
        // +80: активная территория продолжает анимацию с конца раскрытия
        ACTIVE_DOMAINS.values().forEach(a -> DomainRender.draw(m, a.center(), now - a.since() + 80 + partial));
    }

    private static boolean applyAbilityPose(PlayerModel<?> model, Player player, float partial) {
        AbilityAnimation animation = ABILITY_ANIMATIONS.get(player.getId());
        if (animation == null) return false;
        float age = abilityTick(player.getId(), partial);
        int duration = switch (animation.animation()) {
            case 0 -> 6;   // обычный удар кулаком
            case 1 -> 10;  // разрез
            case 2 -> 14;  // двойной разрез
            case 3 -> 30;  // мировой разрез
            case 5, 6 -> 15; // вход/выход из Изнанки
            case 7 -> 120; // призыв Алого Разлома посохом
            case 8 -> 14; // charged scythe air slash
            case 9 -> 42;  // пространственный Коллапс: замах, удар и отдача
            default -> 0;
        };
        if (duration == 0) return false;
        if (age >= duration || age < -1) {
            ABILITY_ANIMATIONS.remove(player.getId());
            return false;
        }
        float t = Math.max(0.0f, Math.min(1.0f, age / duration));
        float wind, hit, recover;
        switch (animation.animation()) {
            case 0 -> {
                wind = smooth(t / 0.22f);
                hit = smooth((t - 0.18f) / 0.28f);
                recover = smooth((t - 0.48f) / 0.52f);
                model.rightArm.xRot = -0.25f - 0.95f * wind + 2.45f * hit - 1.25f * recover;
                model.rightArm.zRot = -0.22f + 0.48f * hit;
                model.leftArm.xRot = -0.18f;
                model.body.yRot = -0.20f * hit;
                model.body.xRot = -0.10f * hit;
                model.head.yRot += -0.08f * hit;
            }
            case 1 -> {
                wind = smooth(t / 0.34f);
                hit = smooth((t - 0.28f) / 0.34f);
                recover = smooth((t - 0.62f) / 0.38f);
                model.rightArm.xRot = -0.65f - 1.65f * wind + 2.15f * hit - 0.35f * recover;
                model.rightArm.yRot = -0.10f - 0.50f * hit;
                model.rightArm.zRot = 0.32f - 0.90f * hit + 0.22f * recover;
                model.leftArm.xRot = -0.35f - 0.42f * hit;
                model.body.yRot = -0.48f * wind + 0.85f * hit - 0.20f * recover;
                model.body.xRot = -0.08f + 0.12f * hit;
                model.head.yRot += 0.14f * hit;
            }
            case 2 -> {
                float first = smooth(t / 0.42f);
                float second = smooth((t - 0.42f) / 0.42f);
                float settle = smooth((t - 0.82f) / 0.18f);
                model.rightArm.xRot = -0.35f - 1.9f * first + 2.45f * second - 0.25f * settle;
                model.leftArm.xRot = -0.25f - 0.35f * first - 1.95f * second + 1.15f * settle;
                model.rightArm.zRot = 0.25f - 0.75f * first;
                model.leftArm.zRot = -0.18f + 0.85f * second;
                model.body.yRot = -0.45f * first + 0.90f * second - 0.22f * settle;
                model.body.xRot = 0.10f * (first + second);
            }
            case 3 -> {
                float gather = smooth(t / 0.35f);
                float release = smooth((t - 0.34f) / 0.24f);
                float recoil = smooth((t - 0.64f) / 0.36f);
                model.rightArm.xRot = -0.25f - 2.15f * gather + 2.55f * release - 0.25f * recoil;
                model.leftArm.xRot = -0.25f - 2.05f * gather + 2.35f * release - 0.20f * recoil;
                model.rightArm.zRot = 0.35f - 0.58f * release;
                model.leftArm.zRot = -0.35f + 0.58f * release;
                model.body.xRot = -0.18f * gather + 0.30f * release - 0.08f * recoil;
                model.body.yRot = 0.12f * (float) Math.sin(t * Math.PI * 2.0);
                model.head.xRot -= 0.12f * gather;
                model.rightLeg.xRot = -0.08f * release;
                model.leftLeg.xRot = 0.08f * release;
            }
            case 5 -> {
                float raise = smooth(t / 0.48f);
                float spread = smooth((t - 0.42f) / 0.58f);
                model.rightArm.xRot = -0.15f - 2.15f * raise + 0.45f * spread;
                model.leftArm.xRot = -0.15f - 2.15f * raise + 0.45f * spread;
                model.rightArm.zRot = -0.22f - 0.58f * spread;
                model.leftArm.zRot = 0.22f + 0.58f * spread;
                model.body.xRot = -0.14f * raise + 0.12f * spread;
                model.head.xRot = -0.10f * raise;
                model.rightLeg.xRot = 0.08f * spread;
                model.leftLeg.xRot = 0.08f * spread;
            }
            case 6 -> {
                float drawIn = smooth(t / 0.42f);
                float returnOut = smooth((t - 0.40f) / 0.60f);
                model.rightArm.xRot = -1.95f + 0.70f * drawIn + 1.10f * returnOut;
                model.leftArm.xRot = -1.95f + 0.70f * drawIn + 1.10f * returnOut;
                model.rightArm.zRot = -0.72f + 0.48f * returnOut;
                model.leftArm.zRot = 0.72f - 0.48f * returnOut;
                model.body.xRot = 0.18f * drawIn - 0.16f * returnOut;
                model.head.xRot = 0.12f * drawIn - 0.12f * returnOut;
            }
            case 7 -> {
                // The right hand keeps the staff upright while the left hand channels the rift.
                float staffTime = age;
                float gather = smooth(staffTime / 24.0f);
                float raise = smooth((staffTime - 18.0f) / 42.0f);
                float release = smooth((staffTime - 58.0f) / 34.0f);
                float seal = smooth((staffTime - 104.0f) / 16.0f);
                if (staffTime < 24.0f) {
                    model.rightArm.xRot = -0.75f - 1.35f * gather;
                    model.rightArm.yRot = -0.12f;
                    model.rightArm.zRot = 0.28f * gather;
                    model.leftArm.xRot = -0.45f - 0.8f * gather;
                    model.leftArm.zRot = -0.25f * gather;
                    model.body.xRot = -0.08f * gather;
                } else {
                    model.rightArm.xRot = -2.10f - 0.55f * raise + 0.60f * seal;
                    model.rightArm.yRot = -0.12f + 0.16f * release;
                    model.rightArm.zRot = 0.28f + 0.18f * release;
                    model.leftArm.xRot = -1.25f - 0.85f * raise + 0.85f * seal;
                    model.leftArm.yRot = 0.28f + 0.50f * release;
                    model.leftArm.zRot = -0.35f - 0.35f * release + 0.35f * seal;
                    model.body.xRot = -0.08f - 0.20f * raise + 0.20f * seal;
                    model.body.yRot = 0.08f * (float) Math.sin(staffTime * 0.08f) * release;
                    model.head.xRot = -0.10f - 0.16f * raise + 0.16f * seal;
                }
            }
            case 9 -> {
                float gather = smooth(t / 0.62f);
                float release = smooth((t - 0.60f) / 0.10f);
                float recoil = smooth((t - 0.73f) / 0.27f);
                model.rightArm.xRot = -0.30f - 1.72f * gather + 2.65f * release - 0.55f * recoil;
                model.leftArm.xRot = -0.30f - 1.58f * gather + 2.42f * release - 0.48f * recoil;
                model.rightArm.zRot = 0.28f - 0.52f * gather - 0.25f * release;
                model.leftArm.zRot = -0.28f + 0.52f * gather + 0.25f * release;
                model.body.xRot = -0.16f * gather + 0.42f * release - 0.15f * recoil;
                model.body.yRot = 0.08f * (float) Math.sin(t * Math.PI * 2.0) * gather;
                model.head.xRot = -0.14f * gather + 0.19f * release - 0.05f * recoil;
                model.rightLeg.xRot = -0.08f * release;
                model.leftLeg.xRot = -0.08f * release;
            }
            default -> { return false; }
        }
        return true;
    }

    /** Замах при зарядке и синхронизированные позы способностей для всех видимых игроков. */
    static void pose(PlayerModel<?> model, Player player, float partial) {
        Minecraft mc = Minecraft.getInstance();
        if (mc.level == null) return;
        if (player == mc.player) {
            float since = mc.level.getGameTime() - releaseTick + partial;
            if (held > 0 && held <= CHARGE) {
                float p = smooth(held / (float) CHARGE);
                model.rightArm.xRot = -2.9f * p;
                model.rightArm.zRot = 0.35f * p;
                model.body.yRot = 0.35f * p;
            } else if (since < 10) {
                float p = smooth(since / 4f);
                model.rightArm.xRot = -2.9f + 2.5f * p;
                model.rightArm.zRot = 0.35f - 0.8f * p;
                model.body.yRot = 0.35f - 0.75f * p;
            }
        }
        if (applyAbilityPose(model, player, partial)) {
            model.hat.copyFrom(model.head);
            model.jacket.copyFrom(model.body);
            model.rightSleeve.copyFrom(model.rightArm);
            model.leftSleeve.copyFrom(model.leftArm);
            model.rightPants.copyFrom(model.rightLeg);
            model.leftPants.copyFrom(model.leftLeg);
            return;
        }
        DomainAnimation animation = DOMAIN_ANIMATIONS.get(player.getId());
        if (animation == null) return;
        float tick = (float) (mc.level.getGameTime() - animation.startTick()) + partial;
        if (tick >= 120.0f) return;

        float rightX, leftX, rightY, leftY, rightZ, leftZ;
        float bodyX = 0.0f, bodyY = 0.0f, headX = 0.0f;
        float rightLegX = 0.0f, leftLegX = 0.0f;

        if (tick < 25.0f) {
            // I — gather: arms curl upward as the energy condenses above the hands.
            float p = smooth(tick / 25.0f);
            rightX = leftX = -2.18f - 0.20f * p;
            rightY = -0.18f;
            leftY = 0.18f;
            rightZ = 0.18f + 0.12f * p;
            leftZ = -0.18f - 0.12f * p;
            bodyX = -0.10f * p;
            headX = -0.12f * p;
            rightLegX = 0.04f * p;
            leftLegX = 0.04f * p;
        } else if (tick < 55.0f) {
            // II — rupture: the arms sweep wide while the ground ring expands.
            float p = smooth((tick - 25.0f) / 30.0f);
            rightX = leftX = -2.38f + 0.78f * p;
            rightY = -0.18f - 0.42f * p;
            leftY = 0.18f + 0.42f * p;
            rightZ = 0.30f - 0.92f * p;
            leftZ = -0.30f + 0.92f * p;
            bodyX = -0.10f + 0.20f * p;
            bodyY = 0.10f * p;
            headX = -0.12f + 0.06f * p;
            rightLegX = -0.10f * p;
            leftLegX = 0.10f * p;
        } else if (tick < 90.0f) {
            // III — rise: both arms lift as the shell, islands and pillars emerge.
            float p = smooth((tick - 55.0f) / 35.0f);
            rightX = leftX = -1.60f - 1.18f * p;
            rightY = -0.60f + 0.32f * p;
            leftY = 0.60f - 0.32f * p;
            rightZ = -0.62f + 0.46f * p;
            leftZ = 0.62f - 0.46f * p;
            bodyX = 0.10f - 0.28f * p;
            bodyY = 0.06f * (1.0f - p);
            headX = -0.06f - 0.24f * p;
            rightLegX = -0.08f * (1.0f - p);
            leftLegX = 0.08f * (1.0f - p);
        } else {
            // IV — seal: hands draw together, the torso snaps forward, and the camera hits.
            float p = smooth((tick - 90.0f) / 30.0f);
            rightX = leftX = -2.78f + 0.30f * p;
            rightY = -0.28f + 0.18f * p;
            leftY = 0.28f - 0.18f * p;
            rightZ = -0.16f * (1.0f - p);
            leftZ = 0.16f * (1.0f - p);
            bodyX = -0.18f + 0.30f * p;
            bodyY = 0.0f;
            headX = -0.30f + 0.28f * p;
            rightLegX = 0.12f * (1.0f - p);
            leftLegX = 0.12f * (1.0f - p);
        }

        model.rightArm.xRot = rightX;
        model.leftArm.xRot = leftX;
        model.rightArm.yRot = rightY;
        model.leftArm.yRot = leftY;
        model.rightArm.zRot = rightZ;
        model.leftArm.zRot = leftZ;
        model.body.xRot = bodyX;
        model.body.yRot = bodyY;
        model.head.xRot = headX;
        model.rightLeg.xRot = rightLegX;
        model.leftLeg.xRot = leftLegX;
    }

    private static final KeyMapping[] KEYS = {
            key("rift_ability", InputConstants.KEY_R), key("double", InputConstants.KEY_G),
            key("world", InputConstants.KEY_V), key("domain", InputConstants.KEY_B),
            key("phase", InputConstants.KEY_H), key("chain", InputConstants.KEY_J)};

    private static KeyMapping key(String name, int code) {
        return new KeyMapping("key.riftlord." + name, code, "key.categories.riftlord");
    }

    private static final String[] NAMES = {"slash", "double", "world", "domain", "phase", "chain"};
    private static final KeyMapping ABYSSAL_KEY = key("abyssal", InputConstants.KEY_K);
    private static final KeyMapping ABYSSAL_ECHO_KEY = KEYS[0];
    private static final KeyMapping ABYSSAL_COLLAPSE_KEY = key("collapse", InputConstants.KEY_C);

    // Компактный список способностей в левом нижнем углу (мелкий шрифт, короткие названия)
    private static final float HUD_SCALE = 0.55f;

    private static void hud(GuiGraphics g, DeltaTracker delta) {
        Minecraft mc = Minecraft.getInstance();
        if (mc.player == null || mc.options.hideGui) return;
        boolean riftSet = Abilities.fullSet(mc.player);
        boolean abyssalSet = AbyssalAbilityManager.fullSet(mc.player);
        if (!riftSet && !abyssalSet) return;
        int lineHeight = 8;
        int total = (riftSet ? KEYS.length * lineHeight : 0) + (abyssalSet ? 32 : 0);
        g.pose().pushPose();
        g.pose().scale(HUD_SCALE, HUD_SCALE, 1f);
        int baseY = (int) (g.guiHeight() / HUD_SCALE) - total - 2;
        int row = 0;
        if (riftSet) for (int i = 0; i < KEYS.length; i++) {
            Component line = Component.empty().append(KEYS[i].getTranslatedKeyMessage())
                    .append(" ").append(Component.translatable("hud.riftlord." + NAMES[i]));
            g.drawString(mc.font, line, 2, baseY + row++ * lineHeight, 0xFFFFB040, true);
        }
        if (abyssalSet) {
            g.drawString(mc.font, ABYSSAL_KEY.getTranslatedKeyMessage().copy().append(" Изнанка"),
                    2, baseY + row++ * lineHeight, 0xFFB88CFF, true);
            g.drawString(mc.font, ABYSSAL_ECHO_KEY.getTranslatedKeyMessage().copy().append(" Эхо разлома"),
                    2, baseY + row++ * lineHeight, 0xFFFF7188, true);
            g.drawString(mc.font, ABYSSAL_COLLAPSE_KEY.getTranslatedKeyMessage().copy().append(" Коллапс"),
                    2, baseY + row++ * lineHeight, 0xFFFF5368, true);
            g.drawString(mc.font, Component.literal("ПКМ Выбрать разлом (только в Изнанке)"),
                    2, baseY + row * lineHeight, 0xFFB88CFF, true);
        }
        g.pose().popPose();
        ActiveDomain own = ACTIVE_DOMAINS.get(mc.player.getId());
        if (own != null && !own.collapsing()) {
            int left = (int) Math.max(0, own.remainingTicks()
                    - (mc.level.getGameTime() - own.lastSeenTick()));
            if (left > 0) {
                int width = Math.max(0, Math.min(100, left / 12));
                int x = g.guiWidth() / 2 - 50;
                g.fill(x, 8, x + 100, 12, 0xAA000000);
                g.fill(x, 8, x + width, 12, 0xFFD01830);
                g.drawCenteredString(mc.font, Integer.toString((left + 19) / 20) + "с",
                        g.guiWidth() / 2, 14, 0xFFFF657E);
            }
        }
    
        if (held > 0) {
            int charge = Math.min(CHARGE, held);
            int centerX = g.guiWidth() / 2;
            int panelX = centerX - 85;
            int panelY = g.guiHeight() - 58;
            g.fill(panelX, panelY, panelX + 170, panelY + 34, 0xC80A050B);
            g.fill(panelX, panelY, panelX + 170, panelY + 1, 0xFF8D1830);
            g.fill(panelX, panelY + 33, panelX + 170, panelY + 34, 0xFF501020);
            g.drawCenteredString(mc.font, Component.literal("МИРОВОЙ СЛЭШ"),
                    centerX, panelY + 3, 0xFFFF7188);

            int filled = charge * 20 / CHARGE;
            int barX = panelX + 6;
            int barY = panelY + 14;
            for (int i = 0; i < 20; i++) {
                int x = barX + i * 8;
                int color = i < filled ? 0xFFED294B : 0xFF35111D;
                if (i == filled - 1 && charge == CHARGE && mc.player.tickCount % 10 < 5) {
                    color = 0xFFFFA0B0;
                }
                g.fill(x, barY, x + 7, barY + 6, color);
                if (i < filled) g.fill(x, barY, x + 7, barY + 1, 0xFFFF8496);
            }
            String status = charge == CHARGE ? "ГОТОВО" : (charge * 100 / CHARGE) + "%";
            g.drawCenteredString(mc.font, Component.literal(status),
                    centerX, panelY + 23, charge == CHARGE ? 0xFFFFA0B0 : 0xFFD95A70);
        }
        int cooldownRemaining = worldSlashCooldownRemaining();
        if (worldSlashCooldownPrompt && cooldownRemaining > 0) {
            int centerX = g.guiWidth() / 2;
            int panelX = centerX - 85;
            int panelY = g.guiHeight() - 58;
            g.fill(panelX, panelY, panelX + 170, panelY + 34, 0xC80A050B);
            g.fill(panelX, panelY, panelX + 170, panelY + 1, 0xFF8D1830);
            g.drawCenteredString(mc.font, Component.literal("МИРОВОЙ СЛЭШ"),
                    centerX, panelY + 5, 0xFFFF7188);
            g.drawCenteredString(mc.font, Component.literal("ПЕРЕЗАРЯДКА: "
                    + ((cooldownRemaining + 19) / 20) + " с"),
                    centerX, panelY + 19, 0xFFD95A70);
        }
}

    /**
     * Picks the closest owned Abyssal rift along the player's view ray.
     * This deliberately ignores the global hitResult, which may point at the
     * trapped mob instead of one of the portals surrounding it.
     */
    private static RiftWolfRift getAimedAbyssalPortal(Minecraft mc) {
        if (mc.player == null || mc.level == null) return null;
        Vec3 from = mc.player.getEyePosition();
        Vec3 direction = mc.player.getLookAngle().normalize();
        Vec3 to = from.add(direction.scale(96.0));
        net.minecraft.world.phys.BlockHitResult blockHit = mc.level.clip(
                new net.minecraft.world.level.ClipContext(from, to,
                        net.minecraft.world.level.ClipContext.Block.COLLIDER,
                        net.minecraft.world.level.ClipContext.Fluid.NONE, mc.player));
        double maxDistance = blockHit.getType() == net.minecraft.world.phys.HitResult.Type.MISS
                ? from.distanceToSqr(to) : from.distanceToSqr(blockHit.getLocation()) + 0.04;
        net.minecraft.world.phys.AABB search = mc.player.getBoundingBox()
                .expandTowards(direction.scale(96.0)).inflate(3.0, 3.0, 3.0);
        RiftWolfRift best = null;
        double bestDistance = maxDistance;
        for (RiftWolfRift portal : mc.level.getEntitiesOfClass(RiftWolfRift.class, search,
                entity -> entity.isAlive()
                        && entity.getVisualType() == RiftWolfRift.TYPE_ABYSSAL
                        && entity.getAbyssalOwner() == mc.player.getId())) {
            var intersection = portal.getBoundingBox().inflate(0.90, 0.90, 0.90).clip(from, to);
            if (intersection.isEmpty()) continue;
            double distance = from.distanceToSqr(intersection.get());
            if (distance < bestDistance) {
                bestDistance = distance;
                best = portal;
            }
        }
        return best;
    }

    private static final int CHARGE = 30; // 1,5 секунды
    private static int held;
    private static long worldSlashCooldownUntil;
    private static boolean worldSlashCooldownPrompt;
    private static boolean wolfJumpKeyWasDown;

    static void worldSlashCooldown(WorldSlashCooldownPayload payload) {
        Minecraft mc = Minecraft.getInstance();
        held = 0;
        long remaining = Math.max(0L, payload.remainingTicks());
        worldSlashCooldownUntil = mc.level == null ? 0L : mc.level.getGameTime() + remaining;
        worldSlashCooldownPrompt = remaining > 0L && KEYS[2].isDown();
    }

    private static int worldSlashCooldownRemaining() {
        Minecraft mc = Minecraft.getInstance();
        if (mc.level == null) return 0;
        return (int) Math.max(0L, worldSlashCooldownUntil - mc.level.getGameTime());
    }

    private static void wolfJumpInput() {
        Minecraft mc = Minecraft.getInstance();
        boolean mountedOnRiftWolf = mc.player != null && mc.player.getVehicle() instanceof RiftWolf;
        boolean jumpDown = mountedOnRiftWolf && mc.options.keyJump.isDown();
        if (jumpDown && !wolfJumpKeyWasDown && mc.player.getVehicle() instanceof RiftWolf wolf) {
            int kind = wolf.performRiderJump(mc.player);
            if (kind > 0) PacketDistributor.sendToServer(new RiftWolfJumpPayload(kind));
        }
        wolfJumpKeyWasDown = jumpDown;
    }

    private static void charge() {
        Minecraft mc = Minecraft.getInstance();
        var player = mc.player;
        if (player == null || !Abilities.fullSet(player)) {
            held = 0;
            worldSlashCooldownPrompt = false;
            return;
        }
        if (!KEYS[2].isDown()) {
            held = 0;
            worldSlashCooldownPrompt = false;
            return;
        }
        int cooldownRemaining = worldSlashCooldownRemaining();
        if (cooldownRemaining > 0) {
            held = 0;
            worldSlashCooldownPrompt = true;
            return;
        }
        worldSlashCooldownPrompt = false;
        if (held > CHARGE) return; // чтобы повторить, отпустите кнопку
        held++;
        // Нарастающее красно-чёрное кольцо энергии вокруг руки во время зарядки.
        var level = player.level();
        var eye = player.getEyePosition();
        var look = player.getLookAngle();
        var right = net.minecraft.world.phys.Vec3.directionFromRotation(0, player.getYRot() + 90);
        var hand = eye.add(look.scale(0.48)).add(right.scale(0.38)).add(0, -0.32, 0);
        double radius = 0.18 + 0.42 * held / (double) CHARGE;
        for (int i = 0; i < 10; i++) {
            double a = i * Math.PI / 5 + held * 0.22;
            double x = hand.x + Math.cos(a) * radius;
            double y = hand.y + Math.sin(a) * radius;
            double z = hand.z + Math.sin(a * 1.7) * radius * 0.35;
            level.addParticle(net.minecraft.core.particles.ParticleTypes.SMOKE, x, y, z, 0, 0.015, 0);
            if (i % 2 == 0)
                level.addParticle(CrimsonDimension.scarletDust(0.75f), x, y, z, 0, 0.025, 0);
        }
        if (held % 5 == 0) {
            level.addParticle(net.minecraft.core.particles.ParticleTypes.FLASH, hand.x, hand.y, hand.z, 0, 0, 0);
            level.addParticle(net.minecraft.core.particles.ParticleTypes.CRIT, hand.x, hand.y, hand.z, 0.12, 0.12, 0.12);
        }
        if (held == CHARGE) {
            PacketDistributor.sendToServer(new UsePayload(2));
            releaseTick = level.getGameTime();
            level.playLocalSound(player.getX(), player.getY(), player.getZ(),
                    RiftSounds.SPATIAL_CUT.value(),
                    net.minecraft.sounds.SoundSource.PLAYERS, 0.94F, 0.82F, false);
            held++;
        }
    }

    private static void addBloodMonarchLayer(EntityRenderersEvent.AddLayers event) {
        for (var skin : event.getSkins()) {
            var renderer = event.getSkin(skin);
            if (renderer instanceof PlayerRenderer playerRenderer) {
                boolean slim = skin == net.minecraft.client.resources.PlayerSkin.Model.SLIM;
                var layer = slim ? net.minecraft.client.model.geom.ModelLayers.PLAYER_SLIM
                        : net.minecraft.client.model.geom.ModelLayers.PLAYER;
                try {
                    var field = net.minecraft.client.renderer.entity.LivingEntityRenderer.class.getDeclaredField("model");
                    field.setAccessible(true);
                    field.set(playerRenderer, new RiftPlayerModel(event.getEntityModels().bakeLayer(layer), slim));
                } catch (ReflectiveOperationException ex) {
                    com.mojang.logging.LogUtils.getLogger().warn("Rift Lord: анимации игрока отключены", ex);
                }
                playerRenderer.addLayer(new BloodMonarchArmorLayer(playerRenderer));
                playerRenderer.addLayer(new AbyssalArmorLayer(playerRenderer));
            }
        }
    }

    static void init(IEventBus bus) {
        PhaseClient.init();
        ScytheRiftClient.init();
        RiftIntroClient.init();
        StormClient.init();
        bus.addListener((net.neoforged.neoforge.client.event.EntityRenderersEvent.RegisterRenderers e) -> {
            e.registerBlockEntityRenderer(RiftLord.RIFT_PORTAL_ENTITY.get(), RiftPortalBlockRenderer::new);
            e.registerEntityRenderer(RiftLord.RIFT_WOLF_RIFT.get(), RiftWolfRiftRenderer::new);
            e.registerEntityRenderer(RiftLord.RIFT_HERALD.get(), com.example.riftlord.herald.client.HeraldRenderer::new);
            e.registerEntityRenderer(RiftLord.RIFT_WOLF.get(), RiftWolfModel.Renderer::new);
            e.registerEntityRenderer(RiftLord.RIFT_ECHO.get(), RiftEchoRenderer::new);
            e.registerEntityRenderer(RiftLord.RIFT_MAGE.get(), RiftMobClientModels.MageRenderer::new);
            e.registerEntityRenderer(RiftLord.RIFT_EXECUTIONER.get(), RiftMobClientModels.ExecutionerRenderer::new);
            e.registerEntityRenderer(RiftLord.RIFT_SENTINEL.get(), RiftMobClientModels.SentinelRenderer::new);
            e.registerEntityRenderer(RiftLord.FALLEN_BLADE.get(), RiftMobClientModels.BladeRenderer::new);
            e.registerEntityRenderer(RiftLord.RIFT_STALKER.get(), RiftMobClientModels.StalkerRenderer::new);
            e.registerEntityRenderer(RiftLord.RIFT_KUNAI_PROJECTILE.get(), RiftKunaiProjectileRenderer::new);
            e.registerEntityRenderer(RiftLord.DEVOURER.get(), RiftMobClientModels.DevourerRenderer::new);
        });
        bus.addListener((net.neoforged.neoforge.client.event.EntityRenderersEvent.RegisterLayerDefinitions e) -> {
            e.registerLayerDefinition(com.example.riftlord.herald.client.HeraldRenderer.LAYER, com.example.riftlord.herald.client.HeraldRenderer::layer);
            e.registerLayerDefinition(RiftWolfModel.LAYER, RiftWolfModel::createBodyLayer);
            e.registerLayerDefinition(RiftMobClientModels.MageModel.LAYER, RiftMobClientModels.MageModel::createBodyLayer);
            e.registerLayerDefinition(RiftMobClientModels.ExecutionerModel.LAYER, RiftMobClientModels.ExecutionerModel::createBodyLayer);
            e.registerLayerDefinition(RiftMobClientModels.SentinelModel.LAYER, RiftMobClientModels.SentinelModel::createBodyLayer);
            e.registerLayerDefinition(RiftMobClientModels.DevourerModel.LAYER, RiftMobClientModels.DevourerModel::createBodyLayer);
            e.registerLayerDefinition(RiftMobClientModels.BladeModel.LAYER, RiftMobClientModels.BladeModel::createBodyLayer);
            e.registerLayerDefinition(RiftMobClientModels.StalkerModel.LAYER, RiftMobClientModels.StalkerModel::createBodyLayer);
        });
        bus.addListener(Client::addBloodMonarchLayer);
        // Intercept the attack mapping before vanilla processes the swing and resets charge.
        NeoForge.EVENT_BUS.addListener((net.neoforged.neoforge.client.event.InputEvent.InteractionKeyMappingTriggered e) -> {
            net.minecraft.client.Minecraft minecraft = net.minecraft.client.Minecraft.getInstance();
            if (e.isUseItem() && minecraft.player != null && minecraft.level != null
                    && AbyssalAbilityManager.fullSet(minecraft.player) && minecraft.player.isInvisible()) {
                RiftWolfRift portal = getAimedAbyssalPortal(minecraft);
                if (portal != null) {
                    e.setCanceled(true);
                    e.setSwingHand(false);
                    PacketDistributor.sendToServer(new AbyssalAbilityPayload(1, portal.getId()));
                }
                return;
            }
            if (!e.isAttack() || e.getHand() != net.minecraft.world.InteractionHand.MAIN_HAND) return;
            if (minecraft.player == null || minecraft.hitResult == null) return;
            if (minecraft.hitResult.getType() != net.minecraft.world.phys.HitResult.Type.MISS) return;
            if (!minecraft.player.getMainHandItem().is(RiftLord.RIFT_SCYTHE.get())) return;
            if (minecraft.player.getAttackStrengthScale(0.0F) < 0.999F) return;
            PacketDistributor.sendToServer(new UsePayload(10));
            minecraft.player.resetAttackStrengthTicker();
        });
        NeoForge.EVENT_BUS.addListener(SlashFx::render);
        NeoForge.EVENT_BUS.addListener(MeleeSlashFx::render);
        NeoForge.EVENT_BUS.addListener((net.neoforged.neoforge.client.event.RenderLevelStageEvent event) -> StormClient.render(event));
        NeoForge.EVENT_BUS.addListener(Client::animateCamera);
        NeoForge.EVENT_BUS.addListener(Client::zoomCamera);
        NeoForge.EVENT_BUS.addListener(Client::darkenDomainFog);
        bus.addListener((RegisterGuiLayersEvent e) -> e.registerAboveAll(
                ResourceLocation.fromNamespaceAndPath(RiftLord.ID, "abilities"), Client::hud));
        bus.addListener((RegisterKeyMappingsEvent e) -> {
            for (KeyMapping k : KEYS) e.register(k);
            e.register(ABYSSAL_KEY);
            e.register(ABYSSAL_COLLAPSE_KEY);
        });
        NeoForge.EVENT_BUS.addListener((ClientTickEvent.Post e) -> {
            Minecraft mc = Minecraft.getInstance();
            if (mc.level == null) {
                DOMAIN_ANIMATIONS.clear();
                ABILITY_ANIMATIONS.clear();
                ACTIVE_DOMAINS.clear();
                worldSlashCooldownUntil = 0L;
                worldSlashCooldownPrompt = false;
                held = 0;
                wolfJumpKeyWasDown = false;
            } else {
                ABILITY_ANIMATIONS.entrySet().removeIf(entry ->
                        mc.level.getGameTime() - entry.getValue().startTick()
                                > (entry.getValue().animation() == 7 ? 120L : 80L)
                                || mc.level.getGameTime() < entry.getValue().startTick());
                DOMAIN_ANIMATIONS.entrySet().removeIf(entry ->
                        mc.level.getGameTime() - entry.getValue().startTick() > 120L);
                ACTIVE_DOMAINS.entrySet().removeIf(entry ->
                        !entry.getValue().dimension().equals(mc.level.dimension().location())
                                || mc.level.getGameTime() - entry.getValue().lastSeenTick() > 80L);
            }
            wolfJumpInput();
            for (int i = 0; i < KEYS.length; i++) {
                while (KEYS[i].consumeClick()) {
                    if (i == 0) {
                        // R is shared: route by the armor set actually worn.
                        if (mc.player != null && AbyssalAbilityManager.fullSet(mc.player)) {
                            PacketDistributor.sendToServer(new AbyssalAbilityPayload(2, -1));
                        } else if (mc.player != null && Abilities.fullSet(mc.player)) {
                            PacketDistributor.sendToServer(new UsePayload(0));
                        }
                    } else if (i != 2) {
                        PacketDistributor.sendToServer(new UsePayload(i));
                    }
                }
            }
            while (ABYSSAL_KEY.consumeClick())
                PacketDistributor.sendToServer(new AbyssalAbilityPayload(0, -1));
            while (ABYSSAL_COLLAPSE_KEY.consumeClick()) {
                if (mc.player != null && AbyssalAbilityManager.fullSet(mc.player))
                    PacketDistributor.sendToServer(new AbyssalAbilityPayload(3, -1));
            }
            charge();
            if (mc.level != null && !mc.isPaused())
                ACTIVE_DOMAINS.values().forEach(a -> DomainRender.particles(a.center()));
        });
    }
}

## Source: CitadelArchitecture.java

### java/com/example/riftlord/worldgen/CitadelArchitecture.java (9606 bytes)

package com.example.riftlord.worldgen;

/** Pure, deterministic geometry. No Minecraft state, RNG, entities or chunk access. */
public final class CitadelArchitecture {
    public static final int HALF_X=94, FRONT=134, BACK=94, DEPTH=62, HEIGHT=156;
    public enum Material { AIR, ROCK, BRICK, TILE, OBSIDIAN, CRIMSON, VEIN, GLASS }
    public interface Sink { void set(int x,int y,int z,Material material); }
    private final Sink sink;
    private final int ax,ay,az,bx,by,bz;
    public CitadelArchitecture(Sink sink,int ax,int ay,int az,int bx,int by,int bz) {
        this.sink=sink;this.ax=ax;this.ay=ay;this.az=az;this.bx=bx;this.by=by;this.bz=bz;
    }
    private void block(int x,int y,int z,Material m) {
        if(x>=ax&&x<=bx&&y>=ay&&y<=by&&z>=az&&z<=bz)sink.set(x,y,z,m);
    }
    private void fill(int x,int y,int z,int ex,int ey,int ez,Material m) {
        for(int i=Math.max(x,ax);i<=Math.min(ex,bx);i++)
            for(int k=Math.max(z,az);k<=Math.min(ez,bz);k++)
                for(int j=Math.max(y,ay);j<=Math.min(ey,by);j++)sink.set(i,j,k,m);
    }
    private boolean touches(int x,int z,int r) {return x+r>=ax&&x-r<=bx&&z+r>=az&&z-r<=bz;}
    public void generate() {
        island();
        // Terraces follow the island instead of a rectangular floating floor.
        for(int x=Math.max(-74,ax);x<=Math.min(74,bx);x++)for(int z=Math.max(-55,az);z<=Math.min(78,bz);z++) {
            if(x*x/5476.0+(z-12.0)*(z-12.0)/4356.0<1)fill(x,0,z,x,1,z,Material.TILE);
        }
        fill(-42,2,-33,42,3,61,Material.BRICK);
        for(int n=0;n<6;n++)fill(-13,2+n,-55+n*2,13,2+n,-44+n*2,Material.TILE);
        // Main cathedral and asymmetrical wing chapels.
        hall(0,7,23,24,39,32);
        hall(-43,4,19,12,24,24);hall(43,4,29,12,29,25);
        for(int side:new int[]{-1,1}) {
            int l=side<0?-34:24,r=side<0?-24:34;
            fill(l,7,10,r,7,18,Material.TILE);
            for(int z=10;z<=18;z+=8)fill(l,18,z,r,19,z,Material.OBSIDIAN);
            // Doorways connecting side wings and nave, cut after wall decoration.
            fill(l-2,8,11,r+2,14,16,Material.AIR);
        }
        tower(0,64,14,101,0);
        tower(-62,-24,11,65,1);tower(62,-15,12,79,2);
        tower(-63,51,10,87,3);tower(59,63,11,70,4);
        tower(-32,68,8,58,5);tower(32,71,7,73,6);
        wall(-62,-24,-63,51,16);wall(62,-15,59,63,20);
        wall(-63,51,-32,68,18);wall(32,71,59,63,22);
        fill(-25,2,-49,25,30,-43,Material.BRICK);
        arch(0,3,-50,10,25,8);
        tower(-23,-46,7,44,7);tower(23,-46,7,50,8);
        bridge();throne();
        // Floating crimson tear is separate from the tower roof, framed by broken rings.
        for(int y=107;y<=144;y++) {
            int r=Math.max(1,(int)(5*Math.sin(Math.PI*(y-106)/39.0)));
            fill(-r,y,63,r,y,65,Material.GLASS);block(0,y,64,Material.VEIN);
        }
        ring(0,123,64,25);ring(0,141,64,18);
        for(int i=0;i<9;i++) {
            double a=i*2.399963;int x=(int)(83*Math.cos(a)),z=(int)(79*Math.sin(a));
            if(z<-55&&Math.abs(x)<20)continue;
            fill(x-5,-8,z-5,x+5,-6,z+5,Material.ROCK);
            // Inverted shards taper downwards, detached from terrain.
            for(int y=-28;y<-8;y++){int r=(y+29)/4;fill(x-r,y,z-r,x+r,y,z+r,Material.OBSIDIAN);}
            fill(x-2,-5,z-2,x+2,5+i%4*3,z+2,Material.BRICK);
            fill(x,-5,z,x,3,z,Material.VEIN);
        }
    }
    private void island() {
        for(int x=Math.max(-79,ax);x<=Math.min(79,bx);x++)for(int z=Math.max(-65,az);z<=Math.min(85,bz);z++) {
            double d=x*x/6241.0+(z-10.0)*(z-10.0)/5625.0;
            double wave=.045*Math.sin(x*.31)+.035*Math.cos(z*.27)+.025*Math.sin((x+z)*.19);
            if(d>1+wave)continue;
            int bottom=-(int)(9+49*Math.pow(Math.max(0,1-d),.68));
            for(int y=Math.max(bottom,ay);y<=Math.min(0,by);y++) {
                boolean vein=Math.abs(Math.sin(x*.12+z*.16+y*.10)+.38*Math.sin(z*.39-y*.22))<.055;
                block(x,y,z,vein?Material.VEIN:((x+y+z)%13==0?Material.OBSIDIAN:Material.ROCK));
            }
        }
    }
    private void hall(int x,int y,int z,int rx,int h,int rz) {
        if(x+rx+9<ax||x-rx-9>bx||z+rz+2<az||z-rz-2>bz)return;
        // Clear only the planned indoor volume: no landscape-wide air box.
        fill(x-rx+2,y+2,z-rz+2,x+rx-2,y+h,z+rz-2,Material.AIR);
        fill(x-rx,y,z-rz,x+rx,y+1,z+rz,Material.TILE);
        fill(x-rx,y+2,z-rz,x-rx+2,y+h,z+rz,Material.BRICK);
        fill(x+rx-2,y+2,z-rz,x+rx,y+h,z+rz,Material.BRICK);
        fill(x-rx,y+2,z-rz,x+rx,y+h,z-rz+2,Material.BRICK);
        fill(x-rx,y+2,z+rz-2,x+rx,y+h,z+rz,Material.BRICK);
        arch(x,y+2,z-rz-1,Math.min(9,rx-4),h-5,5);
        for(int dx=-rx;dx<=rx;dx++) {
            int roof=y+h+(rx-Math.abs(dx))*2/3;
            fill(x+dx,roof,z-rz,x+dx,roof+1,z+rz,Material.OBSIDIAN);
        }
        for(int dz=-rz+7;dz<rz;dz+=10) {
            for(int side:new int[]{-1,1}) {
                int sx=x+side*rx,col=x+side*(rx-6);
                fill(sx-1,y+7,z+dz-2,sx+1,y+h-5,z+dz+2,Material.GLASS);
                fill(sx+side*2-1,y,z+dz-2,sx+side*2+1,y+h+3,z+dz+2,Material.OBSIDIAN);
                spire(sx+side*2,y+h+3,z+dz,2,12);
                fill(col-1,y+2,z+dz-1,col+1,y+h-1,z+dz+1,Material.OBSIDIAN);
                fill(col,y+5,z+dz-2,col,y+9,z+dz-2,Material.VEIN);
                for(int k=0;k<8;k++)fill(sx+side*k,y+h-k,z+dz,sx+side*k,y+h-k+2,z+dz,Material.BRICK);
            }
            for(int dx=-rx+3;dx<=rx-3;dx++) {
                int roof=y+h-2+(rx-Math.abs(dx))/3;
                fill(x+dx,roof,z+dz,x+dx,roof+1,z+dz,Material.CRIMSON);
            }
        }
        for(int floor:new int[]{12,24})if(floor<h-5)for(int side:new int[]{-1,1}) {
            int l=side<0?x-rx+3:x+rx-6,r=l+3;
            fill(l,y+floor,z-rz+3,r,y+floor,z+rz-3,Material.TILE);
            for(int k=0;k<floor;k++)fill(l,y+2+k,z-rz+4+k,r,y+2+k,z-rz+4+k,Material.TILE);
            int rail=side<0?r:l;
            for(int dz=-rz+3;dz<rz-3;dz+=2)fill(rail,y+floor+1,z+dz,rail,y+floor+2,z+dz,Material.OBSIDIAN);
        }
    }
    private void tower(int x,int z,int r,int h,int variant) {
        if(!touches(x,z,r+4))return;
        for(int y=Math.max(2,ay);y<=Math.min(h,by);y++) {
            int radius=r-(y>h-12?1:0);
            for(int dx=-radius;dx<=radius;dx++)for(int dz=-radius;dz<=radius;dz++) {
                int d=Math.abs(dx)+Math.abs(dz);if(d>radius+radius/2)continue;
                boolean shell=Math.abs(dx)>=radius-1||Math.abs(dz)>=radius-1||d>=radius+radius/2-1;
                Material m=Material.AIR;
                if(shell||y==2||y%17==0)m=y%17<2?Material.OBSIDIAN:Material.BRICK;
                if(shell&&(dx==0||dz==0)&&y%17>4&&y%17<13)m=y%6==0?Material.VEIN:Material.GLASS;
                block(x+dx,y,z+dz,m);
            }
        }
        for(int a:new int[]{-1,1})for(int b:new int[]{-1,1})spire(x+a*(r-2),h-2,z+b*(r-2),3,18+variant%3*3);
        spire(x,h,z,r-1,27+variant%4*3);arch(x,3,z-r-1,3,11,4);
        // Continuous 2-wide perimeter stairs; carve headroom through floor slabs.
        int edge=2*(r-4);
        for(int y=3;y<h-2;y++) {
            int t=(y-3)%(4*edge),k=t%edge-(r-4),s=t/edge;
            int dx=s==0?k:s==1?r-4:s==2?-k:-(r-4);
            int dz=s==0?-(r-4):s==1?k:s==2?r-4:-k;
            fill(x+dx,y+1,z+dz,x+dx+1,y+3,z+dz+1,Material.AIR);
            fill(x+dx,y,z+dz,x+dx+1,y,z+dz+1,Material.TILE);
        }
    }
    private void wall(int x,int z,int ex,int ez,int h) {
        int n=Math.max(Math.abs(ex-x),Math.abs(ez-z));
        for(int i=0;i<=n;i++) {
            int a=x+(ex-x)*i/n,b=z+(ez-z)*i/n;
            fill(a-2,2,b-2,a+2,h,b+2,Material.BRICK);
            fill(a-3,h+1,b-3,a+3,h+1,b+3,Material.TILE);
            if(i%6<3)for(int side:new int[]{-1,1})fill(a+side*3,h+2,b-1,a+side*3,h+3,b+1,Material.OBSIDIAN);
        }
    }
    private void bridge() {
        fill(-8,0,-132,8,1,-55,Material.BRICK);
        fill(-1,1,-132,1,1,-55,Material.CRIMSON);
        for(int z=-132;z<=-55;z++) {
            fill(-8,2,z,-8,3,z,Material.OBSIDIAN);fill(8,2,z,8,3,z,Material.OBSIDIAN);
            if(z%5==0)block(0,1,z,Material.VEIN);
        }
        for(int z=-126;z<=-60;z+=15) {
            spire(-9,2,z,2,12);spire(9,2,z,2,12);
            fill(-6,-3,z-2,6,-1,z+2,Material.OBSIDIAN);
            for(int y=-15;y<-4;y++){int r=(y+16)/3;fill(-r,y,z-r,r,y,z+r,Material.ROCK);}
        }
    }
    private void throne() {
        // Interior approach stairs meet the nave floor at y=8.
        for(int i=0;i<5;i++)fill(-10+i,9+i,34+i,10-i,9+i,47,Material.CRIMSON);
        fill(-3,14,44,3,16,48,Material.OBSIDIAN);fill(-3,17,47,3,26,48,Material.OBSIDIAN);
        spire(0,25,48,3,12);fill(0,18,46,0,23,46,Material.VEIN);
    }
    private void spire(int x,int y,int z,int r,int h) {
        if(!touches(x,z,r))return;
        for(int k=0;k<h;k++){int s=r*(h-k)/h;fill(x-s,y+k,z-s,x+s,y+k,z+s,Material.OBSIDIAN);}
    }
    private void arch(int x,int y,int z,int r,int h,int depth) {
        for(int dx=-r;dx<=r;dx++) {
            int top=h-Math.abs(dx)*h/(2*r);
            fill(x+dx,y,z,x+dx,y+top,z+depth,Material.AIR);
            fill(x+dx,y+top+1,z,x+dx,y+top+2,z+depth,Material.CRIMSON);
        }
    }
    private void ring(int x,int y,int z,int r) {
        for(int dx=-r;dx<=r;dx++)for(int dz=-r;dz<=r;dz++) {
            int d=dx*dx+dz*dz;
            if(d<=(r+1)*(r+1)&&d>=(r-1)*(r-1)&&!(dx>r/2&&dz>0))
                fill(x+dx,y,z+dz,x+dx,y+1,z+dz,(dx+dz)%5==0?Material.VEIN:Material.CRIMSON);
        }
    }
}

## Source: GrandCitadelPiece.java

### java/com/example/riftlord/worldgen/GrandCitadelPiece.java (3210 bytes)

package com.example.riftlord.worldgen;

import com.example.riftlord.RiftWorldgen;
import net.minecraft.core.BlockPos;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.util.RandomSource;
import net.minecraft.world.level.ChunkPos;
import net.minecraft.world.level.StructureManager;
import net.minecraft.world.level.WorldGenLevel;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.chunk.ChunkGenerator;
import net.minecraft.world.level.levelgen.structure.BoundingBox;
import net.minecraft.world.level.levelgen.structure.StructurePiece;
import net.minecraft.world.level.levelgen.structure.pieces.StructurePieceSerializationContext;

/** New piece ID preserves the exact bounds and algorithm of already saved legacy pieces. */
public final class GrandCitadelPiece extends StructurePiece {
    public GrandCitadelPiece(BlockPos min) {
        super(RiftWorldgen.RIFT_CITADEL_GRAND.get(), 0, new BoundingBox(
                min.getX(), min.getY(), min.getZ(),
                min.getX() + CitadelArchitecture.HALF_X * 2,
                min.getY() + CitadelArchitecture.DEPTH + CitadelArchitecture.HEIGHT,
                min.getZ() + CitadelArchitecture.FRONT + CitadelArchitecture.BACK));
    }
    public GrandCitadelPiece(StructurePieceSerializationContext context, CompoundTag tag) {
        super(RiftWorldgen.RIFT_CITADEL_GRAND.get(),tag);
    }
    @Override protected void addAdditionalSaveData(StructurePieceSerializationContext context, CompoundTag tag) {
        tag.putInt("ArchitectureVersion",2);
    }
    @Override public void postProcess(WorldGenLevel level,StructureManager manager,ChunkGenerator generator,
            RandomSource random,BoundingBox box,ChunkPos chunk,BlockPos pivot) {
        int x0=Math.max(box.minX(),Math.max(boundingBox.minX(),chunk.getMinBlockX()));
        int x1=Math.min(box.maxX(),Math.min(boundingBox.maxX(),chunk.getMaxBlockX()));
        int z0=Math.max(box.minZ(),Math.max(boundingBox.minZ(),chunk.getMinBlockZ()));
        int z1=Math.min(box.maxZ(),Math.min(boundingBox.maxZ(),chunk.getMaxBlockZ()));
        int y0=Math.max(box.minY(),Math.max(boundingBox.minY(),level.getMinBuildHeight()));
        int y1=Math.min(box.maxY(),Math.min(boundingBox.maxY(),level.getMaxBuildHeight()-1));
        if(x0>x1||y0>y1||z0>z1)return;
        int cx=boundingBox.minX()+CitadelArchitecture.HALF_X,cy=boundingBox.minY()+CitadelArchitecture.DEPTH,cz=boundingBox.minZ()+CitadelArchitecture.FRONT;
        BlockState[] palette={Blocks.CAVE_AIR.defaultBlockState(),Blocks.DEEPSLATE.defaultBlockState(),
                Blocks.POLISHED_BLACKSTONE_BRICKS.defaultBlockState(),Blocks.DEEPSLATE_TILES.defaultBlockState(),
                Blocks.OBSIDIAN.defaultBlockState(),Blocks.RED_NETHER_BRICKS.defaultBlockState(),
                RiftWorldgen.CITADEL_VEIN.get().defaultBlockState(),Blocks.RED_STAINED_GLASS.defaultBlockState()};
        BlockPos.MutableBlockPos pos=new BlockPos.MutableBlockPos();
        new CitadelArchitecture((x,y,z,m)->level.setBlock(pos.set(cx+x,cy+y,cz+z),palette[m.ordinal()],2),
                x0-cx,y0-cy,z0-cz,x1-cx,y1-cy,z1-cz).generate();
    }
}

## Source: RiftCitadelStructure.java

### java/com/example/riftlord/worldgen/RiftCitadelStructure.java (2462 bytes)

package com.example.riftlord.worldgen;

import com.mojang.serialization.MapCodec;
import net.minecraft.core.BlockPos;
import net.minecraft.world.level.ChunkPos;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.level.levelgen.structure.Structure;
import net.minecraft.world.level.levelgen.structure.StructureType;

import java.util.Optional;

/**
 * Тип структуры riftlord:rift_citadel.
 * Ищет точку генерации в небе (y >= 110, гарантированно выше рельефа) и добавляет один кусок-цитадель.
 */
public class RiftCitadelStructure extends Structure {
    private static final int MIN_SPAWN_DISTANCE_CHUNKS = 24;


    public static final MapCodec<RiftCitadelStructure> CODEC = simpleCodec(RiftCitadelStructure::new);
    public static final StructureType<RiftCitadelStructure> TYPE = () -> CODEC;

    public RiftCitadelStructure(StructureSettings settings) {
        super(settings);
    }

    @Override
    protected Optional<GenerationStub> findGenerationPoint(GenerationContext context) {
        ChunkPos cp = context.chunkPos();
        long chunkX = Math.floorDiv(cp.getMiddleBlockX(), 16);
        long chunkZ = Math.floorDiv(cp.getMiddleBlockZ(), 16);
        long safeRadius = MIN_SPAWN_DISTANCE_CHUNKS;
        if (chunkX * chunkX + chunkZ * chunkZ < safeRadius * safeRadius) {
            return Optional.empty();
        }
        int x = cp.getMiddleBlockX();
        int z = cp.getMiddleBlockZ();

        int surface = context.chunkGenerator().getFirstFreeHeight(
                x, z, Heightmap.Types.WORLD_SURFACE_WG,
                context.heightAccessor(), context.randomState());

        // висим в небе: минимум 32 блока над рельефом, но не ниже 110
        int wanted = Math.max(surface + 32, 110 + context.random().nextInt(40));
        int maxY = context.heightAccessor().getMaxBuildHeight() - CitadelArchitecture.HEIGHT - 4;
        int baseY = Math.min(wanted, maxY);

        BlockPos origin = new BlockPos(
                x - CitadelArchitecture.HALF_X,
                baseY - CitadelArchitecture.DEPTH,
                z - CitadelArchitecture.FRONT);

        return Optional.of(new GenerationStub(origin,
                builder -> builder.addPiece(new GrandCitadelPiece(origin))));
    }

    @Override
    public StructureType<?> type() {
        return TYPE;
    }
}

## Source: RiftCitadelPiece.java

### java/com/example/riftlord/worldgen/RiftCitadelPiece.java (41561 bytes)

package com.example.riftlord.worldgen;

import com.example.riftlord.RiftlordDiagnostics;

import com.example.riftlord.RiftWorldgen;

import net.minecraft.Util;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.util.RandomSource;
import net.minecraft.world.level.ChunkPos;
import net.minecraft.world.level.StructureManager;
import net.minecraft.world.level.WorldGenLevel;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.CrossCollisionBlock;
import net.minecraft.world.level.block.RedstoneLampBlock;
import net.minecraft.world.level.block.StairBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.chunk.ChunkGenerator;
import net.minecraft.world.level.levelgen.structure.BoundingBox;
import net.minecraft.world.level.levelgen.structure.StructurePiece;
import net.minecraft.world.level.levelgen.structure.pieces.StructurePieceSerializationContext;

/**
 * Riftkeep (Цитадель Раскола) — обломок крепости из другого измерения.
 * Всё строится процедурно кодом: ни .nbt-шаблонов, ни лута, ни мобов.
 *
 * Локальные координаты: (0, 0, 0) — центр острова на уровне пола двора.
 * +Z — к тронному залу, -Z — к обрывающемуся мосту, -Y — вниз (нижние залы / пустота).
 */
public class RiftCitadelPiece extends StructurePiece {

    // ------------------------------------------------------------------ границы
    public static final int HALF_X = 38;
    public static final int FRONT = 56;    // выступ по -Z (мост)
    public static final int BACK = 40;     // выступ по +Z
    public static final int DEPTH = 40;    // вниз по -Y (низ острова + сталактиты)
    public static final int HEIGHT = 62;   // вверх по +Y (шпили)
    public static final int SIZE_X = HALF_X * 2 + 1;
    public static final int SIZE_Y = DEPTH + HEIGHT + 1;
    public static final int SIZE_Z = FRONT + BACK + 1;

    // ------------------------------------------------------------------- палитра
    private static final BlockState AIR = Blocks.CAVE_AIR.defaultBlockState();

    private static final BlockState DEEPSLATE = Blocks.DEEPSLATE.defaultBlockState();
    private static final BlockState COBBLED_DEEP = Blocks.COBBLED_DEEPSLATE.defaultBlockState();
    private static final BlockState TUFF = Blocks.TUFF.defaultBlockState();
    private static final BlockState BLACKSTONE = Blocks.BLACKSTONE.defaultBlockState();
    private static final BlockState DEEP_BRICK = Blocks.DEEPSLATE_BRICKS.defaultBlockState();
    private static final BlockState DEEP_BRICK_CRACKED = Blocks.CRACKED_DEEPSLATE_BRICKS.defaultBlockState();
    private static final BlockState DEEP_TILE = Blocks.DEEPSLATE_TILES.defaultBlockState();
    private static final BlockState DEEP_TILE_CRACKED = Blocks.CRACKED_DEEPSLATE_TILES.defaultBlockState();
    private static final BlockState POLISHED_DEEP = Blocks.POLISHED_DEEPSLATE.defaultBlockState();
    private static final BlockState POLISHED_BLACK = Blocks.POLISHED_BLACKSTONE_BRICKS.defaultBlockState();
    private static final BlockState POLISHED_BLACK_CRACKED = Blocks.CRACKED_POLISHED_BLACKSTONE_BRICKS.defaultBlockState();
    private static final BlockState OBSIDIAN = Blocks.OBSIDIAN.defaultBlockState();
    private static final BlockState CRYING_OBSIDIAN = Blocks.CRYING_OBSIDIAN.defaultBlockState();
    private static final BlockState AMETHYST = Blocks.AMETHYST_BLOCK.defaultBlockState();
    private static final BlockState PURPLE_GLASS = Blocks.PURPLE_STAINED_GLASS.defaultBlockState();
    private static final BlockState RED_GLASS = Blocks.RED_STAINED_GLASS.defaultBlockState();
    private static final BlockState REDSTONE_BLOCK = Blocks.REDSTONE_BLOCK.defaultBlockState();
    private static final BlockState MAGMA = Blocks.MAGMA_BLOCK.defaultBlockState();
    private static final BlockState LAMP = Blocks.REDSTONE_LAMP.defaultBlockState().setValue(RedstoneLampBlock.LIT, true);
    private static final BlockState BARS = Blocks.IRON_BARS.defaultBlockState()
            .setValue(CrossCollisionBlock.NORTH, true)
            .setValue(CrossCollisionBlock.EAST, true)
            .setValue(CrossCollisionBlock.SOUTH, true)
            .setValue(CrossCollisionBlock.WEST, true);

    private static final BlockState[] TOP_INNER = {POLISHED_DEEP, DEEP_TILE, DEEP_TILE_CRACKED, DEEP_BRICK, BLACKSTONE};
    private static final BlockState[] TOP_RIM = {DEEPSLATE, COBBLED_DEEP, DEEP_BRICK_CRACKED, TUFF};
    private static final BlockState[] ROCK = {DEEPSLATE, DEEPSLATE, DEEPSLATE, COBBLED_DEEP, TUFF, BLACKSTONE};
    private static final BlockState[] CRACK = {REDSTONE_BLOCK, RED_GLASS, RED_GLASS, MAGMA, REDSTONE_BLOCK};
    private static final BlockState[] DECK = {DEEP_BRICK, DEEP_BRICK, DEEP_BRICK_CRACKED, DEEP_TILE, POLISHED_BLACK_CRACKED};
    private static final BlockState[] WALL = {POLISHED_BLACK, POLISHED_BLACK, DEEP_BRICK, DEEP_BRICK_CRACKED,
            BLACKSTONE, POLISHED_BLACK_CRACKED, OBSIDIAN};
    private static final BlockState[] RAIL = {POLISHED_BLACK, POLISHED_BLACK, POLISHED_BLACK_CRACKED, DEEP_BRICK};

    private final long seed;

    // ------------------------------------------------------------------ конструкторы

    public RiftCitadelPiece(BlockPos minCorner) {
        this(minCorner, seedFor(minCorner));
    }

    private RiftCitadelPiece(BlockPos minCorner, long seed) {
        super(RiftWorldgen.RIFT_CITADEL_PIECE.get(), 0, new BoundingBox(
                minCorner.getX(), minCorner.getY(), minCorner.getZ(),
                minCorner.getX() + SIZE_X - 1,
                minCorner.getY() + SIZE_Y - 1,
                minCorner.getZ() + SIZE_Z - 1));
        this.seed = seed;
    }

    public RiftCitadelPiece(StructurePieceSerializationContext context, CompoundTag tag) {
        super(RiftWorldgen.RIFT_CITADEL_PIECE.get(), tag);
        this.seed = tag.getLong("Seed");
    }

    private static long seedFor(BlockPos p) {
        long h = p.asLong() * 0x9E3779B97F4A7C15L + 0x2545F4914F6CDD1DL;
        return h ^ (h >>> 29);
    }

    @Override
    protected void addAdditionalSaveData(StructurePieceSerializationContext context, CompoundTag tag) {
        tag.putLong("Seed", this.seed);
    }

    // ------------------------------------------------------------------- генерация

    @Override
    public void postProcess(WorldGenLevel level, StructureManager structureManager, ChunkGenerator generator,
                            RandomSource random, BoundingBox box, ChunkPos chunkPos, BlockPos pivot) {
        String riftlordDiagDetail = "chunkBox=" + box + " pieceBox=" + this.boundingBox;
        long riftlordDiagStarted = RiftlordDiagnostics.begin("CITADEL_POST_PROCESS", riftlordDiagDetail);
        try {
        // Never let one structure-piece pass scan/write the complete citadel.
        // Clip the caller's region to the actual chunk being generated and to
        // this piece's own bounds. The chunk position is authoritative here.
        int minX = Math.max(Math.max(box.minX(), this.boundingBox.minX()), chunkPos.getMinBlockX());
        int maxX = Math.min(Math.min(box.maxX(), this.boundingBox.maxX()), chunkPos.getMaxBlockX());
        int minY = Math.max(box.minY(), this.boundingBox.minY());
        int maxY = Math.min(box.maxY(), this.boundingBox.maxY());
        int minZ = Math.max(Math.max(box.minZ(), this.boundingBox.minZ()), chunkPos.getMinBlockZ());
        int maxZ = Math.min(Math.min(box.maxZ(), this.boundingBox.maxZ()), chunkPos.getMaxBlockZ());
        if (minX > maxX || minY > maxY || minZ > maxZ) return;
        BoundingBox slice = new BoundingBox(minX, minY, minZ, maxX, maxY, maxZ);

        int cx = this.boundingBox.minX() + HALF_X;
        int baseY = this.boundingBox.minY() + DEPTH;
        int cz = this.boundingBox.minZ() + FRONT;

        // Each feature gets an independent deterministic random stream. This keeps
        // vertical chunk slices consistent when features outside that slice are skipped.
        if (cTouches(slice, cx, baseY, cz, -36, 36, -30, 30)
                && slice.maxY() >= baseY - 30 && slice.minY() <= baseY) {
            island(context(level, slice, cx, baseY, cz, 0x11L));
        }
        if (cTouches(slice, cx, baseY, cz, -32, 32, -28, 28)
                && slice.maxY() >= baseY - 1 && slice.minY() <= baseY) {
            cracks(context(level, slice, cx, baseY, cz, 0x22L));
        }
        if (cTouches(slice, cx, baseY, cz, -33, 33, -29, 29)
                && slice.maxY() >= baseY - 40 && slice.minY() <= baseY - 1) {
            stalactites(context(level, slice, cx, baseY, cz, 0x33L));
        }
        if (cTouches(slice, cx, baseY, cz, -38, 38, -34, 34)
                && slice.maxY() >= baseY - 19 && slice.minY() <= baseY + 22) {
            debris(context(level, slice, cx, baseY, cz, 0x44L));
        }
        if (cTouches(slice, cx, baseY, cz, -15, 15, -16, 9)
                && slice.maxY() >= baseY - 11 && slice.minY() <= baseY - 2) {
            prison(context(level, slice, cx, baseY, cz, 0x55L));
        }
        if (cTouches(slice, cx, baseY, cz, -4, 4, -8, 6)
                && slice.maxY() >= baseY - 10 && slice.minY() <= baseY + 1) {
            stairwell(context(level, slice, cx, baseY, cz, 0x66L));
        }
        if (cTouches(slice, cx, baseY, cz, -9, 9, -57, -22)
                && slice.maxY() >= baseY - 1 && slice.minY() <= baseY + 4) {
            bridge(context(level, slice, cx, baseY, cz, 0x77L));
            entryPlatform(context(level, slice, cx, baseY, cz, 0x88L));
        }
        if (cTouches(slice, cx, baseY, cz, -14, 14, -23, -17)
                && slice.maxY() >= baseY && slice.minY() <= baseY + 13) {
            gatehouse(context(level, slice, cx, baseY, cz, 0x99L));
        }
        if (cTouches(slice, cx, baseY, cz, -23, 23, -23, -9)
                && slice.maxY() >= baseY && slice.minY() <= baseY + 52) {
            tower(context(level, slice, cx, baseY, cz, 0xA1L), -16, -16, 5, 34, false);
            tower(context(level, slice, cx, baseY, cz, 0xA2L), 16, -16, 5, 34, true);
        }
        if (cTouches(slice, cx, baseY, cz, -16, 16, -19, 13)
                && slice.maxY() >= baseY && slice.minY() <= baseY + 11) {
            courtyard(context(level, slice, cx, baseY, cz, 0xB1L));
        }
        if (cTouches(slice, cx, baseY, cz, -5, 5, -11, 3)
                && slice.maxY() >= baseY + 1 && slice.minY() <= baseY + 18) {
            obelisk(context(level, slice, cx, baseY, cz, 0xC1L));
        }
        if (cTouches(slice, cx, baseY, cz - 6, -17, 17, 6, 35)
                && slice.maxY() >= baseY && slice.minY() <= baseY + 60) {
            // The keep floor now sits fully on the island; the floating bridge remains unchanged.
            keep(context(level, slice, cx, baseY, cz - 6, 0xD1L));
        }
    
        } catch (RuntimeException | Error failure) {
            RiftlordDiagnostics.failure("CITADEL_POST_PROCESS", riftlordDiagDetail, failure);
            throw failure;
        } finally {
            RiftlordDiagnostics.finish("CITADEL_POST_PROCESS", riftlordDiagDetail, riftlordDiagStarted);
        }
    }
    private Ctx context(WorldGenLevel level, BoundingBox box, int cx, int baseY, int cz, long salt) {
        return new Ctx(level, box, RandomSource.create(this.seed ^ salt), cx, baseY, cz);
    }

    private static boolean cTouches(BoundingBox box, int cx, int baseY, int cz,
                                    int minX, int maxX, int minZ, int maxZ) {
        int lx0 = box.minX() - cx;
        int lx1 = box.maxX() - cx;
        int lz0 = box.minZ() - cz;
        int lz1 = box.maxZ() - cz;
        return maxX >= lx0 && minX <= lx1 && maxZ >= lz0 && minZ <= lz1;
    }

    // =============================================================== остров

    private static final double RX = 31.0;
    private static final double RZ = 27.0;

    private static double islandDist(int x, int z) {
        double ang = Math.atan2(z, x);
        double wobble = 1.0 + 0.09 * Math.sin(ang * 3.0 + 1.3) + 0.05 * Math.sin(ang * 7.0 + 0.4);
        return Math.sqrt((x * x) / (RX * RX) + (z * z) / (RZ * RZ)) / wobble;
    }

    private static int columnDepth(int x, int z) {
        double d = islandDist(x, z);
        if (d >= 1.0) return 0;
        double t = 1.0 - d;
        double n = noise(x * 0.13, z * 0.13);
        int depth = (int) Math.round(30.0 * Math.pow(t, 0.8) * (0.8 + 0.45 * n));
        return Math.max(1, depth);
    }

    private static double noise(double a, double b) {
        double s = Math.sin(a * 12.9898 + b * 78.233) * 43758.5453;
        return s - Math.floor(s);
    }

    private void island(Ctx c) {
        int x0 = Math.max(-36, c.lx0), x1 = Math.min(36, c.lx1);
        int z0 = Math.max(-30, c.lz0), z1 = Math.min(30, c.lz1);
        for (int x = x0; x <= x1; x++) {
            for (int z = z0; z <= z1; z++) {
                int depth = columnDepth(x, z);
                if (depth <= 0) continue;

                double d = islandDist(x, z);
                if (c.containsY(0)) c.put(x, 0, z, Util.getRandom(d > 0.9 ? TOP_RIM : TOP_INNER, c.rng));

                for (int y = Math.min(-1, c.ly1); y >= Math.max(-depth, c.ly0); y--) {
                    c.put(x, y, z, rockBlock(c.rng, y, depth, x, z));
                }

                // светящаяся кромка снизу
                if (c.containsY(-1) && d > 0.86 && c.rng.nextInt(3) == 0) {
                    c.put(x, -1, z, c.rng.nextBoolean() ? RED_GLASS : MAGMA);
                }
            }
        }
    }

    private static BlockState rockBlock(RandomSource rng, int y, int depth, int x, int z) {
        double vein = noise(x * 0.11 + z * 0.05, z * 0.11 - x * 0.05 + 40.0);
        double f = (double) y / (double) depth;
        if (vein > 0.70 && y < -2 && f > 0.15) {
            return rng.nextInt(4) == 0 ? REDSTONE_BLOCK : (rng.nextBoolean() ? RED_GLASS : MAGMA);
        }
        return Util.getRandom(ROCK, rng);
    }

    /** Трещины на поверхности острова: случайные блуждания от центра к краям. */
    private void cracks(Ctx c) {
        for (int i = 0; i < 22; i++) {
            double a = c.rng.nextDouble() * Math.PI * 2.0;
            double px = Math.cos(a) * 3.0;
            double pz = Math.sin(a) * 3.0;
            int len = 10 + c.rng.nextInt(16);
            for (int s = 0; s < len; s++) {
                int ix = (int) Math.round(px);
                int iz = (int) Math.round(pz);
                if (columnDepth(ix, iz) > 0) {
                    c.put(ix, 0, iz, Util.getRandom(CRACK, c.rng));
                    if (c.rng.nextInt(4) == 0) c.put(ix, -1, iz, Util.getRandom(CRACK, c.rng));
                }
                a += (c.rng.nextDouble() - 0.5) * 0.9;
                px += Math.cos(a) * 0.9;
                pz += Math.sin(a) * 0.9;
            }
        }
    }

    /** Сталактиты под островом. */
    private void stalactites(Ctx c) {
        for (int i = 0; i < 170; i++) {
            double a = c.rng.nextDouble() * Math.PI * 2.0;
            double rr = Math.sqrt(c.rng.nextDouble()) * 0.85;
            int x = (int) Math.round(Math.cos(a) * RX * rr);
            int z = (int) Math.round(Math.sin(a) * RZ * rr);
            int depth = columnDepth(x, z);
            if (depth <= 2) continue;

            int len = 2 + c.rng.nextInt(10);
            if (x + 1 < c.lx0 || x - 1 > c.lx1 || z + 1 < c.lz0 || z - 1 > c.lz1) continue;
            int firstK = Math.max(0, -depth - c.ly1);
            int lastK = Math.min(len, -depth - c.ly0);
            RandomSource columnRng = RandomSource.create(this.seed ^ 0x33L
                    ^ ((long) i * 0x9E3779B97F4A7C15L));
            for (int k = firstK; k <= lastK; k++) {
                double rad = 1.4 * (1.0 - (double) k / (len + 1));
                int ir = (int) rad;
                int y = -depth - k;
                for (int dx = -ir; dx <= ir; dx++) {
                    for (int dz = -ir; dz <= ir; dz++) {
                        if (dx * dx + dz * dz > rad * rad) continue;
                        c.put(x + dx, y, z + dz, Util.getRandom(ROCK, columnRng));
                    }
                }
            }
        }
    }

    /** Парящие обломки вокруг острова. */
    private void debris(Ctx c) {
        for (int i = 0; i < 16; i++) {
            double a = c.rng.nextDouble() * Math.PI * 2.0;
            double dist = 1.05 + c.rng.nextDouble() * 0.12;
            int x = (int) Math.round(Math.cos(a) * RX * dist);
            int z = (int) Math.round(Math.sin(a) * RZ * dist);
            int y = -18 + c.rng.nextInt(40);
            int n = 1 + c.rng.nextInt(3);
            for (int k = 0; k < n; k++) {
                int dx = c.rng.nextInt(3) - 1;
                int dy = c.rng.nextInt(3) - 1;
                int dz = c.rng.nextInt(3) - 1;
                BlockState st;
                if (c.rng.nextInt(5) == 0) st = OBSIDIAN;
                else if (c.rng.nextInt(4) == 0) st = AMETHYST;
                else st = Util.getRandom(ROCK, c.rng);
                c.put(x + dx, y + dy, z + dz, st);
            }
        }
    }

    // ==================================================== нижние залы (тюрьма)

    private void prison(Ctx c) {
        if (!c.touches(-15, 15, -16, 9)) return;

        // сплошная «коробка» в толще острова
        for (int x = c.minX(-13); x <= c.maxX(13); x++) {
            for (int z = c.minZ(-14); z <= c.maxZ(7); z++) {
                for (int y = c.minY(-11); y <= c.maxY(-2); y++) {
                    c.put(x, y, z, DEEPSLATE);
                }
            }
        }

        // вырубаем зал: пол на y=-9, потолок на y=-4 (блок), внутри 6 блоков высоты
        for (int x = c.minX(-11); x <= c.maxX(11); x++) {
            for (int z = c.minZ(-12); z <= c.maxZ(5); z++) {
                for (int y = c.minY(-9); y <= c.maxY(-4); y++) {
                    c.put(x, y, z, AIR);
                }
            }
        }

        // пол
        for (int x = c.minX(-11); x <= c.maxX(11); x++) {
            for (int z = c.minZ(-12); z <= c.maxZ(5); z++) {
                c.put(x, -10, z, ((x * 7 + z * 3) % 11 == 0) ? DEEP_TILE_CRACKED : DEEP_TILE);
            }
        }

        // лампы в потолке коридора
        for (int z = -10; z <= 2; z += 6) {
            for (int x = -2; x <= 2; x++) {
                c.put(x, -3, z, (x == 0) ? LAMP : POLISHED_DEEP);
            }
        }

        // решётки-перегородки x = ±5 + стены камер
        for (int side = -1; side <= 1; side += 2) {
            int bx = side * 5;
            for (int z = c.minZ(-12); z <= c.maxZ(5); z++) {
                if (Math.floorMod(z + 12, 4) == 0) {
                    for (int y = c.minY(-9); y <= c.maxY(-4); y++) c.put(bx, y, z, POLISHED_DEEP);
                    for (int x = 5; x <= 11; x++) {
                        for (int y = c.minY(-9); y <= c.maxY(-4); y++) c.put(side * x, y, z, DEEPSLATE);
                    }
                } else {
                    for (int y = c.minY(-9); y <= c.maxY(-5); y++) c.put(bx, y, z, BARS);
                    c.put(bx, -4, z, POLISHED_DEEP);
                }
            }
        }

        // лужи «крови разлома» в камерах (красное стекло над лампой)
        for (int side = -1; side <= 1; side += 2) {
            for (int z = c.minZ(-12); z <= c.maxZ(5); z++) {
                if (Math.floorMod(z + 12, 4) == 0) continue;
                if (c.rng.nextInt(3) != 0) continue;
                int x = side * (6 + c.rng.nextInt(5));
                c.put(x, -10, z, RED_GLASS);
                c.put(x, -11, z, LAMP);
                if (c.rng.nextBoolean()) {
                    c.put(x, -10, z + (c.rng.nextBoolean() ? 1 : -1), RED_GLASS);
                }
            }
        }

        // пара луж в коридоре
        for (int i = 0; i < 6; i++) {
            int x = -3 + c.rng.nextInt(7);
            int z = -11 + c.rng.nextInt(15);
            if (Math.abs(x) <= 1 && z >= -6 && z <= 4) continue; // не мешаем лестнице
            c.put(x, -10, z, RED_GLASS);
            c.put(x, -11, z, LAMP);
        }
    }

    /** Лестница из двора вниз, в тюремный ярус. */
    private void stairwell(Ctx c) {
        if (!c.touches(-3, 3, -7, 5)) return;

        for (int z = -5; z <= 4; z++) {
            int stepY = z - 5;
            for (int x = -1; x <= 1; x++) {
                for (int y = Math.max(stepY + 1, c.ly0); y <= Math.min(0, c.ly1); y++) c.put(x, y, z, AIR);
                if (z < 4) {
                    c.put(x, stepY, z, stair(Direction.SOUTH));
                } else {
                    c.put(x, stepY, z, DEEP_TILE);
                }
            }
        }

        // ограда вокруг проёма
        for (int z = -6; z <= 3; z++) {
            c.put(-2, 1, z, BARS);
            c.put(2, 1, z, BARS);
        }
        for (int x = -2; x <= 2; x++) c.put(x, 1, -6, BARS);
    }

    private static boolean isStairOpening(int x, int z) {
        return Math.abs(x) <= 1 && z >= -5 && z <= 4;
    }

    // =============================================================== мост

    private void bridge(Ctx c) {
        if (!c.touches(-4, 4, -56, -34)) return;

        for (int z = -55; z <= -36; z++) {
            boolean gap = (z >= -47 && z <= -44);
            boolean ragged = (z <= -54);

            for (int x = -3; x <= 3; x++) {
                if (ragged && (Math.abs(x) == 3 || c.rng.nextInt(3) == 0)) continue;

                if (gap) {
                    if (Math.abs(x) >= 2 && c.rng.nextInt(4) != 0) c.put(x, 0, z, Util.getRandom(DECK, c.rng));
                    continue;
                }

                c.put(x, 0, z, Util.getRandom(DECK, c.rng));
                if (z >= -42) c.put(x, -1, z, DEEP_BRICK);
            }

            if (gap) continue;

            for (int sx = -1; sx <= 1; sx += 2) {
                int rx = sx * 3;
                if (c.rng.nextInt(7) != 0) c.put(rx, 1, z, Util.getRandom(RAIL, c.rng));
                if (z % 7 == 0 && c.rng.nextInt(5) != 0) {
                    for (int y = c.minY(1); y <= c.maxY(3); y++) c.put(rx, y, z, POLISHED_BLACK);
                    c.put(rx, 4, z, LAMP);
                }
            }
        }
    }

    // ======================================================== платформа входа

    private void entryPlatform(Ctx c) {
        if (!c.touches(-8, 8, -38, -22)) return;

        for (int x = -6; x <= 6; x++) {
            for (int z = -36; z <= -24; z++) {
                boolean edge = (Math.abs(x) == 6 || z == -36);
                if (edge && c.rng.nextInt(4) == 0) continue;
                c.put(x, 0, z, Util.getRandom(DECK, c.rng));
                if (z <= -28) c.put(x, -1, z, DEEP_BRICK);
            }
        }

        // полуразрушенный парапет
        for (int z = -35; z <= -25; z++) {
            for (int sx = -1; sx <= 1; sx += 2) {
                if (c.rng.nextInt(3) != 0) c.put(sx * 6, 1, z, POLISHED_BLACK_CRACKED);
                if (z % 5 == 0 && c.rng.nextInt(3) != 0) {
                    c.put(sx * 6, 2, z, POLISHED_BLACK);
                    c.put(sx * 6, 3, z, LAMP);
                }
            }
        }
    }

    // ============================================================== ворота

    private void gatehouse(Ctx c) {
        if (!c.touches(-14, 14, -22, -18)) return;

        for (int x = -12; x <= 12; x++) {
            for (int z = -21; z <= -19; z++) {
                for (int y = c.minY(0); y <= c.maxY(12); y++) {
                    if (inGateArch(x, y)) continue;
                    c.put(x, y, z, Util.getRandom(WALL, c.rng));
                }
                if (c.containsY(13) && (x + z) % 2 == 0 && c.rng.nextInt(3) != 0) c.put(x, 13, z, POLISHED_BLACK);
            }
        }
    }

    private static boolean inGateArch(int x, int y) {
        int ax = Math.abs(x);
        if (ax <= 3 && y <= 5) return true;
        if (ax <= 2 && y == 6) return true;
        if (ax <= 1 && y == 7) return true;
        return ax == 0 && y == 8;
    }

    // =============================================================== башни

    private void tower(Ctx c, int tx, int tz, int radius, int height, boolean observatory) {
        if (!c.touches(tx - radius - 1, tx + radius + 1, tz - radius - 1, tz + radius + 1)) return;

        int dxMin = Math.max(-radius, c.lx0 - tx);
        int dxMax = Math.min(radius, c.lx1 - tx);
        int dzMin = Math.max(-radius, c.lz0 - tz);
        int dzMax = Math.min(radius, c.lz1 - tz);

        // оболочка
        for (int y = c.minY(0); y <= c.maxY(height); y++) {
            for (int dx = dxMin; dx <= dxMax; dx++) {
                for (int dz = dzMin; dz <= dzMax; dz++) {
                    double d = Math.sqrt(dx * dx + dz * dz);
                    if (d > radius + 0.3 || d < radius - 1.2) continue;
                    if (isTowerWindow(y, dx, dz)) continue;
                    c.put(tx + dx, y, tz + dz, Util.getRandom(WALL, c.rng));
                }
            }
        }

        // этажи-мини-арены
        for (int fy = Math.max(10, ((Math.max(10, c.ly0) + 9) / 10) * 10); fy < height && fy <= c.ly1; fy += 10) {
            int sx = stairX(tx, radius, fy);
            int sz = stairZ(tz, radius, fy);
            for (int dx = dxMin; dx <= dxMax; dx++) {
                for (int dz = dzMin; dz <= dzMax; dz++) {
                    double d = Math.sqrt(dx * dx + dz * dz);
                    if (d > radius - 1.2) continue;
                    int wx = tx + dx, wz = tz + dz;
                    if (Math.abs(wx - sx) <= 1 && Math.abs(wz - sz) <= 1) continue;
                    c.put(wx, fy, wz, DEEP_TILE);
                }
            }
        }

        // винтовая лестница
        for (int y = c.minY(0); y <= Math.min(height - 1, c.ly1); y++) {
            int sx = stairX(tx, radius, y);
            int sz = stairZ(tz, radius, y);
            c.put(sx, y, sz, stair(tangent(y)));
        }

        // зубцы
        if (c.containsY(height + 1)) {
        for (int dx = dxMin; dx <= dxMax; dx++) {
            for (int dz = dzMin; dz <= dzMax; dz++) {
                double d = Math.sqrt(dx * dx + dz * dz);
                if (d <= radius + 0.3 && d > radius - 1.2 && ((dx + dz) & 1) == 0) {
                    c.put(tx + dx, height + 1, tz + dz, POLISHED_BLACK);
                }
            }
        }

        }

        // шпиль
        spire(c, tx, tz, height + 2, radius - 1, radius + 10);

        // руны на полу Обсерватории
        if (observatory) runeFloor(c, tx, tz, 20, radius - 2);
    }

    private static int stairX(int tx, int radius, int y) {
        return tx + (int) Math.round(Math.cos(y * 0.6) * (radius - 2.0));
    }

    private static int stairZ(int tz, int radius, int y) {
        return tz + (int) Math.round(Math.sin(y * 0.6) * (radius - 2.0));
    }

    private static Direction tangent(int y) {
        double a = y * 0.6;
        double dx = -Math.sin(a);
        double dz = Math.cos(a);
        if (Math.abs(dx) > Math.abs(dz)) return dx > 0 ? Direction.EAST : Direction.WEST;
        return dz > 0 ? Direction.SOUTH : Direction.NORTH;
    }

    private static boolean isTowerWindow(int y, int dx, int dz) {
        int m = y % 8;
        if (m < 4 || m > 5) return false;
        return Math.abs(dx) <= 1 || Math.abs(dz) <= 1;
    }

    private void runeFloor(Ctx c, int tx, int tz, int y, int r) {
        if (!c.containsY(y)) return;
        for (int dx = Math.max(-r, c.lx0 - tx); dx <= Math.min(r, c.lx1 - tx); dx++) {
            for (int dz = Math.max(-r, c.lz0 - tz); dz <= Math.min(r, c.lz1 - tz); dz++) {
                double d = Math.sqrt(dx * dx + dz * dz);
                if (d > r - 0.5 && d <= r + 0.5) {
                    c.put(tx + dx, y, tz + dz, ((dx + dz) & 1) == 0 ? REDSTONE_BLOCK : AMETHYST);
                }
            }
        }
    }

    /** Конус-шпиль. */
    private void spire(Ctx c, int sx, int sz, int baseY, int baseR, int height) {
        for (int i = Math.max(0, c.ly0 - baseY); i < height && i <= c.ly1 - baseY; i++) {
            double r = baseR * (1.0 - (double) i / height);
            if (r < 0.4) break;
            int ir = (int) Math.ceil(r);
            for (int dx = Math.max(-ir, c.lx0 - sx); dx <= Math.min(ir, c.lx1 - sx); dx++) {
                for (int dz = Math.max(-ir, c.lz0 - sz); dz <= Math.min(ir, c.lz1 - sz); dz++) {
                    if (dx * dx + dz * dz > r * r + 0.6) continue;
                    BlockState st;
                    if (i > height * 0.7 && c.rng.nextInt(4) == 0) {
                        st = c.rng.nextBoolean() ? AMETHYST : PURPLE_GLASS;
                    } else if (c.rng.nextInt(9) == 0) {
                        st = CRYING_OBSIDIAN;
                    } else {
                        st = Util.getRandom(WALL, c.rng);
                    }
                    c.put(sx + dx, baseY + i, sz + dz, st);
                }
            }
        }
        if (c.containsY(baseY + height)) c.put(sx, baseY + height, sz, AMETHYST);
        if (c.containsY(baseY + height + 1)) c.put(sx, baseY + height + 1, sz, PURPLE_GLASS);
    }

    // =============================================================== двор

    private void courtyard(Ctx c) {
        if (!c.touches(-14, 14, -17, 11)) return;

        final int ccx = 0, ccz = -3;
        for (int x = c.minX(-14); x <= c.maxX(14); x++) {
            for (int z = c.minZ(-17); z <= c.maxZ(11); z++) {
                double dx = x - ccx;
                double dz = z - ccz;
                double d = Math.sqrt(dx * dx + dz * dz);

                if (d <= 10.0) {
                    if (isStairOpening(x, z)) continue;
                    BlockState st;
                    if (d > 9.0) st = POLISHED_BLACK;
                    else if (d > 5.2 && d < 6.4) st = Util.getRandom(CRACK, c.rng);
                    else st = (((x + z) & 1) == 0) ? DEEP_TILE : POLISHED_DEEP;
                    c.put(x, 0, z, st);
                } else if (d <= 12.4) {
                    if (isCourtyardGate(x, z)) continue;

                    double f = Math.atan2(dz, dx) / (Math.PI / 6.0);
                    f = f - Math.floor(f);

                    if (f < 0.22) {
                        for (int y = c.minY(0); y <= c.maxY(10); y++) c.put(x, y, z, POLISHED_BLACK);
                        if (c.containsY(11)) c.put(x, 11, z, POLISHED_BLACK_CRACKED);
                    } else {
                        double g = (f - 0.22) / 0.78;
                        int h = (int) Math.floor(6.0 + 3.0 * Math.sin(Math.PI * g));
                        for (int y = Math.max(h, c.ly0); y <= Math.min(10, c.ly1); y++) c.put(x, y, z, Util.getRandom(WALL, c.rng));
                        if (Math.abs(g - 0.5) < 0.07) c.put(x, 11, z, LAMP);
                        else if (Math.abs(g - 0.5) < 0.16) c.put(x, 11, z, POLISHED_BLACK);
                    }
                }
            }
        }
    }

    private static boolean isCourtyardGate(int x, int z) {
        return Math.abs(x) <= 4 && (z <= -11 || z >= 6);
    }

    /** Расколотый обелиск в центре двора. */
    private void obelisk(Ctx c) {
        if (!c.touches(-4, 4, -7, 1)) return;

        int ox = 0, oz = -3;

        // ступенчатое основание
        for (int dx = -3; dx <= 3; dx++) {
            for (int dz = -3; dz <= 3; dz++) {
                if (Math.abs(dx) == 3 && Math.abs(dz) == 3) continue;
                c.put(ox + dx, 1, oz + dz, POLISHED_BLACK);
            }
        }
        for (int dx = -2; dx <= 2; dx++) {
            for (int dz = -2; dz <= 2; dz++) {
                c.put(ox + dx, 2, oz + dz, POLISHED_BLACK_CRACKED);
            }
        }

        // ствол 3x3 с трещиной света внутри
        for (int y = c.minY(3); y <= c.maxY(15); y++) {
            for (int dx = -1; dx <= 1; dx++) {
                for (int dz = -1; dz <= 1; dz++) {
                    BlockState st;
                    if (dx == 0 && dz == 0) {
                        st = (y % 4 == 0) ? LAMP : RED_GLASS;
                    } else if ((y + dx + dz) % 5 == 0 && c.rng.nextInt(2) == 0) {
                        st = Util.getRandom(CRACK, c.rng);
                    } else {
                        st = POLISHED_BLACK;
                    }
                    c.put(ox + dx, y, oz + dz, st);
                }
            }
        }

        // отколотый верх + кристалл
        c.put(ox + 1, 15, oz + 1, AIR);
        c.put(ox + 1, 14, oz + 1, AIR);
        c.put(ox + 1, 13, oz + 1, POLISHED_BLACK_CRACKED);
        c.put(ox - 1, 15, oz - 1, AIR);
        c.put(ox, 16, oz, AMETHYST);
        c.put(ox, 17, oz, CRYING_OBSIDIAN);
        c.put(ox, 18, oz, PURPLE_GLASS);
        c.put(ox + 1, 16, oz, PURPLE_GLASS);
        c.put(ox, 16, oz + 1, PURPLE_GLASS);
    }

    // ================================================== тронный зал + донжон

    private void keep(Ctx c) {
        final int x0 = -14, x1 = 14, z0 = 9, z1 = 30, wallTop = 21, roofY = 22;
        if (!c.touches(x0 - 2, x1 + 2, z0 - 2, z1 + 4)) return;

        if (c.containsY(0)) {
        // пол с узором разлома
        for (int x = c.minX(-13); x <= c.maxX(13); x++) {
            for (int z = c.minZ(10); z <= c.maxZ(29); z++) {
                BlockState st = (((x + z) & 1) == 0) ? DEEP_TILE : POLISHED_DEEP;
                double d = Math.sqrt(x * x + (z - 18) * (z - 18));
                if (d > 5.2 && d < 6.4) st = Util.getRandom(CRACK, c.rng);
                if (Math.abs(x) + Math.abs(z - 18) <= 2) st = Util.getRandom(CRACK, c.rng);
                if (x == 0 && z == 18) st = LAMP;
                c.put(x, 0, z, st);
            }
        }

        }

        // стены + проём входа + дыра в небо за троном
        for (int x = c.minX(x0); x <= c.maxX(x1); x++) {
            for (int z = c.minZ(z0); z <= c.maxZ(z1); z++) {
                boolean edge = (x == x0 || x == x1 || z == z0 || z == z1);
                if (!edge) continue;
                for (int y = c.minY(0); y <= c.maxY(wallTop); y++) {
                    if (z == z0 && isDoorway(x, y)) continue;
                    if (z == z1 && isSkyHole(x, y, 6)) continue;
                    BlockState st = (z == z1 && isSkyHole(x, y, 7)) ? OBSIDIAN : Util.getRandom(WALL, c.rng);
                    c.put(x, y, z, st);
                }
            }
        }

        if (c.containsY(roofY)) {
        // крыша с круглым проёмом над троном
        for (int x = c.minX(x0); x <= c.maxX(x1); x++) {
            for (int z = c.minZ(z0); z <= c.maxZ(z1); z++) {
                if (isRoofHole(x, z, 6)) continue;
                c.put(x, roofY, z, Util.getRandom(WALL, c.rng));
            }
        }

        }

        if (c.containsY(roofY + 1)) {
        // парапет
        for (int x = c.minX(x0); x <= c.maxX(x1); x++) {
            for (int z = c.minZ(z0); z <= c.maxZ(z1); z++) {
                boolean edge = (x == x0 || x == x1 || z == z0 || z == z1);
                if (edge && ((x + z) & 1) == 0) c.put(x, roofY + 1, z, POLISHED_BLACK);
            }
        }

        }

        // колонны
        int[] cz = {13, 18, 23, 28};
        for (int z : cz) {
            if (z < c.lz0 || z > c.lz1) continue;
            for (int side = -1; side <= 1; side += 2) {
                int x = side * 9;
                c.put(x, 0, z, POLISHED_BLACK_CRACKED);
                for (int y = c.minY(1); y <= c.maxY(wallTop); y++) {
                    c.put(x, y, z, (y == 5 || y == 15) ? CRYING_OBSIDIAN : POLISHED_BLACK);
                }
            }
        }

        // балконы по бокам
        for (int side = -1; side <= 1; side += 2) {
            for (int x = Math.max(10, side > 0 ? c.lx0 : -c.lx1); x <= Math.min(13, side > 0 ? c.lx1 : -c.lx0); x++) {
                for (int z = c.minZ(11); z <= c.maxZ(28); z++) c.put(side * x, 9, z, DEEP_TILE);
            }
            for (int z = c.minZ(11); z <= c.maxZ(28); z++) {
                c.put(side * 10, 10, z, ((z & 3) == 0) ? POLISHED_BLACK : BARS);
                c.put(side * 10, 11, z, ((z & 3) == 0) ? POLISHED_BLACK : BARS);
            }
        }

        // подиум
        for (int x = -6; x <= 6; x++) {
            for (int z = 23; z <= 29; z++) c.put(x, 1, z, POLISHED_BLACK);
        }
        for (int x = -4; x <= 4; x++) {
            for (int z = 25; z <= 29; z++) c.put(x, 2, z, POLISHED_BLACK_CRACKED);
        }
        for (int x = -2; x <= 2; x++) {
            for (int z = 26; z <= 29; z++) c.put(x, 3, z, POLISHED_BLACK);
        }

        // трон из обсидиана и кристалла
        for (int x = -1; x <= 1; x++) {
            for (int z = 26; z <= 28; z++) c.put(x, 4, z, OBSIDIAN);
        }
        for (int x = -2; x <= 2; x++) {
            for (int y = c.minY(4); y <= c.maxY(12); y++) {
                if (Math.abs(x) == 2 && y > 9) continue;
                BlockState st = OBSIDIAN;
                if (y >= 11) st = AMETHYST;
                else if (y >= 9) st = c.rng.nextBoolean() ? CRYING_OBSIDIAN : PURPLE_GLASS;
                c.put(x, y, 29, st);
            }
        }
        for (int side = -1; side <= 1; side += 2) {
            for (int z = 26; z <= 28; z++) c.put(side, 5, z, OBSIDIAN);
            c.put(side * 3, 4, 29, CRYING_OBSIDIAN);
            c.put(side * 3, 5, 29, AMETHYST);
        }

        // главный шпиль и малые шпили по углам крыши
        spire(c, 0, 16, roofY + 1, 5, 36);
        spire(c, -13, 10, roofY + 1, 2, 12);
        spire(c, 13, 10, roofY + 1, 2, 12);
        spire(c, -13, 29, roofY + 1, 2, 12);
        spire(c, 13, 29, roofY + 1, 2, 12);
    }

    private static boolean isDoorway(int x, int y) {
        int ax = Math.abs(x);
        if (ax <= 3 && y <= 7) return true;
        if (ax <= 2 && y == 8) return true;
        return ax == 0 && y == 9;
    }

    private static boolean isSkyHole(int x, int y, int r) {
        return x * x + (y - 10) * (y - 10) < r * r;
    }

    private static boolean isRoofHole(int x, int z, int r) {
        return x * x + (z - 27) * (z - 27) < r * r;
    }

    // ============================================================== утилиты

    private static BlockState stair(Direction facing) {
        return Blocks.DEEPSLATE_TILE_STAIRS.defaultBlockState().setValue(StairBlock.FACING, facing);
    }

    /**
     * Контекст генерации: текущий чанк (box) + детерминированный рандом структуры.
     * Всё, что вне box, молча отбрасывается, поэтому каждый чанк строит только свою часть.
     */
    private final class Ctx {
        final WorldGenLevel level;
        final BoundingBox box;
        final RandomSource rng;
        final int ox, oy, oz;
        final int lx0, lx1, ly0, ly1, lz0, lz1;

        Ctx(WorldGenLevel level, BoundingBox box, RandomSource rng, int ox, int oy, int oz) {
            this.level = level;
            this.box = box;
            this.rng = rng;
            this.ox = ox;
            this.oy = oy;
            this.oz = oz;
            this.lx0 = box.minX() - ox;
            this.lx1 = box.maxX() - ox;
            this.ly0 = box.minY() - oy;
            this.ly1 = box.maxY() - oy;
            this.lz0 = box.minZ() - oz;
            this.lz1 = box.maxZ() - oz;
        }

        int minX(int value) { return Math.max(value, lx0); }
        int maxX(int value) { return Math.min(value, lx1); }
        int minZ(int value) { return Math.max(value, lz0); }
        int maxZ(int value) { return Math.min(value, lz1); }
        int minY(int value) { return Math.max(value, ly0); }
        int maxY(int value) { return Math.min(value, ly1); }
        boolean containsY(int value) { return value >= ly0 && value <= ly1; }

        boolean covers(int x, int y, int z) {
            return x >= lx0 && x <= lx1 && y >= ly0 && y <= ly1 && z >= lz0 && z <= lz1;
        }

        boolean touches(int x0, int x1, int z0, int z1) {
            return x1 >= lx0 && x0 <= lx1 && z1 >= lz0 && z0 <= lz1;
        }

        void put(int x, int y, int z, BlockState state) {
            if (!covers(x, y, z)) return;
            int wx = ox + x;
            int wy = oy + y;
            int wz = oz + z;
            if (wy < level.getMinBuildHeight() || wy >= level.getMaxBuildHeight()) return;
            RiftCitadelPiece.this.placeBlock(level, state, wx, wy, wz, box);
        }
    }
}

## Source: RiftWorldgen.java

### java/com/example/riftlord/RiftWorldgen.java (2828 bytes)

package com.example.riftlord;

import com.example.riftlord.worldgen.RiftCitadelPiece;
import com.example.riftlord.worldgen.RiftCitadelStructure;
import net.minecraft.core.registries.Registries;
import net.minecraft.world.level.levelgen.structure.pieces.StructurePieceType;
import net.minecraft.world.level.levelgen.structure.StructureType;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.registries.DeferredHolder;
import net.neoforged.neoforge.registries.DeferredRegister;

/**
 * Регистрация ворлдген-части мода.
 * Вызвать в конструкторе главного класса мода:  RiftWorldgen.register(modEventBus);
 */
public final class RiftWorldgen {

    public static final String MODID = "riftlord";

    public static final DeferredRegister<StructureType<?>> STRUCTURE_TYPES =
            DeferredRegister.create(Registries.STRUCTURE_TYPE, MODID);

    public static final DeferredRegister<StructurePieceType> PIECE_TYPES =
            DeferredRegister.create(Registries.STRUCTURE_PIECE, MODID);

    /** Тип структуры -> совпадает с "type": "riftlord:rift_citadel" в JSON. */
    public static final DeferredHolder<StructureType<?>, StructureType<?>> RIFT_CITADEL =
            STRUCTURE_TYPES.register("rift_citadel", () -> RiftCitadelStructure.TYPE);

    /** Сериализуемый кусок структуры. */
    public static final DeferredHolder<StructurePieceType, StructurePieceType> RIFT_CITADEL_PIECE =
            PIECE_TYPES.register("rift_citadel",
                    () -> (StructurePieceType) (context, tag) -> new RiftCitadelPiece(context, tag));

    public static final DeferredHolder<StructurePieceType, StructurePieceType> RIFT_CITADEL_GRAND =
            PIECE_TYPES.register("rift_citadel_grand", () -> (StructurePieceType) (context, tag) ->
                    new com.example.riftlord.worldgen.GrandCitadelPiece(context, tag));
    private static final DeferredRegister<net.minecraft.world.level.block.Block> BLOCKS =
            DeferredRegister.create(Registries.BLOCK, MODID);
    public static final DeferredHolder<net.minecraft.world.level.block.Block, net.minecraft.world.level.block.Block> CITADEL_VEIN =
            BLOCKS.register("citadel_vein", () -> new net.minecraft.world.level.block.Block(
                    net.minecraft.world.level.block.state.BlockBehaviour.Properties.of()
                            .strength(5.0F, 30.0F).lightLevel(state -> 12)
                            .sound(net.minecraft.world.level.block.SoundType.DEEPSLATE)));

    private RiftWorldgen() {
    }

    public static void register(IEventBus modEventBus) {
        BLOCKS.register(modEventBus);
        STRUCTURE_TYPES.register(modEventBus);
        PIECE_TYPES.register(modEventBus);
    }
}

## Additional entity source: RiftCacheBlockEntity.java

### java/com/example/riftlord/RiftCacheBlockEntity.java (1366 bytes)

package com.example.riftlord;

import net.minecraft.core.BlockPos;
import net.minecraft.core.NonNullList;
import net.minecraft.network.chat.Component;
import net.minecraft.world.Container;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.inventory.AbstractContainerMenu;
import net.minecraft.world.inventory.ChestMenu;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.block.entity.BaseContainerBlockEntity;
import net.minecraft.world.level.block.state.BlockState;

/** Persistent 27-slot inventory for the custom Rift Cache. */
final class RiftCacheBlockEntity extends BaseContainerBlockEntity {
    private NonNullList<ItemStack> items = NonNullList.withSize(27, ItemStack.EMPTY);

    RiftCacheBlockEntity(BlockPos pos, BlockState state) {
        super(RiftLord.RIFT_CACHE_ENTITY.get(), pos, state);
    }

    @Override public int getContainerSize() { return 27; }
    @Override protected NonNullList<ItemStack> getItems() { return items; }
    @Override protected void setItems(NonNullList<ItemStack> items) { this.items = items; }
    @Override protected Component getDefaultName() { return Component.translatable("container.riftlord.rift_cache"); }
    @Override protected AbstractContainerMenu createMenu(int id, Inventory inventory) {
        return ChestMenu.threeRows(id, inventory, this);
    }
}

## Additional entity source: RiftEchoEntity.java

### java/com/example/riftlord/RiftEchoEntity.java (1603 bytes)

package com.example.riftlord;

import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.PathfinderMob;
import net.minecraft.world.entity.ai.attributes.AttributeSupplier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.Vec3;

/** A temporary, invulnerable afterimage that never acquires targets or deals damage. */
final class RiftEchoEntity extends PathfinderMob {
    RiftEchoEntity(EntityType<? extends PathfinderMob> type, Level level) {
        super(type, level);
        setNoAi(true);
        setNoGravity(true);
        setSilent(true);
        setInvulnerable(true);
        noPhysics = true;
    }

    static AttributeSupplier.Builder createAttributes() {
        return Mob.createMobAttributes()
                .add(Attributes.MAX_HEALTH, 1.0)
                .add(Attributes.MOVEMENT_SPEED, 0.0)
                .add(Attributes.KNOCKBACK_RESISTANCE, 1.0)
                .add(Attributes.FOLLOW_RANGE, 0.0);
    }

    @Override protected void registerGoals() {}

    @Override public void tick() {
        super.tick();
        if (!level().isClientSide) {
            setDeltaMovement(Vec3.ZERO);
            setNoGravity(true);
            noPhysics = true;
        }
    }

    @Override public boolean hurt(DamageSource source, float amount) { return false; }
    @Override public boolean isPushable() { return false; }
    @Override public boolean shouldBeSaved() { return false; }
}

## Additional entity source: RiftMobs.java

### java/com/example/riftlord/RiftMobs.java (27063 bytes)

package com.example.riftlord;

import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.Mth;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.ai.attributes.AttributeSupplier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.ai.goal.FloatGoal;
import net.minecraft.world.entity.ai.goal.LookAtPlayerGoal;
import net.minecraft.world.entity.ai.goal.MeleeAttackGoal;
import net.minecraft.world.entity.ai.goal.RandomLookAroundGoal;
import net.minecraft.world.entity.ai.goal.WaterAvoidingRandomStrollGoal;
import net.minecraft.world.entity.ai.goal.target.NearestAttackableTargetGoal;
import net.minecraft.world.entity.monster.Monster;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.world.phys.Vec3;

/** Custom rift creatures. Both have bespoke cube geometry, textures and combat behaviour. */
final class RiftMobs {
    private RiftMobs() {}

    static final class RiftMage extends RiftMonster {
        private int attackCooldown = 55;
        private int castTicks;
        private Vec3 lockedAim = Vec3.ZERO;

        RiftMage(EntityType<? extends Monster> type, Level level) { super(type, level); }

        static AttributeSupplier.Builder createAttributes() {
            return Monster.createMonsterAttributes()
                    .add(Attributes.MAX_HEALTH, 42.0)
                    .add(Attributes.MOVEMENT_SPEED, 0.27)
                    .add(Attributes.ARMOR, 4.0)
                    .add(Attributes.ATTACK_DAMAGE, 4.0)
                    .add(Attributes.FOLLOW_RANGE, 24.0)
                    .add(Attributes.KNOCKBACK_RESISTANCE, 0.18);
        }

        @Override protected void registerGoals() {
            goalSelector.addGoal(0, new FloatGoal(this));
            goalSelector.addGoal(2, new net.minecraft.world.entity.ai.goal.AvoidEntityGoal<>(this, Player.class, 8.0F, 0.9, 1.15));
            goalSelector.addGoal(3, new WaterAvoidingRandomStrollGoal(this, 0.72));
            goalSelector.addGoal(3, new LookAtPlayerGoal(this, Player.class, 18.0F));
            goalSelector.addGoal(4, new RandomLookAroundGoal(this));
            targetSelector.addGoal(1, new NearestAttackableTargetGoal<>(this, Player.class, true));
        }

        @Override public void tick() {
            super.tick();
            if (level().isClientSide || !(level() instanceof ServerLevel server)) return;
            LivingEntity target = getTarget();
            if (target == null || !target.isAlive()) {
                castTicks = 0;
                setWindup(false);
                return;
            }
            if (emerging()) return;
            if (attackCooldown > 0) attackCooldown--;
            setWindup(castTicks > 0);
            if (castTicks > 0) {
                castTicks--;
                drawCastLine(server);
                if (castTicks % 4 == 0) dangerCircle(server, lockedAim.add(0, -0.9, 0), 1.2);
                if (castTicks == 0) {
                    Vec3 start = position().add(0.0, getBbHeight() * 0.72, 0.0);
                    Vec3 end = lockedAim;
                    Vec3 current = target.position().add(0.0, target.getBbHeight() * 0.5, 0.0);
                    if (distanceToSegment(current, start, end) <= 1.15 && hasLineOfSight(target)) {
                        target.hurt(damageSources().magic(), 7.0F);
                        target.addEffect(new net.minecraft.world.effect.MobEffectInstance(
                                net.minecraft.world.effect.MobEffects.MOVEMENT_SLOWDOWN, 35, 0), this);
                    }
                    server.sendParticles(ParticleTypes.CRIMSON_SPORE, end.x, end.y, end.z,
                            24, 0.55, 0.65, 0.55, 0.025);
                    RiftSounds.play(server, blockPosition(), RiftSounds.MAGE_CAST, SoundSource.HOSTILE, 0.8F, 1.05F);
                    attackCooldown = 72;
                }
            } else if (attackCooldown <= 0 && distanceToSqr(target) >= 25.0
                    && distanceToSqr(target) <= 400.0 && hasLineOfSight(target)) {
                lockedAim = target.position().add(0.0, target.getBbHeight() * 0.48, 0.0);
                castTicks = 18;
                RiftSounds.play(server, blockPosition(), RiftSounds.MAGE_CAST, SoundSource.HOSTILE, 0.9F, 0.72F);
            }
        }

        private void drawCastLine(ServerLevel level) {
            if ((tickCount & 1) != 0) return;
            Vec3 start = position().add(0.0, getBbHeight() * 0.72, 0.0);
            Vec3 delta = lockedAim.subtract(start);
            int points = Math.max(2, (int) (delta.length() * 1.4));
            for (int i = 0; i <= points; i++) {
                Vec3 p = start.add(delta.scale(i / (double) points));
                level.sendParticles(i % 3 == 0 ? ParticleTypes.ELECTRIC_SPARK : ParticleTypes.CRIMSON_SPORE,
                        p.x, p.y, p.z, 1, 0.035, 0.035, 0.035, 0.0);
            }
        }

        @Override protected void dropCustomDeathLoot(ServerLevel level, DamageSource source, boolean recentlyHit) {
            super.dropCustomDeathLoot(level, source, recentlyHit);
            spawnAtLocation(RiftLord.RIFT_THREAD.get());
        }

        @Override public float getVoicePitch() { return 1.25f; }
        @Override protected net.minecraft.sounds.SoundEvent getAmbientSound() { return RiftSounds.MAGE_AMBIENT.value(); }
        @Override protected net.minecraft.sounds.SoundEvent getHurtSound(DamageSource source) { return RiftSounds.MAGE_HURT.value(); }
        @Override protected net.minecraft.sounds.SoundEvent getDeathSound() { return RiftSounds.MAGE_DEATH.value(); }
    }

    static final class RiftExecutioner extends RiftMonster {
        private int chainCooldown = 95;
        private int slamCooldown = 60;
        private int slamWindup;
        private boolean enraged;
        private int chainWindup;
        private Vec3 lockedChainPoint = Vec3.ZERO;

        RiftExecutioner(EntityType<? extends Monster> type, Level level) { super(type, level); }

        static AttributeSupplier.Builder createAttributes() {
            return Monster.createMonsterAttributes()
                    .add(Attributes.MAX_HEALTH, 230.0)
                    .add(Attributes.MOVEMENT_SPEED, 0.285)
                    .add(Attributes.ARMOR, 13.0)
                    .add(Attributes.ATTACK_DAMAGE, 16.0)
                    .add(Attributes.FOLLOW_RANGE, 32.0)
                    .add(Attributes.KNOCKBACK_RESISTANCE, 0.68);
        }

        @Override protected void registerGoals() {
            goalSelector.addGoal(0, new FloatGoal(this));
            goalSelector.addGoal(2, new MeleeAttackGoal(this, 1.0, true));
            goalSelector.addGoal(3, new WaterAvoidingRandomStrollGoal(this, 0.65));
            goalSelector.addGoal(4, new LookAtPlayerGoal(this, Player.class, 18.0F));
            goalSelector.addGoal(5, new RandomLookAroundGoal(this));
            targetSelector.addGoal(1, new NearestAttackableTargetGoal<>(this, Player.class, true));
        }

        @Override public void tick() {
            super.tick();
            if (level().isClientSide || !(level() instanceof ServerLevel server)) return;
            LivingEntity target = getTarget();
            if (target == null || !target.isAlive()) {
                chainWindup = 0;
                slamWindup = 0;
                setWindup(false);
                return;
            }
            if (emerging()) return;
            if (!enraged && getHealth() < getMaxHealth() * 0.4f) {
                enraged = true;
                getAttribute(Attributes.MOVEMENT_SPEED).setBaseValue(0.36);
                RiftSounds.play(server, blockPosition(), RiftSounds.EXECUTIONER_ROAR, SoundSource.HOSTILE, 1.6F, 0.72F);
            }
            if (enraged) {
                server.sendParticles(ParticleTypes.FLAME, getX(), getY(0.6), getZ(), 2, 0.5, 0.7, 0.5, 0.01);
                if (slamCooldown > 0) slamCooldown--;
                if (slamWindup == 0 && slamCooldown == 0 && chainWindup == 0 && distanceToSqr(target) < 30) slamWindup = 30;
            }
            if (slamWindup > 0) {
                setWindup(true);
                getNavigation().stop();
                if (slamWindup % 3 == 0) dangerCircle(server, position(), 5.0);
                if (--slamWindup == 0) {
                    for (LivingEntity e : server.getEntitiesOfClass(LivingEntity.class, getBoundingBox().inflate(5),
                            e -> !(e instanceof RiftMonster) && distanceToSqr(e) <= 25)) {
                        if (e.hurt(damageSources().mobAttack(this), 18f)) e.setDeltaMovement(e.getDeltaMovement().add(0, 0.6, 0));
                    }
                    server.sendParticles(ParticleTypes.EXPLOSION, getX(), getY() + 0.3, getZ(), 8, 2, 0.1, 2, 0);
                    RiftSounds.play(server, blockPosition(), RiftSounds.EXECUTIONER_STOMP, SoundSource.HOSTILE, 1.0F, 0.82F);
                    slamCooldown = 110;
                    setWindup(false);
                }
                return;
            }
            setWindup(chainWindup > 0);
            if (chainCooldown > 0) chainCooldown--;
            if (chainWindup > 0) {
                chainWindup--;
                drawChain(server);
                if (chainWindup % 3 == 0) dangerLine(server, position(), lockedChainPoint);
                if (chainWindup == 0) {
                    Vec3 start = position().add(0.0, getBbHeight() * 0.62, 0.0);
                    Vec3 current = target.position().add(0.0, target.getBbHeight() * 0.5, 0.0);
                    double miss = distanceToSegment(current, start, lockedChainPoint);
                    // The chain is a narrow, telegraphed line. Side-stepping the marked lane avoids it.
                    if (miss <= 1.0 && start.distanceTo(current) <= 13.5) {
                        target.hurt(damageSources().mobAttack(this), 13.0F);
                        Vec3 pull = position().subtract(target.position()).normalize().scale(0.48);
                        target.setDeltaMovement(target.getDeltaMovement().add(pull.x, 0.16, pull.z));
                    } else {
                        server.sendParticles(ParticleTypes.SMOKE, lockedChainPoint.x, lockedChainPoint.y,
                                lockedChainPoint.z, 12, 0.35, 0.35, 0.35, 0.015);
                    }
                    RiftSounds.play(server, blockPosition(), RiftSounds.EXECUTIONER_CHAIN, SoundSource.HOSTILE, 0.85F, 0.82F);
                    chainCooldown = 112;
                }
            } else if (chainCooldown <= 0 && distanceToSqr(target) >= 9.0
                    && distanceToSqr(target) <= 190.0 && hasLineOfSight(target)) {
                lockedChainPoint = target.position().add(0.0, target.getBbHeight() * 0.5, 0.0);
                chainWindup = 24;
                RiftSounds.play(server, blockPosition(), RiftSounds.EXECUTIONER_CHAIN, SoundSource.HOSTILE, 0.72F, 1.05F);
            }
        }

        private void drawChain(ServerLevel level) {
            Vec3 start = position().add(0.0, getBbHeight() * 0.62, 0.0);
            Vec3 delta = lockedChainPoint.subtract(start);
            int points = Math.max(2, (int) (delta.length() * 1.8));
            for (int i = 0; i <= points; i++) {
                Vec3 p = start.add(delta.scale(i / (double) points));
                if (i % 2 == 0) {
                    level.sendParticles(ParticleTypes.CRIMSON_SPORE, p.x, p.y, p.z,
                            1, 0.025, 0.025, 0.025, 0.0);
                }
                if (i % 5 == 0) {
                    level.sendParticles(ParticleTypes.ELECTRIC_SPARK, p.x, p.y, p.z,
                            1, 0.02, 0.02, 0.02, 0.0);
                }
            }
        }

        @Override protected void dropCustomDeathLoot(ServerLevel level, DamageSource source, boolean recentlyHit) {
            super.dropCustomDeathLoot(level, source, recentlyHit);
            spawnAtLocation(RiftLord.EXECUTIONER_BRAND.get());
        }

        @Override public float getVoicePitch() { return 0.6f; }
        @Override protected net.minecraft.sounds.SoundEvent getAmbientSound() { return RiftSounds.EXECUTIONER_AMBIENT.value(); }
        @Override protected net.minecraft.sounds.SoundEvent getHurtSound(DamageSource source) { return RiftSounds.EXECUTIONER_HURT.value(); }
        @Override protected net.minecraft.sounds.SoundEvent getDeathSound() { return RiftSounds.EXECUTIONER_DEATH.value(); }
    }


    static final class RiftSentinel extends RiftMonster {
        private int blinkCooldown = 80;

        RiftSentinel(EntityType<? extends Monster> type, Level level) { super(type, level); }

        static AttributeSupplier.Builder createAttributes() {
            return Monster.createMonsterAttributes()
                    .add(Attributes.MAX_HEALTH, 80.0)
                    .add(Attributes.MOVEMENT_SPEED, 0.18)
                    .add(Attributes.ARMOR, 10.0)
                    .add(Attributes.ATTACK_DAMAGE, 9.0)
                    .add(Attributes.FOLLOW_RANGE, 28.0)
                    .add(Attributes.KNOCKBACK_RESISTANCE, 0.85);
        }

        @Override protected void registerGoals() {
            goalSelector.addGoal(0, new FloatGoal(this));
            goalSelector.addGoal(1, new GuardMageGoal(this));
            goalSelector.addGoal(2, new MeleeAttackGoal(this, 0.85, true));
            goalSelector.addGoal(3, new WaterAvoidingRandomStrollGoal(this, 0.6));
            goalSelector.addGoal(3, new LookAtPlayerGoal(this, Player.class, 16.0F));
            goalSelector.addGoal(4, new RandomLookAroundGoal(this));
            targetSelector.addGoal(1, new NearestAttackableTargetGoal<>(this, Player.class, true));
        }

        @Override public void aiStep() {
            super.aiStep();
            if (level().isClientSide) return;
            if (emerging()) return;
            if (blinkCooldown > 0) blinkCooldown--;
            LivingEntity target = getTarget();
            if (target == null || blinkCooldown > 0 || random.nextInt(40) != 0) return;
            if (distanceTo(target) < 4.0 || distanceTo(target) > 16.0) return;
            float yaw = target.getYRot() * ((float) Math.PI / 180F);
            double bx = target.getX() + Mth.sin(yaw) * 2.4;
            double bz = target.getZ() - Mth.cos(yaw) * 2.4;
            teleportTo(bx, target.getY(), bz);
            blinkCooldown = 100 + random.nextInt(40);
            RiftSounds.play(level(), blockPosition(), RiftSounds.SENTINEL_PULSE, SoundSource.HOSTILE, 0.9F, 0.88F);
            if (level() instanceof ServerLevel sl) {
                sl.sendParticles(ParticleTypes.PORTAL, getX(), getY() + 1.2, getZ(), 24, 0.4, 0.6, 0.4, 0.15);
            }
        }

        @Override protected void dropCustomDeathLoot(ServerLevel level, DamageSource source, boolean recentlyHit) {
            super.dropCustomDeathLoot(level, source, recentlyHit);
            spawnAtLocation(RiftLord.SENTINEL_CORE.get());
        }

        @Override public float getVoicePitch() { return 0.55f; }
        @Override protected net.minecraft.sounds.SoundEvent getAmbientSound() { return RiftSounds.SENTINEL_AMBIENT.value(); }
        @Override protected net.minecraft.sounds.SoundEvent getHurtSound(DamageSource source) { return RiftSounds.SENTINEL_HURT.value(); }
        @Override protected net.minecraft.sounds.SoundEvent getDeathSound() { return RiftSounds.SENTINEL_DEATH.value(); }
    }

    static final class FallenBlade extends RiftMonster {
        private int comboStep;
        private int comboReset;
        private int dashCooldown;

        FallenBlade(EntityType<? extends Monster> type, Level level) { super(type, level); }

        static AttributeSupplier.Builder createAttributes() {
            return Monster.createMonsterAttributes()
                    .add(Attributes.MAX_HEALTH, 36.0)
                    .add(Attributes.MOVEMENT_SPEED, 0.38)
                    .add(Attributes.ARMOR, 3.0)
                    .add(Attributes.ATTACK_DAMAGE, 7.0)
                    .add(Attributes.FOLLOW_RANGE, 22.0)
                    .add(Attributes.ATTACK_KNOCKBACK, 0.4);
        }

        @Override protected void registerGoals() {
            goalSelector.addGoal(0, new FloatGoal(this));
            goalSelector.addGoal(1, new FlankGoal(this));
            goalSelector.addGoal(2, new MeleeAttackGoal(this, 1.25, true));
            goalSelector.addGoal(3, new WaterAvoidingRandomStrollGoal(this, 0.9));
            goalSelector.addGoal(3, new LookAtPlayerGoal(this, Player.class, 14.0F));
            goalSelector.addGoal(4, new RandomLookAroundGoal(this));
            targetSelector.addGoal(1, new NearestAttackableTargetGoal<>(this, Player.class, true));
        }

        @Override public void aiStep() {
            super.aiStep();
            if (level().isClientSide) return;
            if (comboReset > 0 && --comboReset == 0) comboStep = 0;
            if (dashCooldown > 0) dashCooldown--;
        }

        @Override public boolean doHurtTarget(net.minecraft.world.entity.Entity target) {
            boolean hit = super.doHurtTarget(target);
            if (!hit || level().isClientSide) return hit;
            comboStep++;
            comboReset = 30;
            if (comboStep >= 3 && dashCooldown <= 0 && target instanceof LivingEntity living) {
                comboStep = 0;
                dashCooldown = 50;
                Vec3 dir = living.position().subtract(position()).normalize();
                setDeltaMovement(dir.x * 1.35, 0.12, dir.z * 1.35);
                hasImpulse = true;
                RiftSounds.play(level(), blockPosition(), RiftSounds.FALLEN_BLADE, SoundSource.HOSTILE, 0.88F, 1.02F);
                if (level() instanceof ServerLevel sl) {
                    sl.sendParticles(ParticleTypes.SWEEP_ATTACK, getX(), getY() + 1.0, getZ(), 1, 0, 0, 0, 0);
                    sl.sendParticles(ParticleTypes.CRIMSON_SPORE, getX(), getY() + 1.0, getZ(), 12, 0.3, 0.2, 0.3, 0.02);
                }
            }
            return hit;
        }

        @Override protected void dropCustomDeathLoot(ServerLevel level, DamageSource source, boolean recentlyHit) {
            super.dropCustomDeathLoot(level, source, recentlyHit);
            spawnAtLocation(RiftLord.BLADE_SHARD.get());
        }

        @Override public float getVoicePitch() { return 1.4f; }
        @Override protected net.minecraft.sounds.SoundEvent getAmbientSound() { return RiftSounds.FALLEN_AMBIENT.value(); }
        @Override protected net.minecraft.sounds.SoundEvent getHurtSound(DamageSource source) { return RiftSounds.FALLEN_HURT.value(); }
        @Override protected net.minecraft.sounds.SoundEvent getDeathSound() { return RiftSounds.FALLEN_DEATH.value(); }
    }

    private static final class GuardMageGoal extends net.minecraft.world.entity.ai.goal.Goal {
        private final RiftSentinel self;
        private Vec3 spot;
        GuardMageGoal(RiftSentinel self) {
            this.self = self;
            setFlags(java.util.EnumSet.of(Flag.MOVE));
        }
        @Override public boolean canUse() {
            LivingEntity target = self.getTarget();
            if (target == null || self.emerging() || self.distanceToSqr(target) < 25) return false;
            var mages = self.level().getEntitiesOfClass(RiftMage.class, self.getBoundingBox().inflate(20), RiftMage::isAlive);
            if (mages.isEmpty()) return false;
            Vec3 mage = mages.get(0).position();
            spot = mage.add(target.position().subtract(mage).normalize().scale(2.5));
            return self.position().distanceToSqr(spot) > 2;
        }
        @Override public void start() { self.getNavigation().moveTo(spot.x, spot.y, spot.z, 1.1); }
        @Override public boolean canContinueToUse() { return !self.getNavigation().isDone() && self.tickCount % 20 != 0; }
    }

    private static final class FlankGoal extends net.minecraft.world.entity.ai.goal.Goal {
        private final FallenBlade self;
        FlankGoal(FallenBlade self) {
            this.self = self;
            setFlags(java.util.EnumSet.of(Flag.MOVE));
        }
        @Override public boolean canUse() {
            LivingEntity target = self.getTarget();
            if (target == null || self.emerging()) return false;
            double d = self.distanceToSqr(target);
            Vec3 toSelf = self.position().subtract(target.position()).normalize();
            boolean inFront = toSelf.dot(Vec3.directionFromRotation(0, target.getYRot())) > -0.3;
            return inFront && d > 9 && d < 200;
        }
        @Override public void tick() {
            LivingEntity target = self.getTarget();
            if (target == null || self.tickCount % 5 != 0) return;
            Vec3 behind = target.position().subtract(Vec3.directionFromRotation(0, target.getYRot()).scale(2.5));
            self.getNavigation().moveTo(behind.x, behind.y, behind.z, 1.3);
        }
    }


    static final class RiftStalker extends Monster {
        private static final int LIFETIME_MIN_TICKS = 4 * 60 * 20;
        private static final int LIFETIME_MAX_TICKS = 5 * 60 * 20;
        private long despawnAtGameTime;
        private int blinkCooldown = 70;

        RiftStalker(EntityType<? extends Monster> type, Level level) {
            super(type, level);
            long now = level instanceof ServerLevel server ? server.getGameTime() : 0L;
            this.despawnAtGameTime = now + LIFETIME_MIN_TICKS
                    + random.nextInt(LIFETIME_MAX_TICKS - LIFETIME_MIN_TICKS + 1);
        }

        @Override public void addAdditionalSaveData(net.minecraft.nbt.CompoundTag tag) {
            super.addAdditionalSaveData(tag);
            tag.putLong("RiftDespawnAt", despawnAtGameTime);
        }

        @Override public void readAdditionalSaveData(net.minecraft.nbt.CompoundTag tag) {
            super.readAdditionalSaveData(tag);
            long now = level() instanceof ServerLevel server ? server.getGameTime() : 0L;
            if (tag.contains("RiftDespawnAt")) {
                despawnAtGameTime = tag.getLong("RiftDespawnAt");
            } else if (tag.contains("RiftLifetime")) {
                // Backward compatibility with worlds saved before the absolute-deadline fix.
                despawnAtGameTime = now + Math.max(0, tag.getInt("RiftLifetime"));
            } else {
                despawnAtGameTime = now + LIFETIME_MIN_TICKS
                        + random.nextInt(LIFETIME_MAX_TICKS - LIFETIME_MIN_TICKS + 1);
            }
        }

        static AttributeSupplier.Builder createAttributes() {
            return Monster.createMonsterAttributes()
                    .add(Attributes.MAX_HEALTH, 58.0)
                    .add(Attributes.MOVEMENT_SPEED, 0.32)
                    .add(Attributes.ARMOR, 6.0)
                    .add(Attributes.ATTACK_DAMAGE, 8.0)
                    .add(Attributes.FOLLOW_RANGE, 30.0)
                    .add(Attributes.KNOCKBACK_RESISTANCE, 0.22);
        }

        @Override protected void registerGoals() {
            goalSelector.addGoal(0, new FloatGoal(this));
            goalSelector.addGoal(2, new MeleeAttackGoal(this, 1.08, true));
            goalSelector.addGoal(3, new WaterAvoidingRandomStrollGoal(this, 0.82));
            goalSelector.addGoal(3, new LookAtPlayerGoal(this, Player.class, 20.0F));
            goalSelector.addGoal(4, new RandomLookAroundGoal(this));
            targetSelector.addGoal(1, new NearestAttackableTargetGoal<>(this, Player.class, true));
        }

        @Override public boolean removeWhenFarAway(double distanceToClosestPlayer) {
            return false;
        }

        @Override public void aiStep() {
            super.aiStep();
            if (level().isClientSide || !(level() instanceof ServerLevel server)) return;

            if (despawnAtGameTime <= 0L) {
                despawnAtGameTime = server.getGameTime() + LIFETIME_MIN_TICKS;
            }
            if (server.getGameTime() >= despawnAtGameTime) {
                server.sendParticles(ParticleTypes.PORTAL, getX(), getY() + 1.0, getZ(),
                        58, 0.55, 0.9, 0.55, 0.18);
                server.sendParticles(ParticleTypes.CRIMSON_SPORE, getX(), getY() + 1.0, getZ(),
                        42, 0.48, 0.8, 0.48, 0.04);
                RiftSounds.play(server, blockPosition(), RiftSounds.STALKER_DEATH, SoundSource.HOSTILE, 0.88F, 0.88F);
                discard();
                return;
            }

            if (blinkCooldown > 0) blinkCooldown--;
            LivingEntity target = getTarget();
            if (target == null || !target.isAlive() || blinkCooldown > 0 || random.nextInt(42) != 0) return;
            double distance = distanceToSqr(target);
            if (distance < 16.0 || distance > 324.0) return;

            float yaw = target.getYRot() * ((float) Math.PI / 180F);
            double bx = target.getX() + Mth.sin(yaw) * 2.8;
            double bz = target.getZ() - Mth.cos(yaw) * 2.8;
            net.minecraft.core.BlockPos feet = net.minecraft.core.BlockPos.containing(bx, target.getY(), bz);
            if (!level().getBlockState(feet.below()).isFaceSturdy(level(), feet.below(), net.minecraft.core.Direction.UP)
                    || !level().getBlockState(feet).getCollisionShape(level(), feet).isEmpty()
                    || !level().getBlockState(feet.above()).getCollisionShape(level(), feet.above()).isEmpty()) return;

            Vec3 before = position();
            server.sendParticles(ParticleTypes.PORTAL, before.x, before.y + 1.0, before.z, 22, 0.35, 0.65, 0.35, 0.08);
            teleportTo(bx, target.getY(), bz);
            server.sendParticles(ParticleTypes.CRIMSON_SPORE, getX(), getY() + 1.0, getZ(), 30, 0.45, 0.75, 0.45, 0.025);
            RiftSounds.play(server, blockPosition(), RiftSounds.STALKER_BLINK, SoundSource.HOSTILE, 0.82F, 0.92F);
            blinkCooldown = 100 + random.nextInt(60);
        }

        @Override protected net.minecraft.sounds.SoundEvent getAmbientSound() { return RiftSounds.STALKER_AMBIENT.value(); }
        @Override protected net.minecraft.sounds.SoundEvent getHurtSound(DamageSource source) { return RiftSounds.STALKER_HURT.value(); }
        @Override protected net.minecraft.sounds.SoundEvent getDeathSound() { return RiftSounds.STALKER_DEATH.value(); }
    }

    private static double distanceToSegment(Vec3 point, Vec3 start, Vec3 end) {
        Vec3 line = end.subtract(start);
        double length = line.lengthSqr();
        if (length < 1.0E-6) return point.distanceTo(start);
        double t = Mth.clamp(point.subtract(start).dot(line) / length, 0.0, 1.0);
        return point.distanceTo(start.add(line.scale(t)));
    }


}

## Additional entity source: RiftPortalBlockEntity.java

### java/com/example/riftlord/RiftPortalBlockEntity.java (466 bytes)

package com.example.riftlord;

import net.minecraft.core.BlockPos;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.state.BlockState;

/** Marker block entity used by the client renderer for the single visible centre of a rift. */
final class RiftPortalBlockEntity extends BlockEntity {
    RiftPortalBlockEntity(BlockPos pos, BlockState state) {
        super(RiftLord.RIFT_PORTAL_ENTITY.get(), pos, state);
    }
}

## Additional entity source: RiftRefineryBlockEntity.java

### java/com/example/riftlord/RiftRefineryBlockEntity.java (1046 bytes)

package com.example.riftlord;

import net.minecraft.core.BlockPos;
import net.minecraft.network.chat.Component;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.inventory.AbstractContainerMenu;
import net.minecraft.world.inventory.FurnaceMenu;
import net.minecraft.world.level.block.entity.AbstractFurnaceBlockEntity;
import net.minecraft.world.level.block.state.BlockState;

/** Vanilla three-slot furnace inventory, driven by the mod-only refining recipe type. */
final class RiftRefineryBlockEntity extends AbstractFurnaceBlockEntity {
    RiftRefineryBlockEntity(BlockPos pos, BlockState state) {
        super(RiftLord.NETHERITE_REFINERY_ENTITY.get(), pos, state, RiftLord.REFINING_TYPE.get());
    }

    @Override
    protected Component getDefaultName() {
        return Component.translatable("container.riftlord.netherite_refinery");
    }

    @Override
    protected AbstractContainerMenu createMenu(int id, Inventory inventory) {
        return new FurnaceMenu(id, inventory, this, dataAccess);
    }
}

## Additional entity source: RiftStalkerManager.java

### java/com/example/riftlord/RiftStalkerManager.java (6193 bytes)

package com.example.riftlord;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.chat.Component;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.Difficulty;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.levelgen.Heightmap;
import net.neoforged.neoforge.common.NeoForge;
import net.neoforged.neoforge.event.entity.living.LivingDropsEvent;
import net.neoforged.neoforge.event.server.ServerStoppingEvent;
import net.neoforged.neoforge.event.tick.ServerTickEvent;
import net.neoforged.neoforge.event.entity.player.PlayerEvent;

import java.util.HashMap;
import java.util.Iterator;
import java.util.Map;
import java.util.UUID;

final class RiftStalkerManager {
    private static final float APPEAR_CHANCE = 0.12F;
    private static final float CORE_DROP_CHANCE = 0.33F;
    private static final long ATTEMPT_COOLDOWN = 12_000L; // 10 minutes
    private static final Map<UUID, Long> READY_AT = new HashMap<>();
    private static final Map<UUID, Long> PENDING = new HashMap<>();

    private RiftStalkerManager() {}

    static void init() {
        NeoForge.EVENT_BUS.addListener((ServerTickEvent.Post e) -> serverTick(e.getServer()));
        NeoForge.EVENT_BUS.addListener((LivingDropsEvent e) -> dropCore(e));
        NeoForge.EVENT_BUS.addListener((PlayerEvent.PlayerLoggedOutEvent e) -> {
            UUID id = e.getEntity().getUUID();
            PENDING.remove(id);
            READY_AT.remove(id);
        });
        NeoForge.EVENT_BUS.addListener((ServerStoppingEvent e) -> {
            READY_AT.clear();
            PENDING.clear();
        });
    }

    static void onArenaExit(ServerPlayer player, long stayTicks) {
        if (!player.isAlive() || player.isSpectator()) return;
        ServerLevel world = player.serverLevel();
        if (!world.dimension().equals(Level.OVERWORLD) || world.getDifficulty() == Difficulty.PEACEFUL) return;
        UUID id = player.getUUID();
        long now = world.getGameTime();
        if (now < READY_AT.getOrDefault(id, 0L)) return;
        READY_AT.put(id, now + ATTEMPT_COOLDOWN);
        if (world.getRandom().nextFloat() >= APPEAR_CHANCE) return;
        PENDING.put(id, now + 40L + world.getRandom().nextInt(41));
    }

    private static void serverTick(MinecraftServer server) {
        Iterator<Map.Entry<UUID, Long>> iterator = PENDING.entrySet().iterator();
        while (iterator.hasNext()) {
            Map.Entry<UUID, Long> entry = iterator.next();
            ServerPlayer player = server.getPlayerList().getPlayer(entry.getKey());
            if (player == null || !player.isAlive() || player.isSpectator()) {
                iterator.remove();
                continue;
            }
            ServerLevel world = player.serverLevel();
            if (!world.dimension().equals(Level.OVERWORLD) || world.getDifficulty() == Difficulty.PEACEFUL) {
                iterator.remove();
                continue;
            }
            if (world.getGameTime() < entry.getValue()) continue;
            iterator.remove();
            spawnNear(player);
        }
    }

    private static void spawnNear(ServerPlayer player) {
        ServerLevel world = player.serverLevel();
        for (int attempt = 0; attempt < 20; attempt++) {
            double angle = world.getRandom().nextDouble() * Math.PI * 2.0;
            int distance = 8 + world.getRandom().nextInt(7);
            int x = (int) Math.floor(player.getX() + Math.cos(angle) * distance);
            int z = (int) Math.floor(player.getZ() + Math.sin(angle) * distance);
            BlockPos column = new BlockPos(x, player.blockPosition().getY(), z);
            if (!world.hasChunkAt(column)) continue;
            BlockPos feet = world.getHeightmapPos(Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, column);
            BlockPos floor = feet.below();
            if (!world.getBlockState(floor).isFaceSturdy(world, floor, Direction.UP)) continue;
            if (!clear(world, feet) || !clear(world, feet.above()) || !clear(world, feet.above(2)) || !clear(world, feet.above(3))) continue;

            RiftMobs.RiftStalker stalker = new RiftMobs.RiftStalker(RiftLord.RIFT_STALKER.get(), world);
            stalker.moveTo(x + 0.5, feet.getY(), z + 0.5, world.getRandom().nextFloat() * 360.0F, 0.0F);
            stalker.setPersistenceRequired();
            if (!world.noCollision(stalker)) continue;
            if (!world.addFreshEntity(stalker)) continue;
            stalker.setTarget(player);
            world.sendParticles(ParticleTypes.PORTAL, x + 0.5, feet.getY() + 1.0, z + 0.5,
                    45, 0.42, 0.85, 0.42, 0.16);
            world.sendParticles(ParticleTypes.CRIMSON_SPORE, x + 0.5, feet.getY() + 1.0, z + 0.5,
                    32, 0.55, 0.9, 0.55, 0.035);
            RiftSounds.play(world, feet, RiftSounds.STALKER_APPEAR, SoundSource.HOSTILE, 1.0F, 0.88F);
            player.displayClientMessage(Component.translatable("message.riftlord.stalker_appeared"), true);
            return;
        }
    }

    private static boolean clear(ServerLevel world, BlockPos pos) {
        BlockState state = world.getBlockState(pos);
        return state.getFluidState().isEmpty() && state.getCollisionShape(world, pos).isEmpty();
    }

    private static void dropCore(LivingDropsEvent event) {
        if (!(event.getEntity() instanceof RiftMobs.RiftStalker stalker)
                || !(stalker.level() instanceof ServerLevel world)
                || world.getRandom().nextFloat() >= CORE_DROP_CHANCE) return;
        ItemEntity core = new ItemEntity(world, stalker.getX(), stalker.getY() + 0.35,
                stalker.getZ(), new ItemStack(RiftLord.RIFT_CORE.get()));
        core.setDefaultPickUpDelay();
        event.getDrops().add(core);
    }
}

## Additional entity source: RiftWolfJumpPayload.java

### java/com/example/riftlord/RiftWolfJumpPayload.java (896 bytes)

package com.example.riftlord;

import net.minecraft.network.RegistryFriendlyByteBuf;
import net.minecraft.network.codec.ByteBufCodecs;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.network.protocol.common.custom.CustomPacketPayload;
import net.minecraft.resources.ResourceLocation;

/** Edge-triggered jump request from the player currently riding a Rift Wolf. */
public record RiftWolfJumpPayload(int press) implements CustomPacketPayload {
    public static final Type<RiftWolfJumpPayload> TYPE =
            new Type<>(ResourceLocation.fromNamespaceAndPath(RiftLord.ID, "rift_wolf_jump"));
    public static final StreamCodec<RegistryFriendlyByteBuf, RiftWolfJumpPayload> CODEC =
            StreamCodec.composite(ByteBufCodecs.VAR_INT, RiftWolfJumpPayload::press, RiftWolfJumpPayload::new);

    @Override
    public Type<RiftWolfJumpPayload> type() { return TYPE; }
}

## Additional entity source: RiftWolfModel.java

### java/com/example/riftlord/RiftWolfModel.java (12343 bytes)

package com.example.riftlord;

import net.minecraft.client.model.HierarchicalModel;
import net.minecraft.client.model.geom.ModelLayerLocation;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.client.model.geom.PartPose;
import net.minecraft.client.model.geom.builders.CubeListBuilder;
import net.minecraft.client.model.geom.builders.LayerDefinition;
import net.minecraft.client.model.geom.builders.MeshDefinition;
import net.minecraft.client.model.geom.builders.PartDefinition;
import net.minecraft.client.renderer.entity.MobRenderer;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;

final class RiftWolfModel extends HierarchicalModel<RiftWolf> {
    static final ModelLayerLocation LAYER = new ModelLayerLocation(
            ResourceLocation.fromNamespaceAndPath(RiftLord.ID, "rift_wolf"), "main");

    private final ModelPart root, head, jaw, body, neck, leftFront, rightFront, leftBack, rightBack;
    private final ModelPart tail, tailTip, mane, crest, leftShoulder, rightShoulder;

    RiftWolfModel(ModelPart root) {
        this.root = root;
        head = root.getChild("head");
        jaw = head.getChild("jaw");
        body = root.getChild("body");
        neck = root.getChild("neck");
        leftFront = root.getChild("left_front");
        rightFront = root.getChild("right_front");
        leftBack = root.getChild("left_back");
        rightBack = root.getChild("right_back");
        tail = root.getChild("tail");
        tailTip = tail.getChild("tail_tip");
        mane = root.getChild("mane");
        crest = root.getChild("crest");
        leftShoulder = root.getChild("left_shoulder");
        rightShoulder = root.getChild("right_shoulder");
    }

    static LayerDefinition createBodyLayer() {
        MeshDefinition mesh = new MeshDefinition();
        PartDefinition root = mesh.getRoot();

        // Long, narrow predator torso: high shoulder line, tucked waist, deep chest.
        root.addOrReplaceChild("body", CubeListBuilder.create()
                .texOffs(0, 28).addBox(-5.25F, -4.9F, -18.5F, 10.5F, 9.8F, 37.0F)
                .texOffs(0, 72).addBox(-4.4F, 3.5F, -13.5F, 8.8F, 2.0F, 27.0F)
                .texOffs(70, 88).addBox(-3.8F, -5.3F, -11.0F, 7.6F, 2.0F, 21.0F),
                PartPose.offset(0.0F, 12.0F, 0.0F));

        // Raised neck and angular throat make the head feel attached to a powerful chest.
        root.addOrReplaceChild("neck", CubeListBuilder.create()
                .texOffs(0, 0).addBox(-4.8F, -5.1F, -12.5F, 9.6F, 10.2F, 19.0F)
                .texOffs(38, 0).addBox(-3.7F, -7.0F, -9.0F, 7.4F, 2.2F, 14.0F)
                .texOffs(80, 0).addBox(-5.0F, 1.1F, -8.7F, 10.0F, 2.8F, 10.5F),
                PartPose.offset(0.0F, 11.0F, -10.0F));

        // Heavy but narrow mane with layered side plates and a serrated silhouette.
        root.addOrReplaceChild("mane", CubeListBuilder.create()
                .texOffs(70, 20).addBox(-6.6F, -7.6F, -7.5F, 13.2F, 13.2F, 18.0F)
                .texOffs(70, 52).addBox(-5.7F, -10.0F, -2.4F, 11.4F, 3.2F, 14.0F)
                .texOffs(90, 72).addBox(-8.1F, -4.5F, -4.0F, 1.8F, 8.0F, 9.0F)
                .texOffs(110, 72).addBox(6.3F, -4.5F, -4.0F, 1.8F, 8.0F, 9.0F)
                .texOffs(90, 92).addBox(-5.4F, 5.5F, 5.5F, 10.8F, 2.2F, 7.0F),
                PartPose.offset(0.0F, 10.5F, -9.0F));

        // The tall broken dorsal crown reads as a silhouette, not a round collar.
        root.addOrReplaceChild("crest", CubeListBuilder.create()
                .texOffs(0, 92).addBox(-5.6F, -8.0F, -7.0F, 3.0F, 8.0F, 4.0F)
                .texOffs(16, 92).addBox(-2.2F, -11.0F, -4.0F, 4.4F, 11.0F, 5.0F)
                .texOffs(34, 92).addBox(2.6F, -8.0F, -1.0F, 3.0F, 8.0F, 4.0F)
                .texOffs(48, 92).addBox(-4.4F, -7.0F, 4.0F, 2.4F, 7.0F, 4.0F)
                .texOffs(62, 92).addBox(2.0F, -7.0F, 5.0F, 2.4F, 7.0F, 4.0F),
                PartPose.offset(0.0F, 9.6F, -7.0F));

        // Wedge-shaped skull, narrow cheek armor, long muzzle and upright ears.
        PartDefinition headPart = root.addOrReplaceChild("head", CubeListBuilder.create()
                .texOffs(0, 0).addBox(-4.65F, -4.4F, -6.0F, 9.3F, 8.8F, 12.5F)
                .texOffs(42, 0).addBox(-3.1F, -2.5F, -11.5F, 6.2F, 4.5F, 7.0F)
                .texOffs(64, 18).addBox(-1.7F, -2.2F, -12.1F, 3.4F, 2.3F, 1.0F)
                .texOffs(70, 100).addBox(-5.6F, -1.3F, -5.0F, 1.4F, 4.3F, 6.2F)
                .texOffs(86, 100).addBox(4.2F, -1.3F, -5.0F, 1.4F, 4.3F, 6.2F)
                .texOffs(0, 20).addBox(-4.0F, -11.5F, -2.3F, 2.2F, 8.5F, 2.8F)
                .texOffs(14, 20).addBox(1.8F, -11.5F, -2.3F, 2.2F, 8.5F, 2.8F)
                .texOffs(104, 0).addBox(-4.6F, -2.1F, -10.0F, 1.1F, 1.5F, 1.0F)
                .texOffs(108, 0).addBox(3.5F, -2.1F, -10.0F, 1.1F, 1.5F, 1.0F),
                PartPose.offset(0.0F, 7.8F, -18.0F));
        headPart.addOrReplaceChild("jaw", CubeListBuilder.create()
                .texOffs(44, 18).addBox(-2.25F, 0.0F, -5.3F, 4.5F, 1.6F, 5.3F),
                PartPose.offset(0.0F, 1.7F, -6.0F));

        // Long front legs, separate elbow guards and compact claws.
        root.addOrReplaceChild("left_front", CubeListBuilder.create()
                .texOffs(0, 104).addBox(-1.9F, 0.0F, -2.1F, 3.8F, 16.0F, 4.2F)
                .texOffs(20, 104).addBox(-2.65F, 10.8F, -2.8F, 5.3F, 3.5F, 5.7F)
                .texOffs(42, 104).addBox(-2.1F, 13.0F, -3.2F, 4.2F, 1.6F, 6.0F),
                PartPose.offset(-3.9F, 12.0F, -9.0F));
        root.addOrReplaceChild("right_front", CubeListBuilder.create()
                .texOffs(0, 104).addBox(-1.9F, 0.0F, -2.1F, 3.8F, 16.0F, 4.2F)
                .texOffs(20, 104).addBox(-2.65F, 10.8F, -2.8F, 5.3F, 3.5F, 5.7F)
                .texOffs(42, 104).addBox(-2.1F, 13.0F, -3.2F, 4.2F, 1.6F, 6.0F),
                PartPose.offset(3.9F, 12.0F, -9.0F));

        // Lean, muscular hind legs and stretched hocks.
        root.addOrReplaceChild("left_back", CubeListBuilder.create()
                .texOffs(62, 104).addBox(-2.05F, 0.0F, -2.1F, 4.1F, 9.5F, 4.2F)
                .texOffs(84, 104).addBox(-1.7F, 8.0F, -1.8F, 3.4F, 8.5F, 3.6F),
                PartPose.offset(-3.65F, 12.0F, 10.0F));
        root.addOrReplaceChild("right_back", CubeListBuilder.create()
                .texOffs(62, 104).addBox(-2.05F, 0.0F, -2.1F, 4.1F, 9.5F, 4.2F)
                .texOffs(84, 104).addBox(-1.7F, 8.0F, -1.8F, 3.4F, 8.5F, 3.6F),
                PartPose.offset(3.65F, 12.0F, 10.0F));

        // Shoulder ridges form a continuous armored silhouette with the mane.
        root.addOrReplaceChild("left_shoulder", CubeListBuilder.create()
                .texOffs(100, 20).addBox(-1.8F, -5.5F, -6.0F, 3.6F, 8.0F, 11.0F)
                .texOffs(100, 40).addBox(-1.2F, -7.0F, -4.0F, 2.4F, 2.5F, 7.0F),
                PartPose.offset(-6.0F, 11.0F, -7.0F));
        root.addOrReplaceChild("right_shoulder", CubeListBuilder.create()
                .texOffs(100, 20).addBox(-1.8F, -5.5F, -6.0F, 3.6F, 8.0F, 11.0F)
                .texOffs(100, 40).addBox(-1.2F, -7.0F, -4.0F, 2.4F, 2.5F, 7.0F),
                PartPose.offset(6.0F, 11.0F, -7.0F));

        root.addOrReplaceChild("tail", CubeListBuilder.create()
                .texOffs(108, 54).addBox(-1.4F, -1.0F, -1.0F, 2.8F, 9.0F, 2.8F)
                .texOffs(108, 68).addBox(-1.1F, 7.0F, 0.0F, 2.2F, 8.0F, 2.2F),
                PartPose.offset(0.0F, 11.0F, 15.0F))
                .addOrReplaceChild("tail_tip", CubeListBuilder.create()
                        .texOffs(108, 82).addBox(-0.95F, 0.0F, 0.0F, 1.9F, 8.0F, 1.9F)
                        .texOffs(118, 82).addBox(-0.5F, 5.0F, 0.5F, 1.0F, 4.0F, 1.0F),
                        PartPose.offset(0.0F, 10.0F, 0.0F));

        return LayerDefinition.create(mesh, 128, 128);
    }

    @Override public ModelPart root() { return root; }

    @Override
    public void setupAnim(RiftWolf entity, float limbSwing, float limbSwingAmount,
                          float ageInTicks, float netHeadYaw, float headPitch) {
        float gait = Mth.cos(limbSwing * 0.62F) * limbSwingAmount * 1.10F;
        float velocityY = (float) entity.getDeltaMovement().y;
        float leap = Mth.clamp(velocityY * 1.28F, 0.0F, 1.0F);

        head.yRot = netHeadYaw * Mth.DEG_TO_RAD * 0.72F;
        head.xRot = headPitch * Mth.DEG_TO_RAD * 0.62F;
        leftFront.xRot = gait - leap * 0.82F;
        rightFront.xRot = -gait - leap * 0.82F;
        rightBack.xRot = gait + leap * 0.58F;
        leftBack.xRot = -gait + leap * 0.58F;

        float runeTicks = entity.getRuneJumpTicks();
        float runeAge = runeTicks > 0 ? 15.0F - runeTicks : 0.0F;
        float runeCrouch = runeTicks > 11
                ? Mth.sin(Mth.clamp(runeAge / 4.0F, 0.0F, 1.0F) * Mth.HALF_PI) : 0.0F;
        float runeKick = runeTicks > 0
                ? Mth.sin(Mth.clamp((runeAge - 4.0F) / 11.0F, 0.0F, 1.0F) * (float)Math.PI) : 0.0F;

        float recallTicks = entity.getRecallTicks();
        float recallCrouch = recallTicks > 0 && recallTicks < 8
                ? Mth.sin((recallTicks / 8.0F) * (float)Math.PI) : 0.0F;
        float recallLeap = recallTicks >= 7 && recallTicks < 17
                ? Mth.sin(((recallTicks - 7.0F) / 10.0F) * (float)Math.PI * 0.5F) : 0.0F;

        float horizontalSpeed = (float) entity.getDeltaMovement().horizontalDistance();
        float movement = Mth.clamp(Math.max(limbSwingAmount, horizontalSpeed * 2.2F), 0.0F, 1.0F);
        float breathingWeight = (1.0F - movement * 0.82F) * (1.0F - leap);
        if (runeTicks > 0.0F || recallTicks > 0.0F) breathingWeight = 0.0F;
        float breath = Mth.sin(ageInTicks * 0.055F);
        float inhale = Math.max(0.0F, Mth.sin(ageInTicks * 0.055F - 0.65F));
        jaw.xRot = inhale * 0.17F * breathingWeight;
        body.y = 12.0F - breath * 0.18F * breathingWeight;
        neck.y = 11.0F - breath * 0.12F * breathingWeight;
        head.y = 7.8F - breath * 0.07F * breathingWeight;
        head.xRot += breath * 0.012F * breathingWeight;

        body.xRot = -leap * 0.16F + runeCrouch * 0.22F - runeKick * 0.40F
                + recallCrouch * 0.24F - recallLeap * 0.24F
                + 0.018F * Mth.sin(ageInTicks * 0.08F)
                + breath * 0.014F * breathingWeight;
        neck.xRot = -body.xRot * 0.52F;
        mane.xRot = -leap * 0.08F - runeKick * 0.13F + breath * 0.009F * breathingWeight;
        crest.xRot = 0.035F * Mth.sin(ageInTicks * 0.11F) - runeKick * 0.18F;
        leftShoulder.xRot = runeKick * 0.16F - recallCrouch * 0.12F;
        rightShoulder.xRot = runeKick * 0.16F - recallCrouch * 0.12F;

        if (runeTicks > 0) {
            // First fold and load the hind legs on the seal, then extend into the air.
            leftFront.xRot = -0.18F + runeCrouch * 0.56F - runeKick * 0.72F;
            rightFront.xRot = -0.18F + runeCrouch * 0.56F - runeKick * 0.72F;
            leftBack.xRot = 0.16F - runeCrouch * 0.62F + runeKick * 1.08F;
            rightBack.xRot = 0.16F - runeCrouch * 0.62F + runeKick * 1.08F;
            tail.xRot -= runeCrouch * 0.12F;
            tailTip.xRot += runeKick * 0.28F;
        }
        if (recallTicks > 0) {
            leftFront.xRot = -0.60F - recallLeap * 0.55F + recallCrouch * 0.35F;
            rightFront.xRot = -0.60F - recallLeap * 0.55F + recallCrouch * 0.35F;
            leftBack.xRot = 0.55F + recallLeap * 0.45F - recallCrouch * 0.30F;
            rightBack.xRot = 0.55F + recallLeap * 0.45F - recallCrouch * 0.30F;
        }

        tail.xRot = -0.30F + 0.15F * Mth.sin(ageInTicks * 0.16F) - runeKick * 0.16F;
        tail.yRot = 0.18F * Mth.sin(ageInTicks * 0.10F);
        tailTip.xRot = 0.10F * Mth.sin(ageInTicks * 0.20F) + runeKick * 0.24F;
    }

    static final class Renderer extends MobRenderer<RiftWolf, RiftWolfModel> {
        private static final ResourceLocation TEXTURE = ResourceLocation.fromNamespaceAndPath(
                RiftLord.ID, "textures/entity/rift_wolf.png");

        Renderer(EntityRendererProvider.Context context) {
            super(context, new RiftWolfModel(context.bakeLayer(LAYER)), 0.90F);
        }

        @Override public ResourceLocation getTextureLocation(RiftWolf entity) { return TEXTURE; }
    }
}

## Additional entity source: RiftWolfRift.java

### java/com/example/riftlord/RiftWolfRift.java (3933 bytes)

package com.example.riftlord;

import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.Vec3;

final class RiftWolfRift extends Entity {
    static final int TYPE_RIFT = 0;
    static final int TYPE_JUMP_RUNE = 1;
    static final int TYPE_ABYSSAL = 2;
    static final int TYPE_ABYSSAL_BLADE = 3;

    private static final EntityDataAccessor<Integer> VISUAL_TYPE =
            SynchedEntityData.defineId(RiftWolfRift.class, EntityDataSerializers.INT);
    private static final EntityDataAccessor<Integer> LIFETIME =
            SynchedEntityData.defineId(RiftWolfRift.class, EntityDataSerializers.INT);
    private static final EntityDataAccessor<Integer> ABYSSAL_OWNER =
            SynchedEntityData.defineId(RiftWolfRift.class, EntityDataSerializers.INT);
    private static final EntityDataAccessor<Integer> PORTAL_INDEX =
            SynchedEntityData.defineId(RiftWolfRift.class, EntityDataSerializers.INT);
    private static final EntityDataAccessor<Boolean> PORTAL_USED =
            SynchedEntityData.defineId(RiftWolfRift.class, EntityDataSerializers.BOOLEAN);
    private static final EntityDataAccessor<Boolean> PORTAL_SELECTED =
            SynchedEntityData.defineId(RiftWolfRift.class, EntityDataSerializers.BOOLEAN);
    private static final EntityDataAccessor<Integer> INSTABILITY_OWNER =
            SynchedEntityData.defineId(RiftWolfRift.class, EntityDataSerializers.INT);

    RiftWolfRift(EntityType<? extends RiftWolfRift> type, Level level) {
        super(type, level);
        noPhysics = true;
        setNoGravity(true);
    }

    @Override protected void defineSynchedData(SynchedEntityData.Builder builder) {
        builder.define(VISUAL_TYPE, TYPE_RIFT);
        builder.define(LIFETIME, 64);
        builder.define(ABYSSAL_OWNER, -1);
        builder.define(PORTAL_INDEX, -1);
        builder.define(PORTAL_USED, false);
        builder.define(PORTAL_SELECTED, false);
        builder.define(INSTABILITY_OWNER, -1);
    }

    void setVisualType(int type) { entityData.set(VISUAL_TYPE, type); }
    int getVisualType() { return entityData.get(VISUAL_TYPE); }
    void setLifetime(int ticks) { entityData.set(LIFETIME, Math.max(1, ticks)); }
    int getLifetime() { return entityData.get(LIFETIME); }
    void setAbyssalPortal(int ownerId, int index) {
        entityData.set(ABYSSAL_OWNER, ownerId);
        entityData.set(PORTAL_INDEX, index);
    }
    int getAbyssalOwner() { return entityData.get(ABYSSAL_OWNER); }
    int getPortalIndex() { return entityData.get(PORTAL_INDEX); }
    void setAbyssalState(boolean used, boolean selected) {
        entityData.set(PORTAL_USED, used);
        entityData.set(PORTAL_SELECTED, selected);
    }
    boolean isPortalUsed() { return entityData.get(PORTAL_USED); }
    boolean isPortalSelected() { return entityData.get(PORTAL_SELECTED); }
    void setInstabilityOwner(int entityId) { entityData.set(INSTABILITY_OWNER, entityId); }

    @Override public void tick() {
        super.tick();
        setDeltaMovement(Vec3.ZERO);
        if (!level().isClientSide && tickCount >= getLifetime()) {
            int ownerId = entityData.get(INSTABILITY_OWNER);
            if (ownerId >= 0 && level() instanceof net.minecraft.server.level.ServerLevel serverLevel) {
                SpatialInstability.riftClosed(serverLevel);
                entityData.set(INSTABILITY_OWNER, -1);
            }
            discard();
        }
    }

    @Override protected void readAdditionalSaveData(CompoundTag tag) {}
    @Override protected void addAdditionalSaveData(CompoundTag tag) {}
    @Override public boolean shouldBeSaved() { return false; }
}

## Additional entity source: RiftWolfRiftRenderer.java

### java/com/example/riftlord/RiftWolfRiftRenderer.java (7466 bytes)

package com.example.riftlord;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import com.mojang.math.Axis;
import net.minecraft.client.renderer.LightTexture;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.entity.EntityRenderer;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.entity.ItemRenderer;
import net.minecraft.world.item.ItemDisplayContext;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.phys.Vec3;
import org.joml.Quaternionf;
import org.joml.Vector3f;
import net.minecraft.resources.ResourceLocation;
import org.joml.Matrix4f;

final class RiftWolfRiftRenderer extends EntityRenderer<RiftWolfRift> {
    private static final ResourceLocation RIFT_TEXTURE = ResourceLocation.fromNamespaceAndPath(
            RiftLord.ID, "textures/entity/rift_wolf_rift.png");
    private static final ResourceLocation RUNE_TEXTURE = ResourceLocation.fromNamespaceAndPath(
            RiftLord.ID, "textures/entity/rift_wolf_jump_rune.png");
    private static final ResourceLocation ABYSSAL_TEXTURE = ResourceLocation.fromNamespaceAndPath(
            RiftLord.ID, "textures/entity/abyssal_rift.png");

    private final ItemRenderer itemRenderer;

    RiftWolfRiftRenderer(EntityRendererProvider.Context context) {
        super(context);
        this.itemRenderer = context.getItemRenderer();
    }

    private static void quad(VertexConsumer out, PoseStack.Pose pose, float halfWidth,
                             float halfHeight, int alpha, int light) {
        Matrix4f matrix = pose.pose();
        out.addVertex(matrix, -halfWidth, -halfHeight, 0.0F).setColor(255,255,255,alpha)
                .setUv(0.0F,1.0F).setOverlay(OverlayTexture.NO_OVERLAY).setLight(light)
                .setNormal(pose,0.0F,0.0F,1.0F);
        out.addVertex(matrix, halfWidth, -halfHeight, 0.0F).setColor(255,255,255,alpha)
                .setUv(1.0F,1.0F).setOverlay(OverlayTexture.NO_OVERLAY).setLight(light)
                .setNormal(pose,0.0F,0.0F,1.0F);
        out.addVertex(matrix, halfWidth, halfHeight, 0.0F).setColor(255,255,255,alpha)
                .setUv(1.0F,0.0F).setOverlay(OverlayTexture.NO_OVERLAY).setLight(light)
                .setNormal(pose,0.0F,0.0F,1.0F);
        out.addVertex(matrix, -halfWidth, halfHeight, 0.0F).setColor(255,255,255,alpha)
                .setUv(0.0F,0.0F).setOverlay(OverlayTexture.NO_OVERLAY).setLight(light)
                .setNormal(pose,0.0F,0.0F,1.0F);
    }

    @Override public void render(RiftWolfRift entity, float entityYaw, float partialTick,
                                 PoseStack poseStack, MultiBufferSource buffer, int packedLight) {
        int type = entity.getVisualType();
        if (type == RiftWolfRift.TYPE_ABYSSAL_BLADE) {
            Vec3 direction = entity.getViewVector(partialTick);
            if (direction.lengthSqr() < 1.0E-6) direction = new Vec3(0.0, 0.0, 1.0);
            direction = direction.normalize();
            Vector3f forward = new Vector3f((float) direction.x, (float) direction.y, (float) direction.z);
            Quaternionf alignment = new Quaternionf().rotationTo(
                    0.0F, 1.0F, 0.0F, forward.x, forward.y, forward.z);
            poseStack.pushPose();
            poseStack.mulPose(alignment);
            poseStack.mulPose(new Quaternionf().rotationY((entity.tickCount + partialTick) * 0.075F));
            itemRenderer.renderStatic(new ItemStack(RiftLord.WOLF_GRAVESTONE.get()), ItemDisplayContext.GROUND,
                    packedLight, OverlayTexture.NO_OVERLAY, poseStack, buffer, entity.level(), entity.getId());
            poseStack.popPose();
            super.render(entity, entityYaw, partialTick, poseStack, buffer, packedLight);
            return;
        }
        float age = entity.tickCount + partialTick;
        float life = Math.max(1.0F, entity.getLifetime());
        boolean rune = type == RiftWolfRift.TYPE_JUMP_RUNE;
        boolean abyssal = type == RiftWolfRift.TYPE_ABYSSAL;
        float openTicks = rune ? 3.0F : (abyssal ? 12.0F : 8.0F);
        float closeAt = life - (rune ? 8.0F : (abyssal ? 25.0F : 17.0F));
        float open = Math.min(1.0F, age / openTicks);
        float close = age < closeAt ? 1.0F : Math.max(0.0F,
                (life - age) / Math.max(1.0F, life - closeAt));
        float pulse = 1.0F + (abyssal ? 0.055F : 0.035F) * (float)Math.sin(age * 0.34F);
        float usedFactor = abyssal && entity.isPortalUsed() ? 0.34F : 1.0F;
        float selectedFactor = abyssal && entity.isPortalSelected()
                ? 1.0F + 0.10F * (float)Math.sin(age * 0.8F) : 1.0F;
        int alpha = Math.max(0, Math.min(255, (int)(244.0F * open * close * usedFactor)));
        if (alpha <= 0) return;

        poseStack.pushPose();
        if (rune) {
            poseStack.translate(0.0D, 0.045D, 0.0D);
            poseStack.mulPose(Axis.XP.rotationDegrees(90.0F));
            poseStack.mulPose(Axis.ZP.rotationDegrees(age * 4.0F));
            float scale = (1.55F + 0.30F * (1.0F - close)) * open * pulse;
            poseStack.scale(scale, scale, 1.0F);
            VertexConsumer out = buffer.getBuffer(RenderType.entityTranslucent(RUNE_TEXTURE));
            quad(out, poseStack.last(), 0.5F, 0.5F, alpha, LightTexture.FULL_BRIGHT);
        } else {
            poseStack.translate(0.0D, abyssal ? 1.62D : 1.48D, 0.0D);
            if (abyssal) poseStack.mulPose(Axis.YP.rotationDegrees(entityYaw));
            else poseStack.mulPose(this.entityRenderDispatcher.cameraOrientation());
            float width = (abyssal ? 2.85F : 2.42F) * open * close * pulse * selectedFactor;
            float height = (abyssal ? 3.75F : 3.42F) * open * close * selectedFactor;
            poseStack.scale(width, height, 1.0F);
            ResourceLocation texture = abyssal ? ABYSSAL_TEXTURE : RIFT_TEXTURE;
            VertexConsumer out = buffer.getBuffer(RenderType.entityTranslucent(texture));
            PoseStack.Pose pose = poseStack.last();
            if (!abyssal) {
                poseStack.pushPose();
                poseStack.mulPose(Axis.ZP.rotationDegrees(-4.5F));
                quad(out, poseStack.last(), 0.53F, 0.51F, alpha / 3, LightTexture.FULL_BRIGHT);
                poseStack.popPose();
                poseStack.pushPose();
                poseStack.mulPose(Axis.ZP.rotationDegrees(4.0F));
                quad(out, poseStack.last(), 0.49F, 0.49F, alpha / 2, LightTexture.FULL_BRIGHT);
                poseStack.popPose();
            } else {
                poseStack.pushPose();
                poseStack.mulPose(Axis.ZP.rotationDegrees(-3.5F));
                quad(out, poseStack.last(), 0.54F, 0.52F, alpha / 2, LightTexture.FULL_BRIGHT);
                poseStack.popPose();
            }
            quad(out, pose, abyssal ? 0.46F : 0.46F, 0.48F, alpha, LightTexture.FULL_BRIGHT);
        }
        poseStack.popPose();
        super.render(entity, entityYaw, partialTick, poseStack, buffer, packedLight);
    }

    @Override public ResourceLocation getTextureLocation(RiftWolfRift entity) {
        return entity.getVisualType() == RiftWolfRift.TYPE_JUMP_RUNE ? RUNE_TEXTURE
                : (entity.getVisualType() == RiftWolfRift.TYPE_ABYSSAL ? ABYSSAL_TEXTURE : RIFT_TEXTURE);
    }
}

## Additional entity source: RiftWolfSummonItem.java

### java/com/example/riftlord/RiftWolfSummonItem.java (2581 bytes)

package com.example.riftlord;

import net.minecraft.core.BlockPos;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResultHolder;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.Vec3;

public final class RiftWolfSummonItem extends Item {
    public RiftWolfSummonItem(Properties properties) { super(properties); }

    @Override
    public InteractionResultHolder<ItemStack> use(Level level, Player player, InteractionHand hand) {
        ItemStack stack = player.getItemInHand(hand);
        if (!level.isClientSide && level instanceof ServerLevel server) {
            if (player.isShiftKeyDown()) {
                if (RiftWolfSummoning.beginRecall(server, player)) {
                    player.getCooldowns().addCooldown(this, 20);
                } else {
                    player.displayClientMessage(Component.translatable("message.riftlord.wolf_not_found"), true);
                }
                return InteractionResultHolder.sidedSuccess(stack, false);
            }

            Vec3 look = player.getLookAngle();
            Vec3 flat = new Vec3(look.x, 0.0, look.z);
            if (flat.lengthSqr() < 1.0E-4) flat = new Vec3(0, 0, 1);
            flat = flat.normalize();
            Vec3 target = player.position().add(flat.scale(3.8));
            int x = net.minecraft.util.Mth.floor(target.x);
            int z = net.minecraft.util.Mth.floor(target.z);
            int y = player.blockPosition().getY();

            for (int i = 0; i < 10 && y > level.getMinBuildHeight() + 2
                    && level.getBlockState(new BlockPos(x, y - 1, z)).isAir(); i++) y--;

            BlockPos spawn = new BlockPos(x, y, z);
            if (!level.getBlockState(spawn).isAir() || !level.getBlockState(spawn.above()).isAir()) {
                spawn = player.blockPosition().above();
            }

            if (RiftWolfSummoning.begin(server, Vec3.atBottomCenterOf(spawn), player)) {
                player.getCooldowns().addCooldown(this, 45);
                // The call sigil is reusable: use Shift+RMB to recall the same wolf.
            } else {
                player.displayClientMessage(Component.translatable("message.riftlord.wolf_already_summoned"), true);
            }
        }
        return InteractionResultHolder.sidedSuccess(stack, level.isClientSide);
    }
}

## Additional entity source: RiftWolfSummoning.java

### java/com/example/riftlord/RiftWolfSummoning.java (8656 bytes)

package com.example.riftlord;

import net.minecraft.core.BlockPos;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.Vec3;

import java.util.ArrayList;
import java.util.Iterator;
import java.util.List;
import java.util.UUID;

final class RiftWolfSummoning {
    static final String OWNER_LOCK_KEY = "riftlord_has_rift_wolf";
    static final String OWNER_WOLF_UUID_KEY = "riftlord_rift_wolf_uuid";
    private record Pending(ServerLevel level, Vec3 pos, UUID owner, long started) {}
    private static final List<Pending> PENDING = new ArrayList<>();

    private RiftWolfSummoning() {}

    static boolean begin(ServerLevel level, Vec3 pos, Player owner) {
        var tag = owner.getPersistentData();
        if (tag.getBoolean(OWNER_LOCK_KEY)) {
            if (hasPending(owner.getUUID())) return false;
            if (tag.hasUUID(OWNER_WOLF_UUID_KEY)) return false;
            tag.remove(OWNER_LOCK_KEY);
        }
        tag.putBoolean(OWNER_LOCK_KEY, true);

        RiftWolfRift portal = RiftLord.RIFT_WOLF_RIFT.get().create(level);
        if (portal == null) {
            tag.remove(OWNER_LOCK_KEY);
            return false;
        }
        portal.moveTo(pos.x, pos.y, pos.z, owner.getYRot(), 0.0F);
        portal.setVisualType(RiftWolfRift.TYPE_RIFT);
        portal.setInstabilityOwner(owner.getId());
        portal.setLifetime(66);
        portal.setNoGravity(true);
        portal.setInvulnerable(true);
        if (!level.addFreshEntity(portal)) {
            tag.remove(OWNER_LOCK_KEY);
            return false;
        }
        SpatialInstability.add(owner);

        PENDING.add(new Pending(level, pos, owner.getUUID(), level.getGameTime()));
        level.playSound(null, BlockPos.containing(pos), SoundEvents.END_PORTAL_SPAWN,
                SoundSource.PLAYERS, 0.76F, 0.64F);
        level.playSound(null, BlockPos.containing(pos), SoundEvents.WITHER_AMBIENT,
                SoundSource.PLAYERS, 0.34F, 1.48F);
        return true;
    }

    private static boolean hasPending(UUID owner) {
        for (Pending p : PENDING) if (p.owner().equals(owner)) return true;
        return false;
    }

    static boolean beginRecall(ServerLevel currentLevel, Player owner) {
        var tag = owner.getPersistentData();
        if (!tag.hasUUID(OWNER_WOLF_UUID_KEY)) return false;

        UUID wolfId = tag.getUUID(OWNER_WOLF_UUID_KEY);
        MinecraftServer server = currentLevel.getServer();
        for (ServerLevel level : server.getAllLevels()) {
            Entity found = level.getEntity(wolfId);
            if (found instanceof RiftWolf wolf && wolf.isAlive() && wolf.isOwnedBy(owner)) {
                return beginRecall(wolf);
            }
        }
        // Keep the lock if the wolf is merely in an unloaded chunk.
        return false;
    }

    static boolean beginRecall(RiftWolf wolf) {
        if (!(wolf.level() instanceof ServerLevel level) || wolf.isRecalling()) return false;

        Vec3 forward = wolf.getLookAngle().multiply(1.0, 0.0, 1.0);
        if (forward.lengthSqr() < 1.0E-4) forward = new Vec3(0.0, 0.0, 1.0);
        forward = forward.normalize();
        Vec3 riftPos = wolf.position().add(forward.scale(1.55));

        RiftWolfRift portal = RiftLord.RIFT_WOLF_RIFT.get().create(level);
        if (portal == null) return false;
        portal.moveTo(riftPos.x, riftPos.y, riftPos.z, wolf.getYRot(), 0.0F);
        portal.setVisualType(RiftWolfRift.TYPE_RIFT);
        ServerPlayer owner = level.getServer().getPlayerList().getPlayer(wolf.getOwnerUUID());
        if (owner != null) portal.setInstabilityOwner(owner.getId());
        portal.setLifetime(54);
        portal.setNoGravity(true);
        portal.setInvulnerable(true);
        if (!level.addFreshEntity(portal)) return false;
        if (owner != null) SpatialInstability.add(owner);

        wolf.beginRecall();
        level.playSound(null, BlockPos.containing(riftPos), SoundEvents.END_PORTAL_SPAWN,
                SoundSource.PLAYERS, 0.72F, 0.92F);
        level.playSound(null, BlockPos.containing(wolf.position()), SoundEvents.RAVAGER_ROAR,
                SoundSource.HOSTILE, 0.52F, 1.62F);
        return true;
    }

    static void spawnJumpRune(ServerLevel level, Vec3 position, float yaw) {
        RiftWolfRift rune = RiftLord.RIFT_WOLF_RIFT.get().create(level);
        if (rune == null) return;
        rune.moveTo(position.x, position.y + 0.02, position.z, yaw, 0.0F);
        rune.setVisualType(RiftWolfRift.TYPE_JUMP_RUNE);
        rune.setLifetime(20);
        rune.setNoGravity(true);
        rune.setInvulnerable(true);
        level.addFreshEntity(rune);
    }

    static void finishRecall(RiftWolf wolf) {
        releaseOwner(wolf.level(), wolf.getOwnerUUID());
    }

    static void releaseOwner(Level level, UUID ownerId) {
        if (ownerId == null || level.getServer() == null) return;
        ServerPlayer owner = level.getServer().getPlayerList().getPlayer(ownerId);
        if (owner != null) {
            owner.getPersistentData().remove(OWNER_LOCK_KEY);
            owner.getPersistentData().remove(OWNER_WOLF_UUID_KEY);
        }
    }

    private static void releaseOwner(MinecraftServer server, UUID ownerId) {
        if (ownerId == null) return;
        ServerPlayer owner = server.getPlayerList().getPlayer(ownerId);
        if (owner != null) {
            owner.getPersistentData().remove(OWNER_LOCK_KEY);
            owner.getPersistentData().remove(OWNER_WOLF_UUID_KEY);
        }
    }

    static void serverTick(MinecraftServer server) {
        Iterator<Pending> iterator = PENDING.iterator();
        while (iterator.hasNext()) {
            Pending p = iterator.next();
            if (server.getLevel(p.level().dimension()) != p.level()) {
                releaseOwner(server, p.owner());
                iterator.remove();
                continue;
            }

            long age = p.level().getGameTime() - p.started();
            if (age < 0 || age > 70) {
                releaseOwner(server, p.owner());
                iterator.remove();
                continue;
            }

            if (age == 17) {
                ServerPlayer owner = server.getPlayerList().getPlayer(p.owner());
                if (owner == null || !owner.isAlive()) {
                    releaseOwner(server, p.owner());
                    iterator.remove();
                    continue;
                }

                RiftWolf wolf = RiftLord.RIFT_WOLF.get().create(p.level());
                if (wolf == null) {
                    releaseOwner(server, p.owner());
                    iterator.remove();
                    continue;
                }

                Vec3 towardOwner = owner.position().subtract(p.pos()).multiply(1.0, 0.0, 1.0);
                if (towardOwner.lengthSqr() < 1.0E-4) {
                    Vec3 look = owner.getLookAngle();
                    towardOwner = new Vec3(-look.x, 0.0, -look.z);
                }
                if (towardOwner.lengthSqr() < 1.0E-4) towardOwner = new Vec3(0.0, 0.0, -1.0);
                towardOwner = towardOwner.normalize();
                float yaw = (float) net.minecraft.util.Mth.wrapDegrees(
                        net.minecraft.util.Mth.atan2(-towardOwner.x, towardOwner.z)
                                * net.minecraft.util.Mth.RAD_TO_DEG);

                wolf.moveTo(p.pos().x, p.pos().y + 0.04, p.pos().z, yaw, 0.0F);
                wolf.tame(owner);
                wolf.setOrderedToSit(false);
                wolf.setPersistenceRequired();
                wolf.setDeltaMovement(towardOwner.scale(0.23).add(0.0, 0.76, 0.0));
                wolf.hasImpulse = true;

                if (!p.level().addFreshEntity(wolf)) {
                    releaseOwner(server, p.owner());
                    iterator.remove();
                    continue;
                }
                owner.getPersistentData().putUUID(OWNER_WOLF_UUID_KEY, wolf.getUUID());

                p.level().playSound(null, BlockPos.containing(p.pos()), SoundEvents.RAVAGER_ROAR,
                        SoundSource.HOSTILE, 0.82F, 1.36F);
                p.level().playSound(null, BlockPos.containing(p.pos()), SoundEvents.ANVIL_LAND,
                        SoundSource.HOSTILE, 0.34F, 1.72F);
            }
            if (age >= 66) iterator.remove();
        }
    }
}

## Additional entity source: herald/HeraldArrival.java

### java/com/example/riftlord/herald/HeraldArrival.java (3160 bytes)

package com.example.riftlord.herald;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.Difficulty;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.phys.Vec3;

/** The search never acquires a chunk ticket or requests generation. */
public final class HeraldArrival {
    private HeraldArrival() {}

    public static boolean spawn(ServerLevel world, EntityType<RiftHerald> type) {
        if (world.getDifficulty() == Difficulty.PEACEFUL) return false;
        var players = world.players().stream().filter(RiftHerald::eligible).toList();
        if (players.isEmpty()) return false;
        int offset = world.random.nextInt(players.size());
        for (int i = 0; i < Math.min(4, players.size()); i++) {
            var player = players.get((offset + i) % players.size());
            int heading = world.random.nextInt(16);
            for (int j = 0; j < 16; j++) {
                double a = (heading + j) * Math.PI / 8, r = 14 + j % 4 * 3;
                BlockPos p = BlockPos.containing(player.getX() + Math.cos(a)*r, player.getY(), player.getZ() + Math.sin(a)*r);
                int x = p.getX() & 15, z = p.getZ() & 15;
                if (x < 3 || x > 12 || z < 3 || z > 12) continue;
                var chunk = world.getChunkSource().getChunkNow(p.getX() >> 4, p.getZ() >> 4);
                if (chunk == null) continue;
                int y = chunk.getHeight(Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, x, z) + 1;
                p = p.atY(y);
                var floor = p.below();
                if (Math.abs(y-player.getY()) > 12 || y <= world.getMinBuildHeight() || y+5 >= world.getMaxBuildHeight()
                        || !world.isPositionEntityTicking(p) || !chunk.getFluidState(floor).isEmpty()
                        || !chunk.getBlockState(floor).isFaceSturdy(world, floor, Direction.UP)) continue;
                Vec3 v = Vec3.atBottomCenterOf(p);
                if (players.stream().anyMatch(other -> other.distanceToSqr(v) < 121)) continue;
                var bounds = type.getDimensions().makeBoundingBox(v);
                if (!world.getWorldBorder().isWithinBounds(bounds) || !world.noCollision(bounds)
                        || world.containsAnyLiquid(bounds) || !world.getEntities(null, bounds).isEmpty()) continue;
                var mob = type.create(world);
                if (mob == null) return false;
                float yaw = (float)Math.toDegrees(Math.atan2(v.x-player.getX(), player.getZ()-v.z));
                mob.moveTo(v.x, v.y, v.z, yaw, 0);
                mob.yBodyRot = yaw;
                mob.setYHeadRot(yaw);
                mob.setAnchor(p);
                if (!world.addFreshEntity(mob)) continue;
                world.getServer().getPlayerList().broadcastSystemMessage(Component.translatable(
                        "event.riftlord.herald.arrival", p.getX(), y, p.getZ()), false);
                return true;
            }
        }
        return false;
    }
}

## HUD / overlay drawing candidates

### Client.java:13
11: import net.minecraft.world.phys.Vec3;
12: import net.minecraft.world.phys.EntityHitResult;
13: import net.minecraft.client.gui.GuiGraphics;
14: import net.minecraft.network.chat.Component;
15: import net.minecraft.resources.ResourceLocation;
16: import net.neoforged.neoforge.client.event.RegisterGuiLayersEvent;

### Client.java:476
474:     private static final float HUD_SCALE = 0.55f;
475: 
476:     private static void hud(GuiGraphics g, DeltaTracker delta) {
477:         Minecraft mc = Minecraft.getInstance();
478:         if (mc.player == null || mc.options.hideGui) return;
479:         boolean riftSet = Abilities.fullSet(mc.player);

### Client.java:511
509:                 int width = Math.max(0, Math.min(100, left / 12));
510:                 int x = g.guiWidth() / 2 - 50;
511:                 g.fill(x, 8, x + 100, 12, 0xAA000000);
512:                 g.fill(x, 8, x + width, 12, 0xFFD01830);
513:                 g.drawCenteredString(mc.font, Integer.toString((left + 19) / 20) + "с",
514:                         g.guiWidth() / 2, 14, 0xFFFF657E);

### Client.java:512
510:                 int x = g.guiWidth() / 2 - 50;
511:                 g.fill(x, 8, x + 100, 12, 0xAA000000);
512:                 g.fill(x, 8, x + width, 12, 0xFFD01830);
513:                 g.drawCenteredString(mc.font, Integer.toString((left + 19) / 20) + "с",
514:                         g.guiWidth() / 2, 14, 0xFFFF657E);
515:             }

### Client.java:523
521:             int panelX = centerX - 85;
522:             int panelY = g.guiHeight() - 58;
523:             g.fill(panelX, panelY, panelX + 170, panelY + 34, 0xC80A050B);
524:             g.fill(panelX, panelY, panelX + 170, panelY + 1, 0xFF8D1830);
525:             g.fill(panelX, panelY + 33, panelX + 170, panelY + 34, 0xFF501020);
526:             g.drawCenteredString(mc.font, Component.literal("МИРОВОЙ СЛЭШ"),

### Client.java:524
522:             int panelY = g.guiHeight() - 58;
523:             g.fill(panelX, panelY, panelX + 170, panelY + 34, 0xC80A050B);
524:             g.fill(panelX, panelY, panelX + 170, panelY + 1, 0xFF8D1830);
525:             g.fill(panelX, panelY + 33, panelX + 170, panelY + 34, 0xFF501020);
526:             g.drawCenteredString(mc.font, Component.literal("МИРОВОЙ СЛЭШ"),
527:                     centerX, panelY + 3, 0xFFFF7188);

### Client.java:525
523:             g.fill(panelX, panelY, panelX + 170, panelY + 34, 0xC80A050B);
524:             g.fill(panelX, panelY, panelX + 170, panelY + 1, 0xFF8D1830);
525:             g.fill(panelX, panelY + 33, panelX + 170, panelY + 34, 0xFF501020);
526:             g.drawCenteredString(mc.font, Component.literal("МИРОВОЙ СЛЭШ"),
527:                     centerX, panelY + 3, 0xFFFF7188);
528: 

### Client.java:538
536:                     color = 0xFFFFA0B0;
537:                 }
538:                 g.fill(x, barY, x + 7, barY + 6, color);
539:                 if (i < filled) g.fill(x, barY, x + 7, barY + 1, 0xFFFF8496);
540:             }
541:             String status = charge == CHARGE ? "ГОТОВО" : (charge * 100 / CHARGE) + "%";

### Client.java:539
537:                 }
538:                 g.fill(x, barY, x + 7, barY + 6, color);
539:                 if (i < filled) g.fill(x, barY, x + 7, barY + 1, 0xFFFF8496);
540:             }
541:             String status = charge == CHARGE ? "ГОТОВО" : (charge * 100 / CHARGE) + "%";
542:             g.drawCenteredString(mc.font, Component.literal(status),

### Client.java:550
548:             int panelX = centerX - 85;
549:             int panelY = g.guiHeight() - 58;
550:             g.fill(panelX, panelY, panelX + 170, panelY + 34, 0xC80A050B);
551:             g.fill(panelX, panelY, panelX + 170, panelY + 1, 0xFF8D1830);
552:             g.drawCenteredString(mc.font, Component.literal("МИРОВОЙ СЛЭШ"),
553:                     centerX, panelY + 5, 0xFFFF7188);

### Client.java:551
549:             int panelY = g.guiHeight() - 58;
550:             g.fill(panelX, panelY, panelX + 170, panelY + 34, 0xC80A050B);
551:             g.fill(panelX, panelY, panelX + 170, panelY + 1, 0xFF8D1830);
552:             g.drawCenteredString(mc.font, Component.literal("МИРОВОЙ СЛЭШ"),
553:                     centerX, panelY + 5, 0xFFFF7188);
554:             g.drawCenteredString(mc.font, Component.literal("ПЕРЕЗАРЯДКА: "

### PhaseClient.java:36
34:         bus.addListener((RenderPlayerEvent.Pre e) -> { if (hidden(e.getEntity().getId())) e.setCanceled(true); });
35:         bus.addListener((RenderHandEvent e) -> { if (selfHidden()) e.setCanceled(true); });
36:         bus.addListener((RenderGuiEvent.Post e) -> {
37:             if (!selfHidden()) return;
38:             var g = e.getGuiGraphics();
39:             int w = g.guiWidth(), h = g.guiHeight();

### PhaseClient.java:38
36:         bus.addListener((RenderGuiEvent.Post e) -> {
37:             if (!selfHidden()) return;
38:             var g = e.getGuiGraphics();
39:             int w = g.guiWidth(), h = g.guiHeight();
40:             g.fill(0, 0, w, h, 0x5520080B);
41:             g.fillGradient(0, 0, w, h / 4, 0xCC160006, 0);

### PhaseClient.java:40
38:             var g = e.getGuiGraphics();
39:             int w = g.guiWidth(), h = g.guiHeight();
40:             g.fill(0, 0, w, h, 0x5520080B);
41:             g.fillGradient(0, 0, w, h / 4, 0xCC160006, 0);
42:             g.fillGradient(0, h - h / 4, w, h, 0, 0xCC160006);
43:             State s = STATES.get(Minecraft.getInstance().player.getId());

### RiftIntroClient.java:5
3: import net.minecraft.client.CameraType;
4: import net.minecraft.client.Minecraft;
5: import net.minecraft.client.gui.GuiGraphics;
6: import net.minecraft.world.phys.Vec3;
7: import net.neoforged.neoforge.client.event.ClientTickEvent;
8: import net.neoforged.neoforge.client.event.RenderGuiEvent;

### RiftIntroClient.java:8
6: import net.minecraft.world.phys.Vec3;
7: import net.neoforged.neoforge.client.event.ClientTickEvent;
8: import net.neoforged.neoforge.client.event.RenderGuiEvent;
9: import net.neoforged.neoforge.client.event.RenderLevelStageEvent;
10: import net.neoforged.neoforge.common.NeoForge;
11: 

### RiftIntroClient.java:141
139:     }
140: 
141:     private static void renderFade(RenderGuiEvent.Post event) {
142:         if (!active || !ending || endingTicks < 0) return;
143:         GuiGraphics graphics = event.getGuiGraphics();
144:         float alpha;

### RiftIntroClient.java:143
141:     private static void renderFade(RenderGuiEvent.Post event) {
142:         if (!active || !ending || endingTicks < 0) return;
143:         GuiGraphics graphics = event.getGuiGraphics();
144:         float alpha;
145:         if (endingTicks < 12) {
146:             alpha = smooth(endingTicks / 12.0F);

### RiftIntroClient.java:153
151:         }
152:         int a = Math.max(0, Math.min(255, Math.round(alpha * 255.0F)));
153:         graphics.fill(0, 0, graphics.guiWidth(), graphics.guiHeight(), (a << 24));
154:     }
155: 
156:     private static void renderRift(RenderLevelStageEvent event) {

### worldgen/CitadelArchitecture.java:16
14:         if(x>=ax&&x<=bx&&y>=ay&&y<=by&&z>=az&&z<=bz)sink.set(x,y,z,m);
15:     }
16:     private void fill(int x,int y,int z,int ex,int ey,int ez,Material m) {
17:         for(int i=Math.max(x,ax);i<=Math.min(ex,bx);i++)
18:             for(int k=Math.max(z,az);k<=Math.min(ez,bz);k++)
19:                 for(int j=Math.max(y,ay);j<=Math.min(ey,by);j++)sink.set(i,j,k,m);

### worldgen/CitadelArchitecture.java:26
24:         // Terraces follow the island instead of a rectangular floating floor.
25:         for(int x=Math.max(-74,ax);x<=Math.min(74,bx);x++)for(int z=Math.max(-55,az);z<=Math.min(78,bz);z++) {
26:             if(x*x/5476.0+(z-12.0)*(z-12.0)/4356.0<1)fill(x,0,z,x,1,z,Material.TILE);
27:         }
28:         fill(-42,2,-33,42,3,61,Material.BRICK);
29:         for(int n=0;n<6;n++)fill(-13,2+n,-55+n*2,13,2+n,-44+n*2,Material.TILE);

### worldgen/CitadelArchitecture.java:28
26:             if(x*x/5476.0+(z-12.0)*(z-12.0)/4356.0<1)fill(x,0,z,x,1,z,Material.TILE);
27:         }
28:         fill(-42,2,-33,42,3,61,Material.BRICK);
29:         for(int n=0;n<6;n++)fill(-13,2+n,-55+n*2,13,2+n,-44+n*2,Material.TILE);
30:         // Main cathedral and asymmetrical wing chapels.
31:         hall(0,7,23,24,39,32);

### worldgen/CitadelArchitecture.java:29
27:         }
28:         fill(-42,2,-33,42,3,61,Material.BRICK);
29:         for(int n=0;n<6;n++)fill(-13,2+n,-55+n*2,13,2+n,-44+n*2,Material.TILE);
30:         // Main cathedral and asymmetrical wing chapels.
31:         hall(0,7,23,24,39,32);
32:         hall(-43,4,19,12,24,24);hall(43,4,29,12,29,25);

### worldgen/CitadelArchitecture.java:35
33:         for(int side:new int[]{-1,1}) {
34:             int l=side<0?-34:24,r=side<0?-24:34;
35:             fill(l,7,10,r,7,18,Material.TILE);
36:             for(int z=10;z<=18;z+=8)fill(l,18,z,r,19,z,Material.OBSIDIAN);
37:             // Doorways connecting side wings and nave, cut after wall decoration.
38:             fill(l-2,8,11,r+2,14,16,Material.AIR);

### worldgen/CitadelArchitecture.java:36
34:             int l=side<0?-34:24,r=side<0?-24:34;
35:             fill(l,7,10,r,7,18,Material.TILE);
36:             for(int z=10;z<=18;z+=8)fill(l,18,z,r,19,z,Material.OBSIDIAN);
37:             // Doorways connecting side wings and nave, cut after wall decoration.
38:             fill(l-2,8,11,r+2,14,16,Material.AIR);
39:         }

### worldgen/CitadelArchitecture.java:38
36:             for(int z=10;z<=18;z+=8)fill(l,18,z,r,19,z,Material.OBSIDIAN);
37:             // Doorways connecting side wings and nave, cut after wall decoration.
38:             fill(l-2,8,11,r+2,14,16,Material.AIR);
39:         }
40:         tower(0,64,14,101,0);
41:         tower(-62,-24,11,65,1);tower(62,-15,12,79,2);

### worldgen/CitadelArchitecture.java:46
44:         wall(-62,-24,-63,51,16);wall(62,-15,59,63,20);
45:         wall(-63,51,-32,68,18);wall(32,71,59,63,22);
46:         fill(-25,2,-49,25,30,-43,Material.BRICK);
47:         arch(0,3,-50,10,25,8);
48:         tower(-23,-46,7,44,7);tower(23,-46,7,50,8);
49:         bridge();throne();

### worldgen/CitadelArchitecture.java:53
51:         for(int y=107;y<=144;y++) {
52:             int r=Math.max(1,(int)(5*Math.sin(Math.PI*(y-106)/39.0)));
53:             fill(-r,y,63,r,y,65,Material.GLASS);block(0,y,64,Material.VEIN);
54:         }
55:         ring(0,123,64,25);ring(0,141,64,18);
56:         for(int i=0;i<9;i++) {

### worldgen/CitadelArchitecture.java:59
57:             double a=i*2.399963;int x=(int)(83*Math.cos(a)),z=(int)(79*Math.sin(a));
58:             if(z<-55&&Math.abs(x)<20)continue;
59:             fill(x-5,-8,z-5,x+5,-6,z+5,Material.ROCK);
60:             // Inverted shards taper downwards, detached from terrain.
61:             for(int y=-28;y<-8;y++){int r=(y+29)/4;fill(x-r,y,z-r,x+r,y,z+r,Material.OBSIDIAN);}
62:             fill(x-2,-5,z-2,x+2,5+i%4*3,z+2,Material.BRICK);

### worldgen/CitadelArchitecture.java:61
59:             fill(x-5,-8,z-5,x+5,-6,z+5,Material.ROCK);
60:             // Inverted shards taper downwards, detached from terrain.
61:             for(int y=-28;y<-8;y++){int r=(y+29)/4;fill(x-r,y,z-r,x+r,y,z+r,Material.OBSIDIAN);}
62:             fill(x-2,-5,z-2,x+2,5+i%4*3,z+2,Material.BRICK);
63:             fill(x,-5,z,x,3,z,Material.VEIN);
64:         }

### worldgen/CitadelArchitecture.java:62
60:             // Inverted shards taper downwards, detached from terrain.
61:             for(int y=-28;y<-8;y++){int r=(y+29)/4;fill(x-r,y,z-r,x+r,y,z+r,Material.OBSIDIAN);}
62:             fill(x-2,-5,z-2,x+2,5+i%4*3,z+2,Material.BRICK);
63:             fill(x,-5,z,x,3,z,Material.VEIN);
64:         }
65:     }

### worldgen/CitadelArchitecture.java:63
61:             for(int y=-28;y<-8;y++){int r=(y+29)/4;fill(x-r,y,z-r,x+r,y,z+r,Material.OBSIDIAN);}
62:             fill(x-2,-5,z-2,x+2,5+i%4*3,z+2,Material.BRICK);
63:             fill(x,-5,z,x,3,z,Material.VEIN);
64:         }
65:     }
66:     private void island() {

### worldgen/CitadelArchitecture.java:81
79:         if(x+rx+9<ax||x-rx-9>bx||z+rz+2<az||z-rz-2>bz)return;
80:         // Clear only the planned indoor volume: no landscape-wide air box.
81:         fill(x-rx+2,y+2,z-rz+2,x+rx-2,y+h,z+rz-2,Material.AIR);
82:         fill(x-rx,y,z-rz,x+rx,y+1,z+rz,Material.TILE);
83:         fill(x-rx,y+2,z-rz,x-rx+2,y+h,z+rz,Material.BRICK);
84:         fill(x+rx-2,y+2,z-rz,x+rx,y+h,z+rz,Material.BRICK);

### worldgen/CitadelArchitecture.java:82
80:         // Clear only the planned indoor volume: no landscape-wide air box.
81:         fill(x-rx+2,y+2,z-rz+2,x+rx-2,y+h,z+rz-2,Material.AIR);
82:         fill(x-rx,y,z-rz,x+rx,y+1,z+rz,Material.TILE);
83:         fill(x-rx,y+2,z-rz,x-rx+2,y+h,z+rz,Material.BRICK);
84:         fill(x+rx-2,y+2,z-rz,x+rx,y+h,z+rz,Material.BRICK);
85:         fill(x-rx,y+2,z-rz,x+rx,y+h,z-rz+2,Material.BRICK);

### worldgen/CitadelArchitecture.java:83
81:         fill(x-rx+2,y+2,z-rz+2,x+rx-2,y+h,z+rz-2,Material.AIR);
82:         fill(x-rx,y,z-rz,x+rx,y+1,z+rz,Material.TILE);
83:         fill(x-rx,y+2,z-rz,x-rx+2,y+h,z+rz,Material.BRICK);
84:         fill(x+rx-2,y+2,z-rz,x+rx,y+h,z+rz,Material.BRICK);
85:         fill(x-rx,y+2,z-rz,x+rx,y+h,z-rz+2,Material.BRICK);
86:         fill(x-rx,y+2,z+rz-2,x+rx,y+h,z+rz,Material.BRICK);

### worldgen/CitadelArchitecture.java:84
82:         fill(x-rx,y,z-rz,x+rx,y+1,z+rz,Material.TILE);
83:         fill(x-rx,y+2,z-rz,x-rx+2,y+h,z+rz,Material.BRICK);
84:         fill(x+rx-2,y+2,z-rz,x+rx,y+h,z+rz,Material.BRICK);
85:         fill(x-rx,y+2,z-rz,x+rx,y+h,z-rz+2,Material.BRICK);
86:         fill(x-rx,y+2,z+rz-2,x+rx,y+h,z+rz,Material.BRICK);
87:         arch(x,y+2,z-rz-1,Math.min(9,rx-4),h-5,5);

### worldgen/CitadelArchitecture.java:85
83:         fill(x-rx,y+2,z-rz,x-rx+2,y+h,z+rz,Material.BRICK);
84:         fill(x+rx-2,y+2,z-rz,x+rx,y+h,z+rz,Material.BRICK);
85:         fill(x-rx,y+2,z-rz,x+rx,y+h,z-rz+2,Material.BRICK);
86:         fill(x-rx,y+2,z+rz-2,x+rx,y+h,z+rz,Material.BRICK);
87:         arch(x,y+2,z-rz-1,Math.min(9,rx-4),h-5,5);
88:         for(int dx=-rx;dx<=rx;dx++) {

### worldgen/CitadelArchitecture.java:86
84:         fill(x+rx-2,y+2,z-rz,x+rx,y+h,z+rz,Material.BRICK);
85:         fill(x-rx,y+2,z-rz,x+rx,y+h,z-rz+2,Material.BRICK);
86:         fill(x-rx,y+2,z+rz-2,x+rx,y+h,z+rz,Material.BRICK);
87:         arch(x,y+2,z-rz-1,Math.min(9,rx-4),h-5,5);
88:         for(int dx=-rx;dx<=rx;dx++) {
89:             int roof=y+h+(rx-Math.abs(dx))*2/3;

### worldgen/CitadelArchitecture.java:90
88:         for(int dx=-rx;dx<=rx;dx++) {
89:             int roof=y+h+(rx-Math.abs(dx))*2/3;
90:             fill(x+dx,roof,z-rz,x+dx,roof+1,z+rz,Material.OBSIDIAN);
91:         }
92:         for(int dz=-rz+7;dz<rz;dz+=10) {
93:             for(int side:new int[]{-1,1}) {

### worldgen/CitadelArchitecture.java:95
93:             for(int side:new int[]{-1,1}) {
94:                 int sx=x+side*rx,col=x+side*(rx-6);
95:                 fill(sx-1,y+7,z+dz-2,sx+1,y+h-5,z+dz+2,Material.GLASS);
96:                 fill(sx+side*2-1,y,z+dz-2,sx+side*2+1,y+h+3,z+dz+2,Material.OBSIDIAN);
97:                 spire(sx+side*2,y+h+3,z+dz,2,12);
98:                 fill(col-1,y+2,z+dz-1,col+1,y+h-1,z+dz+1,Material.OBSIDIAN);

### worldgen/CitadelArchitecture.java:96
94:                 int sx=x+side*rx,col=x+side*(rx-6);
95:                 fill(sx-1,y+7,z+dz-2,sx+1,y+h-5,z+dz+2,Material.GLASS);
96:                 fill(sx+side*2-1,y,z+dz-2,sx+side*2+1,y+h+3,z+dz+2,Material.OBSIDIAN);
97:                 spire(sx+side*2,y+h+3,z+dz,2,12);
98:                 fill(col-1,y+2,z+dz-1,col+1,y+h-1,z+dz+1,Material.OBSIDIAN);
99:                 fill(col,y+5,z+dz-2,col,y+9,z+dz-2,Material.VEIN);

### worldgen/CitadelArchitecture.java:98
96:                 fill(sx+side*2-1,y,z+dz-2,sx+side*2+1,y+h+3,z+dz+2,Material.OBSIDIAN);
97:                 spire(sx+side*2,y+h+3,z+dz,2,12);
98:                 fill(col-1,y+2,z+dz-1,col+1,y+h-1,z+dz+1,Material.OBSIDIAN);
99:                 fill(col,y+5,z+dz-2,col,y+9,z+dz-2,Material.VEIN);
100:                 for(int k=0;k<8;k++)fill(sx+side*k,y+h-k,z+dz,sx+side*k,y+h-k+2,z+dz,Material.BRICK);
101:             }

### worldgen/CitadelArchitecture.java:99
97:                 spire(sx+side*2,y+h+3,z+dz,2,12);
98:                 fill(col-1,y+2,z+dz-1,col+1,y+h-1,z+dz+1,Material.OBSIDIAN);
99:                 fill(col,y+5,z+dz-2,col,y+9,z+dz-2,Material.VEIN);
100:                 for(int k=0;k<8;k++)fill(sx+side*k,y+h-k,z+dz,sx+side*k,y+h-k+2,z+dz,Material.BRICK);
101:             }
102:             for(int dx=-rx+3;dx<=rx-3;dx++) {

### worldgen/CitadelArchitecture.java:100
98:                 fill(col-1,y+2,z+dz-1,col+1,y+h-1,z+dz+1,Material.OBSIDIAN);
99:                 fill(col,y+5,z+dz-2,col,y+9,z+dz-2,Material.VEIN);
100:                 for(int k=0;k<8;k++)fill(sx+side*k,y+h-k,z+dz,sx+side*k,y+h-k+2,z+dz,Material.BRICK);
101:             }
102:             for(int dx=-rx+3;dx<=rx-3;dx++) {
103:                 int roof=y+h-2+(rx-Math.abs(dx))/3;

### worldgen/CitadelArchitecture.java:104
102:             for(int dx=-rx+3;dx<=rx-3;dx++) {
103:                 int roof=y+h-2+(rx-Math.abs(dx))/3;
104:                 fill(x+dx,roof,z+dz,x+dx,roof+1,z+dz,Material.CRIMSON);
105:             }
106:         }
107:         for(int floor:new int[]{12,24})if(floor<h-5)for(int side:new int[]{-1,1}) {

### worldgen/CitadelArchitecture.java:109
107:         for(int floor:new int[]{12,24})if(floor<h-5)for(int side:new int[]{-1,1}) {
108:             int l=side<0?x-rx+3:x+rx-6,r=l+3;
109:             fill(l,y+floor,z-rz+3,r,y+floor,z+rz-3,Material.TILE);
110:             for(int k=0;k<floor;k++)fill(l,y+2+k,z-rz+4+k,r,y+2+k,z-rz+4+k,Material.TILE);
111:             int rail=side<0?r:l;
112:             for(int dz=-rz+3;dz<rz-3;dz+=2)fill(rail,y+floor+1,z+dz,rail,y+floor+2,z+dz,Material.OBSIDIAN);

### worldgen/CitadelArchitecture.java:110
108:             int l=side<0?x-rx+3:x+rx-6,r=l+3;
109:             fill(l,y+floor,z-rz+3,r,y+floor,z+rz-3,Material.TILE);
110:             for(int k=0;k<floor;k++)fill(l,y+2+k,z-rz+4+k,r,y+2+k,z-rz+4+k,Material.TILE);
111:             int rail=side<0?r:l;
112:             for(int dz=-rz+3;dz<rz-3;dz+=2)fill(rail,y+floor+1,z+dz,rail,y+floor+2,z+dz,Material.OBSIDIAN);
113:         }

### worldgen/CitadelArchitecture.java:112
110:             for(int k=0;k<floor;k++)fill(l,y+2+k,z-rz+4+k,r,y+2+k,z-rz+4+k,Material.TILE);
111:             int rail=side<0?r:l;
112:             for(int dz=-rz+3;dz<rz-3;dz+=2)fill(rail,y+floor+1,z+dz,rail,y+floor+2,z+dz,Material.OBSIDIAN);
113:         }
114:     }
115:     private void tower(int x,int z,int r,int h,int variant) {

### worldgen/CitadelArchitecture.java:136
134:             int dx=s==0?k:s==1?r-4:s==2?-k:-(r-4);
135:             int dz=s==0?-(r-4):s==1?k:s==2?r-4:-k;
136:             fill(x+dx,y+1,z+dz,x+dx+1,y+3,z+dz+1,Material.AIR);
137:             fill(x+dx,y,z+dz,x+dx+1,y,z+dz+1,Material.TILE);
138:         }
139:     }

### worldgen/CitadelArchitecture.java:137
135:             int dz=s==0?-(r-4):s==1?k:s==2?r-4:-k;
136:             fill(x+dx,y+1,z+dz,x+dx+1,y+3,z+dz+1,Material.AIR);
137:             fill(x+dx,y,z+dz,x+dx+1,y,z+dz+1,Material.TILE);
138:         }
139:     }
140:     private void wall(int x,int z,int ex,int ez,int h) {

### worldgen/CitadelArchitecture.java:144
142:         for(int i=0;i<=n;i++) {
143:             int a=x+(ex-x)*i/n,b=z+(ez-z)*i/n;
144:             fill(a-2,2,b-2,a+2,h,b+2,Material.BRICK);
145:             fill(a-3,h+1,b-3,a+3,h+1,b+3,Material.TILE);
146:             if(i%6<3)for(int side:new int[]{-1,1})fill(a+side*3,h+2,b-1,a+side*3,h+3,b+1,Material.OBSIDIAN);
147:         }

### worldgen/CitadelArchitecture.java:145
143:             int a=x+(ex-x)*i/n,b=z+(ez-z)*i/n;
144:             fill(a-2,2,b-2,a+2,h,b+2,Material.BRICK);
145:             fill(a-3,h+1,b-3,a+3,h+1,b+3,Material.TILE);
146:             if(i%6<3)for(int side:new int[]{-1,1})fill(a+side*3,h+2,b-1,a+side*3,h+3,b+1,Material.OBSIDIAN);
147:         }
148:     }

### worldgen/CitadelArchitecture.java:146
144:             fill(a-2,2,b-2,a+2,h,b+2,Material.BRICK);
145:             fill(a-3,h+1,b-3,a+3,h+1,b+3,Material.TILE);
146:             if(i%6<3)for(int side:new int[]{-1,1})fill(a+side*3,h+2,b-1,a+side*3,h+3,b+1,Material.OBSIDIAN);
147:         }
148:     }
149:     private void bridge() {

### worldgen/CitadelArchitecture.java:150
148:     }
149:     private void bridge() {
150:         fill(-8,0,-132,8,1,-55,Material.BRICK);
151:         fill(-1,1,-132,1,1,-55,Material.CRIMSON);
152:         for(int z=-132;z<=-55;z++) {
153:             fill(-8,2,z,-8,3,z,Material.OBSIDIAN);fill(8,2,z,8,3,z,Material.OBSIDIAN);

### worldgen/CitadelArchitecture.java:151
149:     private void bridge() {
150:         fill(-8,0,-132,8,1,-55,Material.BRICK);
151:         fill(-1,1,-132,1,1,-55,Material.CRIMSON);
152:         for(int z=-132;z<=-55;z++) {
153:             fill(-8,2,z,-8,3,z,Material.OBSIDIAN);fill(8,2,z,8,3,z,Material.OBSIDIAN);
154:             if(z%5==0)block(0,1,z,Material.VEIN);

### worldgen/CitadelArchitecture.java:153
151:         fill(-1,1,-132,1,1,-55,Material.CRIMSON);
152:         for(int z=-132;z<=-55;z++) {
153:             fill(-8,2,z,-8,3,z,Material.OBSIDIAN);fill(8,2,z,8,3,z,Material.OBSIDIAN);
154:             if(z%5==0)block(0,1,z,Material.VEIN);
155:         }
156:         for(int z=-126;z<=-60;z+=15) {

### worldgen/CitadelArchitecture.java:158
156:         for(int z=-126;z<=-60;z+=15) {
157:             spire(-9,2,z,2,12);spire(9,2,z,2,12);
158:             fill(-6,-3,z-2,6,-1,z+2,Material.OBSIDIAN);
159:             for(int y=-15;y<-4;y++){int r=(y+16)/3;fill(-r,y,z-r,r,y,z+r,Material.ROCK);}
160:         }
161:     }

### worldgen/CitadelArchitecture.java:159
157:             spire(-9,2,z,2,12);spire(9,2,z,2,12);
158:             fill(-6,-3,z-2,6,-1,z+2,Material.OBSIDIAN);
159:             for(int y=-15;y<-4;y++){int r=(y+16)/3;fill(-r,y,z-r,r,y,z+r,Material.ROCK);}
160:         }
161:     }
162:     private void throne() {

### worldgen/CitadelArchitecture.java:164
162:     private void throne() {
163:         // Interior approach stairs meet the nave floor at y=8.
164:         for(int i=0;i<5;i++)fill(-10+i,9+i,34+i,10-i,9+i,47,Material.CRIMSON);
165:         fill(-3,14,44,3,16,48,Material.OBSIDIAN);fill(-3,17,47,3,26,48,Material.OBSIDIAN);
166:         spire(0,25,48,3,12);fill(0,18,46,0,23,46,Material.VEIN);
167:     }

### worldgen/CitadelArchitecture.java:165
163:         // Interior approach stairs meet the nave floor at y=8.
164:         for(int i=0;i<5;i++)fill(-10+i,9+i,34+i,10-i,9+i,47,Material.CRIMSON);
165:         fill(-3,14,44,3,16,48,Material.OBSIDIAN);fill(-3,17,47,3,26,48,Material.OBSIDIAN);
166:         spire(0,25,48,3,12);fill(0,18,46,0,23,46,Material.VEIN);
167:     }
168:     private void spire(int x,int y,int z,int r,int h) {

### worldgen/CitadelArchitecture.java:166
164:         for(int i=0;i<5;i++)fill(-10+i,9+i,34+i,10-i,9+i,47,Material.CRIMSON);
165:         fill(-3,14,44,3,16,48,Material.OBSIDIAN);fill(-3,17,47,3,26,48,Material.OBSIDIAN);
166:         spire(0,25,48,3,12);fill(0,18,46,0,23,46,Material.VEIN);
167:     }
168:     private void spire(int x,int y,int z,int r,int h) {
169:         if(!touches(x,z,r))return;

### worldgen/CitadelArchitecture.java:170
168:     private void spire(int x,int y,int z,int r,int h) {
169:         if(!touches(x,z,r))return;
170:         for(int k=0;k<h;k++){int s=r*(h-k)/h;fill(x-s,y+k,z-s,x+s,y+k,z+s,Material.OBSIDIAN);}
171:     }
172:     private void arch(int x,int y,int z,int r,int h,int depth) {
173:         for(int dx=-r;dx<=r;dx++) {

### worldgen/CitadelArchitecture.java:175
173:         for(int dx=-r;dx<=r;dx++) {
174:             int top=h-Math.abs(dx)*h/(2*r);
175:             fill(x+dx,y,z,x+dx,y+top,z+depth,Material.AIR);
176:             fill(x+dx,y+top+1,z,x+dx,y+top+2,z+depth,Material.CRIMSON);
177:         }
178:     }

### worldgen/CitadelArchitecture.java:176
174:             int top=h-Math.abs(dx)*h/(2*r);
175:             fill(x+dx,y,z,x+dx,y+top,z+depth,Material.AIR);
176:             fill(x+dx,y+top+1,z,x+dx,y+top+2,z+depth,Material.CRIMSON);
177:         }
178:     }
179:     private void ring(int x,int y,int z,int r) {

### worldgen/CitadelArchitecture.java:183
181:             int d=dx*dx+dz*dz;
182:             if(d<=(r+1)*(r+1)&&d>=(r-1)*(r-1)&&!(dx>r/2&&dz>0))
183:                 fill(x+dx,y,z+dz,x+dx,y+1,z+dz,(dx+dz)%5==0?Material.VEIN:Material.CRIMSON);
184:         }
185:     }
186: }

## Entity assets

- resources/assets/riftlord/textures/entity/abyssal_rift.png (8853 bytes)
- resources/assets/riftlord/textures/entity/devourer.png (15695 bytes)
- resources/assets/riftlord/textures/entity/devourer_glow.png (792 bytes)
- resources/assets/riftlord/textures/entity/fallen_blade.png (5835 bytes)
- resources/assets/riftlord/textures/entity/fallen_blade_glow.png (299 bytes)
- resources/assets/riftlord/textures/entity/herald/armor.png (65265 bytes)
- resources/assets/riftlord/textures/entity/herald/emissive.png (14397 bytes)
- resources/assets/riftlord/textures/entity/rift_echo.png (888 bytes)
- resources/assets/riftlord/textures/entity/rift_executioner.png (12330 bytes)
- resources/assets/riftlord/textures/entity/rift_executioner_glow.png (504 bytes)
- resources/assets/riftlord/textures/entity/rift_mage.png (5911 bytes)
- resources/assets/riftlord/textures/entity/rift_mage_glow.png (335 bytes)
- resources/assets/riftlord/textures/entity/rift_sentinel.png (7746 bytes)
- resources/assets/riftlord/textures/entity/rift_sentinel_glow.png (389 bytes)
- resources/assets/riftlord/textures/entity/rift_stalker.png (6431 bytes)
- resources/assets/riftlord/textures/entity/rift_stalker_glow.png (839 bytes)
- resources/assets/riftlord/textures/entity/rift_wolf.png (6993 bytes)
- resources/assets/riftlord/textures/entity/rift_wolf_jump_rune.png (4267 bytes)
- resources/assets/riftlord/textures/entity/rift_wolf_rift.png (8933 bytes)

## Citadel / worldgen source: CitadelArchitecture.java

### java/com/example/riftlord/worldgen/CitadelArchitecture.java (9606 bytes)

package com.example.riftlord.worldgen;

/** Pure, deterministic geometry. No Minecraft state, RNG, entities or chunk access. */
public final class CitadelArchitecture {
    public static final int HALF_X=94, FRONT=134, BACK=94, DEPTH=62, HEIGHT=156;
    public enum Material { AIR, ROCK, BRICK, TILE, OBSIDIAN, CRIMSON, VEIN, GLASS }
    public interface Sink { void set(int x,int y,int z,Material material); }
    private final Sink sink;
    private final int ax,ay,az,bx,by,bz;
    public CitadelArchitecture(Sink sink,int ax,int ay,int az,int bx,int by,int bz) {
        this.sink=sink;this.ax=ax;this.ay=ay;this.az=az;this.bx=bx;this.by=by;this.bz=bz;
    }
    private void block(int x,int y,int z,Material m) {
        if(x>=ax&&x<=bx&&y>=ay&&y<=by&&z>=az&&z<=bz)sink.set(x,y,z,m);
    }
    private void fill(int x,int y,int z,int ex,int ey,int ez,Material m) {
        for(int i=Math.max(x,ax);i<=Math.min(ex,bx);i++)
            for(int k=Math.max(z,az);k<=Math.min(ez,bz);k++)
                for(int j=Math.max(y,ay);j<=Math.min(ey,by);j++)sink.set(i,j,k,m);
    }
    private boolean touches(int x,int z,int r) {return x+r>=ax&&x-r<=bx&&z+r>=az&&z-r<=bz;}
    public void generate() {
        island();
        // Terraces follow the island instead of a rectangular floating floor.
        for(int x=Math.max(-74,ax);x<=Math.min(74,bx);x++)for(int z=Math.max(-55,az);z<=Math.min(78,bz);z++) {
            if(x*x/5476.0+(z-12.0)*(z-12.0)/4356.0<1)fill(x,0,z,x,1,z,Material.TILE);
        }
        fill(-42,2,-33,42,3,61,Material.BRICK);
        for(int n=0;n<6;n++)fill(-13,2+n,-55+n*2,13,2+n,-44+n*2,Material.TILE);
        // Main cathedral and asymmetrical wing chapels.
        hall(0,7,23,24,39,32);
        hall(-43,4,19,12,24,24);hall(43,4,29,12,29,25);
        for(int side:new int[]{-1,1}) {
            int l=side<0?-34:24,r=side<0?-24:34;
            fill(l,7,10,r,7,18,Material.TILE);
            for(int z=10;z<=18;z+=8)fill(l,18,z,r,19,z,Material.OBSIDIAN);
            // Doorways connecting side wings and nave, cut after wall decoration.
            fill(l-2,8,11,r+2,14,16,Material.AIR);
        }
        tower(0,64,14,101,0);
        tower(-62,-24,11,65,1);tower(62,-15,12,79,2);
        tower(-63,51,10,87,3);tower(59,63,11,70,4);
        tower(-32,68,8,58,5);tower(32,71,7,73,6);
        wall(-62,-24,-63,51,16);wall(62,-15,59,63,20);
        wall(-63,51,-32,68,18);wall(32,71,59,63,22);
        fill(-25,2,-49,25,30,-43,Material.BRICK);
        arch(0,3,-50,10,25,8);
        tower(-23,-46,7,44,7);tower(23,-46,7,50,8);
        bridge();throne();
        // Floating crimson tear is separate from the tower roof, framed by broken rings.
        for(int y=107;y<=144;y++) {
            int r=Math.max(1,(int)(5*Math.sin(Math.PI*(y-106)/39.0)));
            fill(-r,y,63,r,y,65,Material.GLASS);block(0,y,64,Material.VEIN);
        }
        ring(0,123,64,25);ring(0,141,64,18);
        for(int i=0;i<9;i++) {
            double a=i*2.399963;int x=(int)(83*Math.cos(a)),z=(int)(79*Math.sin(a));
            if(z<-55&&Math.abs(x)<20)continue;
            fill(x-5,-8,z-5,x+5,-6,z+5,Material.ROCK);
            // Inverted shards taper downwards, detached from terrain.
            for(int y=-28;y<-8;y++){int r=(y+29)/4;fill(x-r,y,z-r,x+r,y,z+r,Material.OBSIDIAN);}
            fill(x-2,-5,z-2,x+2,5+i%4*3,z+2,Material.BRICK);
            fill(x,-5,z,x,3,z,Material.VEIN);
        }
    }
    private void island() {
        for(int x=Math.max(-79,ax);x<=Math.min(79,bx);x++)for(int z=Math.max(-65,az);z<=Math.min(85,bz);z++) {
            double d=x*x/6241.0+(z-10.0)*(z-10.0)/5625.0;
            double wave=.045*Math.sin(x*.31)+.035*Math.cos(z*.27)+.025*Math.sin((x+z)*.19);
            if(d>1+wave)continue;
            int bottom=-(int)(9+49*Math.pow(Math.max(0,1-d),.68));
            for(int y=Math.max(bottom,ay);y<=Math.min(0,by);y++) {
                boolean vein=Math.abs(Math.sin(x*.12+z*.16+y*.10)+.38*Math.sin(z*.39-y*.22))<.055;
                block(x,y,z,vein?Material.VEIN:((x+y+z)%13==0?Material.OBSIDIAN:Material.ROCK));
            }
        }
    }
    private void hall(int x,int y,int z,int rx,int h,int rz) {
        if(x+rx+9<ax||x-rx-9>bx||z+rz+2<az||z-rz-2>bz)return;
        // Clear only the planned indoor volume: no landscape-wide air box.
        fill(x-rx+2,y+2,z-rz+2,x+rx-2,y+h,z+rz-2,Material.AIR);
        fill(x-rx,y,z-rz,x+rx,y+1,z+rz,Material.TILE);
        fill(x-rx,y+2,z-rz,x-rx+2,y+h,z+rz,Material.BRICK);
        fill(x+rx-2,y+2,z-rz,x+rx,y+h,z+rz,Material.BRICK);
        fill(x-rx,y+2,z-rz,x+rx,y+h,z-rz+2,Material.BRICK);
        fill(x-rx,y+2,z+rz-2,x+rx,y+h,z+rz,Material.BRICK);
        arch(x,y+2,z-rz-1,Math.min(9,rx-4),h-5,5);
        for(int dx=-rx;dx<=rx;dx++) {
            int roof=y+h+(rx-Math.abs(dx))*2/3;
            fill(x+dx,roof,z-rz,x+dx,roof+1,z+rz,Material.OBSIDIAN);
        }
        for(int dz=-rz+7;dz<rz;dz+=10) {
            for(int side:new int[]{-1,1}) {
                int sx=x+side*rx,col=x+side*(rx-6);
                fill(sx-1,y+7,z+dz-2,sx+1,y+h-5,z+dz+2,Material.GLASS);
                fill(sx+side*2-1,y,z+dz-2,sx+side*2+1,y+h+3,z+dz+2,Material.OBSIDIAN);
                spire(sx+side*2,y+h+3,z+dz,2,12);
                fill(col-1,y+2,z+dz-1,col+1,y+h-1,z+dz+1,Material.OBSIDIAN);
                fill(col,y+5,z+dz-2,col,y+9,z+dz-2,Material.VEIN);
                for(int k=0;k<8;k++)fill(sx+side*k,y+h-k,z+dz,sx+side*k,y+h-k+2,z+dz,Material.BRICK);
            }
            for(int dx=-rx+3;dx<=rx-3;dx++) {
                int roof=y+h-2+(rx-Math.abs(dx))/3;
                fill(x+dx,roof,z+dz,x+dx,roof+1,z+dz,Material.CRIMSON);
            }
        }
        for(int floor:new int[]{12,24})if(floor<h-5)for(int side:new int[]{-1,1}) {
            int l=side<0?x-rx+3:x+rx-6,r=l+3;
            fill(l,y+floor,z-rz+3,r,y+floor,z+rz-3,Material.TILE);
            for(int k=0;k<floor;k++)fill(l,y+2+k,z-rz+4+k,r,y+2+k,z-rz+4+k,Material.TILE);
            int rail=side<0?r:l;
            for(int dz=-rz+3;dz<rz-3;dz+=2)fill(rail,y+floor+1,z+dz,rail,y+floor+2,z+dz,Material.OBSIDIAN);
        }
    }
    private void tower(int x,int z,int r,int h,int variant) {
        if(!touches(x,z,r+4))return;
        for(int y=Math.max(2,ay);y<=Math.min(h,by);y++) {
            int radius=r-(y>h-12?1:0);
            for(int dx=-radius;dx<=radius;dx++)for(int dz=-radius;dz<=radius;dz++) {
                int d=Math.abs(dx)+Math.abs(dz);if(d>radius+radius/2)continue;
                boolean shell=Math.abs(dx)>=radius-1||Math.abs(dz)>=radius-1||d>=radius+radius/2-1;
                Material m=Material.AIR;
                if(shell||y==2||y%17==0)m=y%17<2?Material.OBSIDIAN:Material.BRICK;
                if(shell&&(dx==0||dz==0)&&y%17>4&&y%17<13)m=y%6==0?Material.VEIN:Material.GLASS;
                block(x+dx,y,z+dz,m);
            }
        }
        for(int a:new int[]{-1,1})for(int b:new int[]{-1,1})spire(x+a*(r-2),h-2,z+b*(r-2),3,18+variant%3*3);
        spire(x,h,z,r-1,27+variant%4*3);arch(x,3,z-r-1,3,11,4);
        // Continuous 2-wide perimeter stairs; carve headroom through floor slabs.
        int edge=2*(r-4);
        for(int y=3;y<h-2;y++) {
            int t=(y-3)%(4*edge),k=t%edge-(r-4),s=t/edge;
            int dx=s==0?k:s==1?r-4:s==2?-k:-(r-4);
            int dz=s==0?-(r-4):s==1?k:s==2?r-4:-k;
            fill(x+dx,y+1,z+dz,x+dx+1,y+3,z+dz+1,Material.AIR);
            fill(x+dx,y,z+dz,x+dx+1,y,z+dz+1,Material.TILE);
        }
    }
    private void wall(int x,int z,int ex,int ez,int h) {
        int n=Math.max(Math.abs(ex-x),Math.abs(ez-z));
        for(int i=0;i<=n;i++) {
            int a=x+(ex-x)*i/n,b=z+(ez-z)*i/n;
            fill(a-2,2,b-2,a+2,h,b+2,Material.BRICK);
            fill(a-3,h+1,b-3,a+3,h+1,b+3,Material.TILE);
            if(i%6<3)for(int side:new int[]{-1,1})fill(a+side*3,h+2,b-1,a+side*3,h+3,b+1,Material.OBSIDIAN);
        }
    }
    private void bridge() {
        fill(-8,0,-132,8,1,-55,Material.BRICK);
        fill(-1,1,-132,1,1,-55,Material.CRIMSON);
        for(int z=-132;z<=-55;z++) {
            fill(-8,2,z,-8,3,z,Material.OBSIDIAN);fill(8,2,z,8,3,z,Material.OBSIDIAN);
            if(z%5==0)block(0,1,z,Material.VEIN);
        }
        for(int z=-126;z<=-60;z+=15) {
            spire(-9,2,z,2,12);spire(9,2,z,2,12);
            fill(-6,-3,z-2,6,-1,z+2,Material.OBSIDIAN);
            for(int y=-15;y<-4;y++){int r=(y+16)/3;fill(-r,y,z-r,r,y,z+r,Material.ROCK);}
        }
    }
    private void throne() {
        // Interior approach stairs meet the nave floor at y=8.
        for(int i=0;i<5;i++)fill(-10+i,9+i,34+i,10-i,9+i,47,Material.CRIMSON);
        fill(-3,14,44,3,16,48,Material.OBSIDIAN);fill(-3,17,47,3,26,48,Material.OBSIDIAN);
        spire(0,25,48,3,12);fill(0,18,46,0,23,46,Material.VEIN);
    }
    private void spire(int x,int y,int z,int r,int h) {
        if(!touches(x,z,r))return;
        for(int k=0;k<h;k++){int s=r*(h-k)/h;fill(x-s,y+k,z-s,x+s,y+k,z+s,Material.OBSIDIAN);}
    }
    private void arch(int x,int y,int z,int r,int h,int depth) {
        for(int dx=-r;dx<=r;dx++) {
            int top=h-Math.abs(dx)*h/(2*r);
            fill(x+dx,y,z,x+dx,y+top,z+depth,Material.AIR);
            fill(x+dx,y+top+1,z,x+dx,y+top+2,z+depth,Material.CRIMSON);
        }
    }
    private void ring(int x,int y,int z,int r) {
        for(int dx=-r;dx<=r;dx++)for(int dz=-r;dz<=r;dz++) {
            int d=dx*dx+dz*dz;
            if(d<=(r+1)*(r+1)&&d>=(r-1)*(r-1)&&!(dx>r/2&&dz>0))
                fill(x+dx,y,z+dz,x+dx,y+1,z+dz,(dx+dz)%5==0?Material.VEIN:Material.CRIMSON);
        }
    }
}

## Citadel / worldgen source: GrandCitadelPiece.java

### java/com/example/riftlord/worldgen/GrandCitadelPiece.java (3210 bytes)

package com.example.riftlord.worldgen;

import com.example.riftlord.RiftWorldgen;
import net.minecraft.core.BlockPos;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.util.RandomSource;
import net.minecraft.world.level.ChunkPos;
import net.minecraft.world.level.StructureManager;
import net.minecraft.world.level.WorldGenLevel;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.chunk.ChunkGenerator;
import net.minecraft.world.level.levelgen.structure.BoundingBox;
import net.minecraft.world.level.levelgen.structure.StructurePiece;
import net.minecraft.world.level.levelgen.structure.pieces.StructurePieceSerializationContext;

/** New piece ID preserves the exact bounds and algorithm of already saved legacy pieces. */
public final class GrandCitadelPiece extends StructurePiece {
    public GrandCitadelPiece(BlockPos min) {
        super(RiftWorldgen.RIFT_CITADEL_GRAND.get(), 0, new BoundingBox(
                min.getX(), min.getY(), min.getZ(),
                min.getX() + CitadelArchitecture.HALF_X * 2,
                min.getY() + CitadelArchitecture.DEPTH + CitadelArchitecture.HEIGHT,
                min.getZ() + CitadelArchitecture.FRONT + CitadelArchitecture.BACK));
    }
    public GrandCitadelPiece(StructurePieceSerializationContext context, CompoundTag tag) {
        super(RiftWorldgen.RIFT_CITADEL_GRAND.get(),tag);
    }
    @Override protected void addAdditionalSaveData(StructurePieceSerializationContext context, CompoundTag tag) {
        tag.putInt("ArchitectureVersion",2);
    }
    @Override public void postProcess(WorldGenLevel level,StructureManager manager,ChunkGenerator generator,
            RandomSource random,BoundingBox box,ChunkPos chunk,BlockPos pivot) {
        int x0=Math.max(box.minX(),Math.max(boundingBox.minX(),chunk.getMinBlockX()));
        int x1=Math.min(box.maxX(),Math.min(boundingBox.maxX(),chunk.getMaxBlockX()));
        int z0=Math.max(box.minZ(),Math.max(boundingBox.minZ(),chunk.getMinBlockZ()));
        int z1=Math.min(box.maxZ(),Math.min(boundingBox.maxZ(),chunk.getMaxBlockZ()));
        int y0=Math.max(box.minY(),Math.max(boundingBox.minY(),level.getMinBuildHeight()));
        int y1=Math.min(box.maxY(),Math.min(boundingBox.maxY(),level.getMaxBuildHeight()-1));
        if(x0>x1||y0>y1||z0>z1)return;
        int cx=boundingBox.minX()+CitadelArchitecture.HALF_X,cy=boundingBox.minY()+CitadelArchitecture.DEPTH,cz=boundingBox.minZ()+CitadelArchitecture.FRONT;
        BlockState[] palette={Blocks.CAVE_AIR.defaultBlockState(),Blocks.DEEPSLATE.defaultBlockState(),
                Blocks.POLISHED_BLACKSTONE_BRICKS.defaultBlockState(),Blocks.DEEPSLATE_TILES.defaultBlockState(),
                Blocks.OBSIDIAN.defaultBlockState(),Blocks.RED_NETHER_BRICKS.defaultBlockState(),
                RiftWorldgen.CITADEL_VEIN.get().defaultBlockState(),Blocks.RED_STAINED_GLASS.defaultBlockState()};
        BlockPos.MutableBlockPos pos=new BlockPos.MutableBlockPos();
        new CitadelArchitecture((x,y,z,m)->level.setBlock(pos.set(cx+x,cy+y,cz+z),palette[m.ordinal()],2),
                x0-cx,y0-cy,z0-cz,x1-cx,y1-cy,z1-cz).generate();
    }
}

## Citadel / worldgen source: RiftCitadelStructure.java

### java/com/example/riftlord/worldgen/RiftCitadelStructure.java (2462 bytes)

package com.example.riftlord.worldgen;

import com.mojang.serialization.MapCodec;
import net.minecraft.core.BlockPos;
import net.minecraft.world.level.ChunkPos;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.level.levelgen.structure.Structure;
import net.minecraft.world.level.levelgen.structure.StructureType;

import java.util.Optional;

/**
 * Тип структуры riftlord:rift_citadel.
 * Ищет точку генерации в небе (y >= 110, гарантированно выше рельефа) и добавляет один кусок-цитадель.
 */
public class RiftCitadelStructure extends Structure {
    private static final int MIN_SPAWN_DISTANCE_CHUNKS = 24;


    public static final MapCodec<RiftCitadelStructure> CODEC = simpleCodec(RiftCitadelStructure::new);
    public static final StructureType<RiftCitadelStructure> TYPE = () -> CODEC;

    public RiftCitadelStructure(StructureSettings settings) {
        super(settings);
    }

    @Override
    protected Optional<GenerationStub> findGenerationPoint(GenerationContext context) {
        ChunkPos cp = context.chunkPos();
        long chunkX = Math.floorDiv(cp.getMiddleBlockX(), 16);
        long chunkZ = Math.floorDiv(cp.getMiddleBlockZ(), 16);
        long safeRadius = MIN_SPAWN_DISTANCE_CHUNKS;
        if (chunkX * chunkX + chunkZ * chunkZ < safeRadius * safeRadius) {
            return Optional.empty();
        }
        int x = cp.getMiddleBlockX();
        int z = cp.getMiddleBlockZ();

        int surface = context.chunkGenerator().getFirstFreeHeight(
                x, z, Heightmap.Types.WORLD_SURFACE_WG,
                context.heightAccessor(), context.randomState());

        // висим в небе: минимум 32 блока над рельефом, но не ниже 110
        int wanted = Math.max(surface + 32, 110 + context.random().nextInt(40));
        int maxY = context.heightAccessor().getMaxBuildHeight() - CitadelArchitecture.HEIGHT - 4;
        int baseY = Math.min(wanted, maxY);

        BlockPos origin = new BlockPos(
                x - CitadelArchitecture.HALF_X,
                baseY - CitadelArchitecture.DEPTH,
                z - CitadelArchitecture.FRONT);

        return Optional.of(new GenerationStub(origin,
                builder -> builder.addPiece(new GrandCitadelPiece(origin))));
    }

    @Override
    public StructureType<?> type() {
        return TYPE;
    }
}

## Citadel / worldgen source: RiftCitadelPiece.java

### java/com/example/riftlord/worldgen/RiftCitadelPiece.java (41561 bytes)

package com.example.riftlord.worldgen;

import com.example.riftlord.RiftlordDiagnostics;

import com.example.riftlord.RiftWorldgen;

import net.minecraft.Util;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.util.RandomSource;
import net.minecraft.world.level.ChunkPos;
import net.minecraft.world.level.StructureManager;
import net.minecraft.world.level.WorldGenLevel;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.CrossCollisionBlock;
import net.minecraft.world.level.block.RedstoneLampBlock;
import net.minecraft.world.level.block.StairBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.chunk.ChunkGenerator;
import net.minecraft.world.level.levelgen.structure.BoundingBox;
import net.minecraft.world.level.levelgen.structure.StructurePiece;
import net.minecraft.world.level.levelgen.structure.pieces.StructurePieceSerializationContext;

/**
 * Riftkeep (Цитадель Раскола) — обломок крепости из другого измерения.
 * Всё строится процедурно кодом: ни .nbt-шаблонов, ни лута, ни мобов.
 *
 * Локальные координаты: (0, 0, 0) — центр острова на уровне пола двора.
 * +Z — к тронному залу, -Z — к обрывающемуся мосту, -Y — вниз (нижние залы / пустота).
 */
public class RiftCitadelPiece extends StructurePiece {

    // ------------------------------------------------------------------ границы
    public static final int HALF_X = 38;
    public static final int FRONT = 56;    // выступ по -Z (мост)
    public static final int BACK = 40;     // выступ по +Z
    public static final int DEPTH = 40;    // вниз по -Y (низ острова + сталактиты)
    public static final int HEIGHT = 62;   // вверх по +Y (шпили)
    public static final int SIZE_X = HALF_X * 2 + 1;
    public static final int SIZE_Y = DEPTH + HEIGHT + 1;
    public static final int SIZE_Z = FRONT + BACK + 1;

    // ------------------------------------------------------------------- палитра
    private static final BlockState AIR = Blocks.CAVE_AIR.defaultBlockState();

    private static final BlockState DEEPSLATE = Blocks.DEEPSLATE.defaultBlockState();
    private static final BlockState COBBLED_DEEP = Blocks.COBBLED_DEEPSLATE.defaultBlockState();
    private static final BlockState TUFF = Blocks.TUFF.defaultBlockState();
    private static final BlockState BLACKSTONE = Blocks.BLACKSTONE.defaultBlockState();
    private static final BlockState DEEP_BRICK = Blocks.DEEPSLATE_BRICKS.defaultBlockState();
    private static final BlockState DEEP_BRICK_CRACKED = Blocks.CRACKED_DEEPSLATE_BRICKS.defaultBlockState();
    private static final BlockState DEEP_TILE = Blocks.DEEPSLATE_TILES.defaultBlockState();
    private static final BlockState DEEP_TILE_CRACKED = Blocks.CRACKED_DEEPSLATE_TILES.defaultBlockState();
    private static final BlockState POLISHED_DEEP = Blocks.POLISHED_DEEPSLATE.defaultBlockState();
    private static final BlockState POLISHED_BLACK = Blocks.POLISHED_BLACKSTONE_BRICKS.defaultBlockState();
    private static final BlockState POLISHED_BLACK_CRACKED = Blocks.CRACKED_POLISHED_BLACKSTONE_BRICKS.defaultBlockState();
    private static final BlockState OBSIDIAN = Blocks.OBSIDIAN.defaultBlockState();
    private static final BlockState CRYING_OBSIDIAN = Blocks.CRYING_OBSIDIAN.defaultBlockState();
    private static final BlockState AMETHYST = Blocks.AMETHYST_BLOCK.defaultBlockState();
    private static final BlockState PURPLE_GLASS = Blocks.PURPLE_STAINED_GLASS.defaultBlockState();
    private static final BlockState RED_GLASS = Blocks.RED_STAINED_GLASS.defaultBlockState();
    private static final BlockState REDSTONE_BLOCK = Blocks.REDSTONE_BLOCK.defaultBlockState();
    private static final BlockState MAGMA = Blocks.MAGMA_BLOCK.defaultBlockState();
    private static final BlockState LAMP = Blocks.REDSTONE_LAMP.defaultBlockState().setValue(RedstoneLampBlock.LIT, true);
    private static final BlockState BARS = Blocks.IRON_BARS.defaultBlockState()
            .setValue(CrossCollisionBlock.NORTH, true)
            .setValue(CrossCollisionBlock.EAST, true)
            .setValue(CrossCollisionBlock.SOUTH, true)
            .setValue(CrossCollisionBlock.WEST, true);

    private static final BlockState[] TOP_INNER = {POLISHED_DEEP, DEEP_TILE, DEEP_TILE_CRACKED, DEEP_BRICK, BLACKSTONE};
    private static final BlockState[] TOP_RIM = {DEEPSLATE, COBBLED_DEEP, DEEP_BRICK_CRACKED, TUFF};
    private static final BlockState[] ROCK = {DEEPSLATE, DEEPSLATE, DEEPSLATE, COBBLED_DEEP, TUFF, BLACKSTONE};
    private static final BlockState[] CRACK = {REDSTONE_BLOCK, RED_GLASS, RED_GLASS, MAGMA, REDSTONE_BLOCK};
    private static final BlockState[] DECK = {DEEP_BRICK, DEEP_BRICK, DEEP_BRICK_CRACKED, DEEP_TILE, POLISHED_BLACK_CRACKED};
    private static final BlockState[] WALL = {POLISHED_BLACK, POLISHED_BLACK, DEEP_BRICK, DEEP_BRICK_CRACKED,
            BLACKSTONE, POLISHED_BLACK_CRACKED, OBSIDIAN};
    private static final BlockState[] RAIL = {POLISHED_BLACK, POLISHED_BLACK, POLISHED_BLACK_CRACKED, DEEP_BRICK};

    private final long seed;

    // ------------------------------------------------------------------ конструкторы

    public RiftCitadelPiece(BlockPos minCorner) {
        this(minCorner, seedFor(minCorner));
    }

    private RiftCitadelPiece(BlockPos minCorner, long seed) {
        super(RiftWorldgen.RIFT_CITADEL_PIECE.get(), 0, new BoundingBox(
                minCorner.getX(), minCorner.getY(), minCorner.getZ(),
                minCorner.getX() + SIZE_X - 1,
                minCorner.getY() + SIZE_Y - 1,
                minCorner.getZ() + SIZE_Z - 1));
        this.seed = seed;
    }

    public RiftCitadelPiece(StructurePieceSerializationContext context, CompoundTag tag) {
        super(RiftWorldgen.RIFT_CITADEL_PIECE.get(), tag);
        this.seed = tag.getLong("Seed");
    }

    private static long seedFor(BlockPos p) {
        long h = p.asLong() * 0x9E3779B97F4A7C15L + 0x2545F4914F6CDD1DL;
        return h ^ (h >>> 29);
    }

    @Override
    protected void addAdditionalSaveData(StructurePieceSerializationContext context, CompoundTag tag) {
        tag.putLong("Seed", this.seed);
    }

    // ------------------------------------------------------------------- генерация

    @Override
    public void postProcess(WorldGenLevel level, StructureManager structureManager, ChunkGenerator generator,
                            RandomSource random, BoundingBox box, ChunkPos chunkPos, BlockPos pivot) {
        String riftlordDiagDetail = "chunkBox=" + box + " pieceBox=" + this.boundingBox;
        long riftlordDiagStarted = RiftlordDiagnostics.begin("CITADEL_POST_PROCESS", riftlordDiagDetail);
        try {
        // Never let one structure-piece pass scan/write the complete citadel.
        // Clip the caller's region to the actual chunk being generated and to
        // this piece's own bounds. The chunk position is authoritative here.
        int minX = Math.max(Math.max(box.minX(), this.boundingBox.minX()), chunkPos.getMinBlockX());
        int maxX = Math.min(Math.min(box.maxX(), this.boundingBox.maxX()), chunkPos.getMaxBlockX());
        int minY = Math.max(box.minY(), this.boundingBox.minY());
        int maxY = Math.min(box.maxY(), this.boundingBox.maxY());
        int minZ = Math.max(Math.max(box.minZ(), this.boundingBox.minZ()), chunkPos.getMinBlockZ());
        int maxZ = Math.min(Math.min(box.maxZ(), this.boundingBox.maxZ()), chunkPos.getMaxBlockZ());
        if (minX > maxX || minY > maxY || minZ > maxZ) return;
        BoundingBox slice = new BoundingBox(minX, minY, minZ, maxX, maxY, maxZ);

        int cx = this.boundingBox.minX() + HALF_X;
        int baseY = this.boundingBox.minY() + DEPTH;
        int cz = this.boundingBox.minZ() + FRONT;

        // Each feature gets an independent deterministic random stream. This keeps
        // vertical chunk slices consistent when features outside that slice are skipped.
        if (cTouches(slice, cx, baseY, cz, -36, 36, -30, 30)
                && slice.maxY() >= baseY - 30 && slice.minY() <= baseY) {
            island(context(level, slice, cx, baseY, cz, 0x11L));
        }
        if (cTouches(slice, cx, baseY, cz, -32, 32, -28, 28)
                && slice.maxY() >= baseY - 1 && slice.minY() <= baseY) {
            cracks(context(level, slice, cx, baseY, cz, 0x22L));
        }
        if (cTouches(slice, cx, baseY, cz, -33, 33, -29, 29)
                && slice.maxY() >= baseY - 40 && slice.minY() <= baseY - 1) {
            stalactites(context(level, slice, cx, baseY, cz, 0x33L));
        }
        if (cTouches(slice, cx, baseY, cz, -38, 38, -34, 34)
                && slice.maxY() >= baseY - 19 && slice.minY() <= baseY + 22) {
            debris(context(level, slice, cx, baseY, cz, 0x44L));
        }
        if (cTouches(slice, cx, baseY, cz, -15, 15, -16, 9)
                && slice.maxY() >= baseY - 11 && slice.minY() <= baseY - 2) {
            prison(context(level, slice, cx, baseY, cz, 0x55L));
        }
        if (cTouches(slice, cx, baseY, cz, -4, 4, -8, 6)
                && slice.maxY() >= baseY - 10 && slice.minY() <= baseY + 1) {
            stairwell(context(level, slice, cx, baseY, cz, 0x66L));
        }
        if (cTouches(slice, cx, baseY, cz, -9, 9, -57, -22)
                && slice.maxY() >= baseY - 1 && slice.minY() <= baseY + 4) {
            bridge(context(level, slice, cx, baseY, cz, 0x77L));
            entryPlatform(context(level, slice, cx, baseY, cz, 0x88L));
        }
        if (cTouches(slice, cx, baseY, cz, -14, 14, -23, -17)
                && slice.maxY() >= baseY && slice.minY() <= baseY + 13) {
            gatehouse(context(level, slice, cx, baseY, cz, 0x99L));
        }
        if (cTouches(slice, cx, baseY, cz, -23, 23, -23, -9)
                && slice.maxY() >= baseY && slice.minY() <= baseY + 52) {
            tower(context(level, slice, cx, baseY, cz, 0xA1L), -16, -16, 5, 34, false);
            tower(context(level, slice, cx, baseY, cz, 0xA2L), 16, -16, 5, 34, true);
        }
        if (cTouches(slice, cx, baseY, cz, -16, 16, -19, 13)
                && slice.maxY() >= baseY && slice.minY() <= baseY + 11) {
            courtyard(context(level, slice, cx, baseY, cz, 0xB1L));
        }
        if (cTouches(slice, cx, baseY, cz, -5, 5, -11, 3)
                && slice.maxY() >= baseY + 1 && slice.minY() <= baseY + 18) {
            obelisk(context(level, slice, cx, baseY, cz, 0xC1L));
        }
        if (cTouches(slice, cx, baseY, cz - 6, -17, 17, 6, 35)
                && slice.maxY() >= baseY && slice.minY() <= baseY + 60) {
            // The keep floor now sits fully on the island; the floating bridge remains unchanged.
            keep(context(level, slice, cx, baseY, cz - 6, 0xD1L));
        }
    
        } catch (RuntimeException | Error failure) {
            RiftlordDiagnostics.failure("CITADEL_POST_PROCESS", riftlordDiagDetail, failure);
            throw failure;
        } finally {
            RiftlordDiagnostics.finish("CITADEL_POST_PROCESS", riftlordDiagDetail, riftlordDiagStarted);
        }
    }
    private Ctx context(WorldGenLevel level, BoundingBox box, int cx, int baseY, int cz, long salt) {
        return new Ctx(level, box, RandomSource.create(this.seed ^ salt), cx, baseY, cz);
    }

    private static boolean cTouches(BoundingBox box, int cx, int baseY, int cz,
                                    int minX, int maxX, int minZ, int maxZ) {
        int lx0 = box.minX() - cx;
        int lx1 = box.maxX() - cx;
        int lz0 = box.minZ() - cz;
        int lz1 = box.maxZ() - cz;
        return maxX >= lx0 && minX <= lx1 && maxZ >= lz0 && minZ <= lz1;
    }

    // =============================================================== остров

    private static final double RX = 31.0;
    private static final double RZ = 27.0;

    private static double islandDist(int x, int z) {
        double ang = Math.atan2(z, x);
        double wobble = 1.0 + 0.09 * Math.sin(ang * 3.0 + 1.3) + 0.05 * Math.sin(ang * 7.0 + 0.4);
        return Math.sqrt((x * x) / (RX * RX) + (z * z) / (RZ * RZ)) / wobble;
    }

    private static int columnDepth(int x, int z) {
        double d = islandDist(x, z);
        if (d >= 1.0) return 0;
        double t = 1.0 - d;
        double n = noise(x * 0.13, z * 0.13);
        int depth = (int) Math.round(30.0 * Math.pow(t, 0.8) * (0.8 + 0.45 * n));
        return Math.max(1, depth);
    }

    private static double noise(double a, double b) {
        double s = Math.sin(a * 12.9898 + b * 78.233) * 43758.5453;
        return s - Math.floor(s);
    }

    private void island(Ctx c) {
        int x0 = Math.max(-36, c.lx0), x1 = Math.min(36, c.lx1);
        int z0 = Math.max(-30, c.lz0), z1 = Math.min(30, c.lz1);
        for (int x = x0; x <= x1; x++) {
            for (int z = z0; z <= z1; z++) {
                int depth = columnDepth(x, z);
                if (depth <= 0) continue;

                double d = islandDist(x, z);
                if (c.containsY(0)) c.put(x, 0, z, Util.getRandom(d > 0.9 ? TOP_RIM : TOP_INNER, c.rng));

                for (int y = Math.min(-1, c.ly1); y >= Math.max(-depth, c.ly0); y--) {
                    c.put(x, y, z, rockBlock(c.rng, y, depth, x, z));
                }

                // светящаяся кромка снизу
                if (c.containsY(-1) && d > 0.86 && c.rng.nextInt(3) == 0) {
                    c.put(x, -1, z, c.rng.nextBoolean() ? RED_GLASS : MAGMA);
                }
            }
        }
    }

    private static BlockState rockBlock(RandomSource rng, int y, int depth, int x, int z) {
        double vein = noise(x * 0.11 + z * 0.05, z * 0.11 - x * 0.05 + 40.0);
        double f = (double) y / (double) depth;
        if (vein > 0.70 && y < -2 && f > 0.15) {
            return rng.nextInt(4) == 0 ? REDSTONE_BLOCK : (rng.nextBoolean() ? RED_GLASS : MAGMA);
        }
        return Util.getRandom(ROCK, rng);
    }

    /** Трещины на поверхности острова: случайные блуждания от центра к краям. */
    private void cracks(Ctx c) {
        for (int i = 0; i < 22; i++) {
            double a = c.rng.nextDouble() * Math.PI * 2.0;
            double px = Math.cos(a) * 3.0;
            double pz = Math.sin(a) * 3.0;
            int len = 10 + c.rng.nextInt(16);
            for (int s = 0; s < len; s++) {
                int ix = (int) Math.round(px);
                int iz = (int) Math.round(pz);
                if (columnDepth(ix, iz) > 0) {
                    c.put(ix, 0, iz, Util.getRandom(CRACK, c.rng));
                    if (c.rng.nextInt(4) == 0) c.put(ix, -1, iz, Util.getRandom(CRACK, c.rng));
                }
                a += (c.rng.nextDouble() - 0.5) * 0.9;
                px += Math.cos(a) * 0.9;
                pz += Math.sin(a) * 0.9;
            }
        }
    }

    /** Сталактиты под островом. */
    private void stalactites(Ctx c) {
        for (int i = 0; i < 170; i++) {
            double a = c.rng.nextDouble() * Math.PI * 2.0;
            double rr = Math.sqrt(c.rng.nextDouble()) * 0.85;
            int x = (int) Math.round(Math.cos(a) * RX * rr);
            int z = (int) Math.round(Math.sin(a) * RZ * rr);
            int depth = columnDepth(x, z);
            if (depth <= 2) continue;

            int len = 2 + c.rng.nextInt(10);
            if (x + 1 < c.lx0 || x - 1 > c.lx1 || z + 1 < c.lz0 || z - 1 > c.lz1) continue;
            int firstK = Math.max(0, -depth - c.ly1);
            int lastK = Math.min(len, -depth - c.ly0);
            RandomSource columnRng = RandomSource.create(this.seed ^ 0x33L
                    ^ ((long) i * 0x9E3779B97F4A7C15L));
            for (int k = firstK; k <= lastK; k++) {
                double rad = 1.4 * (1.0 - (double) k / (len + 1));
                int ir = (int) rad;
                int y = -depth - k;
                for (int dx = -ir; dx <= ir; dx++) {
                    for (int dz = -ir; dz <= ir; dz++) {
                        if (dx * dx + dz * dz > rad * rad) continue;
                        c.put(x + dx, y, z + dz, Util.getRandom(ROCK, columnRng));
                    }
                }
            }
        }
    }

    /** Парящие обломки вокруг острова. */
    private void debris(Ctx c) {
        for (int i = 0; i < 16; i++) {
            double a = c.rng.nextDouble() * Math.PI * 2.0;
            double dist = 1.05 + c.rng.nextDouble() * 0.12;
            int x = (int) Math.round(Math.cos(a) * RX * dist);
            int z = (int) Math.round(Math.sin(a) * RZ * dist);
            int y = -18 + c.rng.nextInt(40);
            int n = 1 + c.rng.nextInt(3);
            for (int k = 0; k < n; k++) {
                int dx = c.rng.nextInt(3) - 1;
                int dy = c.rng.nextInt(3) - 1;
                int dz = c.rng.nextInt(3) - 1;
                BlockState st;
                if (c.rng.nextInt(5) == 0) st = OBSIDIAN;
                else if (c.rng.nextInt(4) == 0) st = AMETHYST;
                else st = Util.getRandom(ROCK, c.rng);
                c.put(x + dx, y + dy, z + dz, st);
            }
        }
    }

    // ==================================================== нижние залы (тюрьма)

    private void prison(Ctx c) {
        if (!c.touches(-15, 15, -16, 9)) return;

        // сплошная «коробка» в толще острова
        for (int x = c.minX(-13); x <= c.maxX(13); x++) {
            for (int z = c.minZ(-14); z <= c.maxZ(7); z++) {
                for (int y = c.minY(-11); y <= c.maxY(-2); y++) {
                    c.put(x, y, z, DEEPSLATE);
                }
            }
        }

        // вырубаем зал: пол на y=-9, потолок на y=-4 (блок), внутри 6 блоков высоты
        for (int x = c.minX(-11); x <= c.maxX(11); x++) {
            for (int z = c.minZ(-12); z <= c.maxZ(5); z++) {
                for (int y = c.minY(-9); y <= c.maxY(-4); y++) {
                    c.put(x, y, z, AIR);
                }
            }
        }

        // пол
        for (int x = c.minX(-11); x <= c.maxX(11); x++) {
            for (int z = c.minZ(-12); z <= c.maxZ(5); z++) {
                c.put(x, -10, z, ((x * 7 + z * 3) % 11 == 0) ? DEEP_TILE_CRACKED : DEEP_TILE);
            }
        }

        // лампы в потолке коридора
        for (int z = -10; z <= 2; z += 6) {
            for (int x = -2; x <= 2; x++) {
                c.put(x, -3, z, (x == 0) ? LAMP : POLISHED_DEEP);
            }
        }

        // решётки-перегородки x = ±5 + стены камер
        for (int side = -1; side <= 1; side += 2) {
            int bx = side * 5;
            for (int z = c.minZ(-12); z <= c.maxZ(5); z++) {
                if (Math.floorMod(z + 12, 4) == 0) {
                    for (int y = c.minY(-9); y <= c.maxY(-4); y++) c.put(bx, y, z, POLISHED_DEEP);
                    for (int x = 5; x <= 11; x++) {
                        for (int y = c.minY(-9); y <= c.maxY(-4); y++) c.put(side * x, y, z, DEEPSLATE);
                    }
                } else {
                    for (int y = c.minY(-9); y <= c.maxY(-5); y++) c.put(bx, y, z, BARS);
                    c.put(bx, -4, z, POLISHED_DEEP);
                }
            }
        }

        // лужи «крови разлома» в камерах (красное стекло над лампой)
        for (int side = -1; side <= 1; side += 2) {
            for (int z = c.minZ(-12); z <= c.maxZ(5); z++) {
                if (Math.floorMod(z + 12, 4) == 0) continue;
                if (c.rng.nextInt(3) != 0) continue;
                int x = side * (6 + c.rng.nextInt(5));
                c.put(x, -10, z, RED_GLASS);
                c.put(x, -11, z, LAMP);
                if (c.rng.nextBoolean()) {
                    c.put(x, -10, z + (c.rng.nextBoolean() ? 1 : -1), RED_GLASS);
                }
            }
        }

        // пара луж в коридоре
        for (int i = 0; i < 6; i++) {
            int x = -3 + c.rng.nextInt(7);
            int z = -11 + c.rng.nextInt(15);
            if (Math.abs(x) <= 1 && z >= -6 && z <= 4) continue; // не мешаем лестнице
            c.put(x, -10, z, RED_GLASS);
            c.put(x, -11, z, LAMP);
        }
    }

    /** Лестница из двора вниз, в тюремный ярус. */
    private void stairwell(Ctx c) {
        if (!c.touches(-3, 3, -7, 5)) return;

        for (int z = -5; z <= 4; z++) {
            int stepY = z - 5;
            for (int x = -1; x <= 1; x++) {
                for (int y = Math.max(stepY + 1, c.ly0); y <= Math.min(0, c.ly1); y++) c.put(x, y, z, AIR);
                if (z < 4) {
                    c.put(x, stepY, z, stair(Direction.SOUTH));
                } else {
                    c.put(x, stepY, z, DEEP_TILE);
                }
            }
        }

        // ограда вокруг проёма
        for (int z = -6; z <= 3; z++) {
            c.put(-2, 1, z, BARS);
            c.put(2, 1, z, BARS);
        }
        for (int x = -2; x <= 2; x++) c.put(x, 1, -6, BARS);
    }

    private static boolean isStairOpening(int x, int z) {
        return Math.abs(x) <= 1 && z >= -5 && z <= 4;
    }

    // =============================================================== мост

    private void bridge(Ctx c) {
        if (!c.touches(-4, 4, -56, -34)) return;

        for (int z = -55; z <= -36; z++) {
            boolean gap = (z >= -47 && z <= -44);
            boolean ragged = (z <= -54);

            for (int x = -3; x <= 3; x++) {
                if (ragged && (Math.abs(x) == 3 || c.rng.nextInt(3) == 0)) continue;

                if (gap) {
                    if (Math.abs(x) >= 2 && c.rng.nextInt(4) != 0) c.put(x, 0, z, Util.getRandom(DECK, c.rng));
                    continue;
                }

                c.put(x, 0, z, Util.getRandom(DECK, c.rng));
                if (z >= -42) c.put(x, -1, z, DEEP_BRICK);
            }

            if (gap) continue;

            for (int sx = -1; sx <= 1; sx += 2) {
                int rx = sx * 3;
                if (c.rng.nextInt(7) != 0) c.put(rx, 1, z, Util.getRandom(RAIL, c.rng));
                if (z % 7 == 0 && c.rng.nextInt(5) != 0) {
                    for (int y = c.minY(1); y <= c.maxY(3); y++) c.put(rx, y, z, POLISHED_BLACK);
                    c.put(rx, 4, z, LAMP);
                }
            }
        }
    }

    // ======================================================== платформа входа

    private void entryPlatform(Ctx c) {
        if (!c.touches(-8, 8, -38, -22)) return;

        for (int x = -6; x <= 6; x++) {
            for (int z = -36; z <= -24; z++) {
                boolean edge = (Math.abs(x) == 6 || z == -36);
                if (edge && c.rng.nextInt(4) == 0) continue;
                c.put(x, 0, z, Util.getRandom(DECK, c.rng));
                if (z <= -28) c.put(x, -1, z, DEEP_BRICK);
            }
        }

        // полуразрушенный парапет
        for (int z = -35; z <= -25; z++) {
            for (int sx = -1; sx <= 1; sx += 2) {
                if (c.rng.nextInt(3) != 0) c.put(sx * 6, 1, z, POLISHED_BLACK_CRACKED);
                if (z % 5 == 0 && c.rng.nextInt(3) != 0) {
                    c.put(sx * 6, 2, z, POLISHED_BLACK);
                    c.put(sx * 6, 3, z, LAMP);
                }
            }
        }
    }

    // ============================================================== ворота

    private void gatehouse(Ctx c) {
        if (!c.touches(-14, 14, -22, -18)) return;

        for (int x = -12; x <= 12; x++) {
            for (int z = -21; z <= -19; z++) {
                for (int y = c.minY(0); y <= c.maxY(12); y++) {
                    if (inGateArch(x, y)) continue;
                    c.put(x, y, z, Util.getRandom(WALL, c.rng));
                }
                if (c.containsY(13) && (x + z) % 2 == 0 && c.rng.nextInt(3) != 0) c.put(x, 13, z, POLISHED_BLACK);
            }
        }
    }

    private static boolean inGateArch(int x, int y) {
        int ax = Math.abs(x);
        if (ax <= 3 && y <= 5) return true;
        if (ax <= 2 && y == 6) return true;
        if (ax <= 1 && y == 7) return true;
        return ax == 0 && y == 8;
    }

    // =============================================================== башни

    private void tower(Ctx c, int tx, int tz, int radius, int height, boolean observatory) {
        if (!c.touches(tx - radius - 1, tx + radius + 1, tz - radius - 1, tz + radius + 1)) return;

        int dxMin = Math.max(-radius, c.lx0 - tx);
        int dxMax = Math.min(radius, c.lx1 - tx);
        int dzMin = Math.max(-radius, c.lz0 - tz);
        int dzMax = Math.min(radius, c.lz1 - tz);

        // оболочка
        for (int y = c.minY(0); y <= c.maxY(height); y++) {
            for (int dx = dxMin; dx <= dxMax; dx++) {
                for (int dz = dzMin; dz <= dzMax; dz++) {
                    double d = Math.sqrt(dx * dx + dz * dz);
                    if (d > radius + 0.3 || d < radius - 1.2) continue;
                    if (isTowerWindow(y, dx, dz)) continue;
                    c.put(tx + dx, y, tz + dz, Util.getRandom(WALL, c.rng));
                }
            }
        }

        // этажи-мини-арены
        for (int fy = Math.max(10, ((Math.max(10, c.ly0) + 9) / 10) * 10); fy < height && fy <= c.ly1; fy += 10) {
            int sx = stairX(tx, radius, fy);
            int sz = stairZ(tz, radius, fy);
            for (int dx = dxMin; dx <= dxMax; dx++) {
                for (int dz = dzMin; dz <= dzMax; dz++) {
                    double d = Math.sqrt(dx * dx + dz * dz);
                    if (d > radius - 1.2) continue;
                    int wx = tx + dx, wz = tz + dz;
                    if (Math.abs(wx - sx) <= 1 && Math.abs(wz - sz) <= 1) continue;
                    c.put(wx, fy, wz, DEEP_TILE);
                }
            }
        }

        // винтовая лестница
        for (int y = c.minY(0); y <= Math.min(height - 1, c.ly1); y++) {
            int sx = stairX(tx, radius, y);
            int sz = stairZ(tz, radius, y);
            c.put(sx, y, sz, stair(tangent(y)));
        }

        // зубцы
        if (c.containsY(height + 1)) {
        for (int dx = dxMin; dx <= dxMax; dx++) {
            for (int dz = dzMin; dz <= dzMax; dz++) {
                double d = Math.sqrt(dx * dx + dz * dz);
                if (d <= radius + 0.3 && d > radius - 1.2 && ((dx + dz) & 1) == 0) {
                    c.put(tx + dx, height + 1, tz + dz, POLISHED_BLACK);
                }
            }
        }

        }

        // шпиль
        spire(c, tx, tz, height + 2, radius - 1, radius + 10);

        // руны на полу Обсерватории
        if (observatory) runeFloor(c, tx, tz, 20, radius - 2);
    }

    private static int stairX(int tx, int radius, int y) {
        return tx + (int) Math.round(Math.cos(y * 0.6) * (radius - 2.0));
    }

    private static int stairZ(int tz, int radius, int y) {
        return tz + (int) Math.round(Math.sin(y * 0.6) * (radius - 2.0));
    }

    private static Direction tangent(int y) {
        double a = y * 0.6;
        double dx = -Math.sin(a);
        double dz = Math.cos(a);
        if (Math.abs(dx) > Math.abs(dz)) return dx > 0 ? Direction.EAST : Direction.WEST;
        return dz > 0 ? Direction.SOUTH : Direction.NORTH;
    }

    private static boolean isTowerWindow(int y, int dx, int dz) {
        int m = y % 8;
        if (m < 4 || m > 5) return false;
        return Math.abs(dx) <= 1 || Math.abs(dz) <= 1;
    }

    private void runeFloor(Ctx c, int tx, int tz, int y, int r) {
        if (!c.containsY(y)) return;
        for (int dx = Math.max(-r, c.lx0 - tx); dx <= Math.min(r, c.lx1 - tx); dx++) {
            for (int dz = Math.max(-r, c.lz0 - tz); dz <= Math.min(r, c.lz1 - tz); dz++) {
                double d = Math.sqrt(dx * dx + dz * dz);
                if (d > r - 0.5 && d <= r + 0.5) {
                    c.put(tx + dx, y, tz + dz, ((dx + dz) & 1) == 0 ? REDSTONE_BLOCK : AMETHYST);
                }
            }
        }
    }

    /** Конус-шпиль. */
    private void spire(Ctx c, int sx, int sz, int baseY, int baseR, int height) {
        for (int i = Math.max(0, c.ly0 - baseY); i < height && i <= c.ly1 - baseY; i++) {
            double r = baseR * (1.0 - (double) i / height);
            if (r < 0.4) break;
            int ir = (int) Math.ceil(r);
            for (int dx = Math.max(-ir, c.lx0 - sx); dx <= Math.min(ir, c.lx1 - sx); dx++) {
                for (int dz = Math.max(-ir, c.lz0 - sz); dz <= Math.min(ir, c.lz1 - sz); dz++) {
                    if (dx * dx + dz * dz > r * r + 0.6) continue;
                    BlockState st;
                    if (i > height * 0.7 && c.rng.nextInt(4) == 0) {
                        st = c.rng.nextBoolean() ? AMETHYST : PURPLE_GLASS;
                    } else if (c.rng.nextInt(9) == 0) {
                        st = CRYING_OBSIDIAN;
                    } else {
                        st = Util.getRandom(WALL, c.rng);
                    }
                    c.put(sx + dx, baseY + i, sz + dz, st);
                }
            }
        }
        if (c.containsY(baseY + height)) c.put(sx, baseY + height, sz, AMETHYST);
        if (c.containsY(baseY + height + 1)) c.put(sx, baseY + height + 1, sz, PURPLE_GLASS);
    }

    // =============================================================== двор

    private void courtyard(Ctx c) {
        if (!c.touches(-14, 14, -17, 11)) return;

        final int ccx = 0, ccz = -3;
        for (int x = c.minX(-14); x <= c.maxX(14); x++) {
            for (int z = c.minZ(-17); z <= c.maxZ(11); z++) {
                double dx = x - ccx;
                double dz = z - ccz;
                double d = Math.sqrt(dx * dx + dz * dz);

                if (d <= 10.0) {
                    if (isStairOpening(x, z)) continue;
                    BlockState st;
                    if (d > 9.0) st = POLISHED_BLACK;
                    else if (d > 5.2 && d < 6.4) st = Util.getRandom(CRACK, c.rng);
                    else st = (((x + z) & 1) == 0) ? DEEP_TILE : POLISHED_DEEP;
                    c.put(x, 0, z, st);
                } else if (d <= 12.4) {
                    if (isCourtyardGate(x, z)) continue;

                    double f = Math.atan2(dz, dx) / (Math.PI / 6.0);
                    f = f - Math.floor(f);

                    if (f < 0.22) {
                        for (int y = c.minY(0); y <= c.maxY(10); y++) c.put(x, y, z, POLISHED_BLACK);
                        if (c.containsY(11)) c.put(x, 11, z, POLISHED_BLACK_CRACKED);
                    } else {
                        double g = (f - 0.22) / 0.78;
                        int h = (int) Math.floor(6.0 + 3.0 * Math.sin(Math.PI * g));
                        for (int y = Math.max(h, c.ly0); y <= Math.min(10, c.ly1); y++) c.put(x, y, z, Util.getRandom(WALL, c.rng));
                        if (Math.abs(g - 0.5) < 0.07) c.put(x, 11, z, LAMP);
                        else if (Math.abs(g - 0.5) < 0.16) c.put(x, 11, z, POLISHED_BLACK);
                    }
                }
            }
        }
    }

    private static boolean isCourtyardGate(int x, int z) {
        return Math.abs(x) <= 4 && (z <= -11 || z >= 6);
    }

    /** Расколотый обелиск в центре двора. */
    private void obelisk(Ctx c) {
        if (!c.touches(-4, 4, -7, 1)) return;

        int ox = 0, oz = -3;

        // ступенчатое основание
        for (int dx = -3; dx <= 3; dx++) {
            for (int dz = -3; dz <= 3; dz++) {
                if (Math.abs(dx) == 3 && Math.abs(dz) == 3) continue;
                c.put(ox + dx, 1, oz + dz, POLISHED_BLACK);
            }
        }
        for (int dx = -2; dx <= 2; dx++) {
            for (int dz = -2; dz <= 2; dz++) {
                c.put(ox + dx, 2, oz + dz, POLISHED_BLACK_CRACKED);
            }
        }

        // ствол 3x3 с трещиной света внутри
        for (int y = c.minY(3); y <= c.maxY(15); y++) {
            for (int dx = -1; dx <= 1; dx++) {
                for (int dz = -1; dz <= 1; dz++) {
                    BlockState st;
                    if (dx == 0 && dz == 0) {
                        st = (y % 4 == 0) ? LAMP : RED_GLASS;
                    } else if ((y + dx + dz) % 5 == 0 && c.rng.nextInt(2) == 0) {
                        st = Util.getRandom(CRACK, c.rng);
                    } else {
                        st = POLISHED_BLACK;
                    }
                    c.put(ox + dx, y, oz + dz, st);
                }
            }
        }

        // отколотый верх + кристалл
        c.put(ox + 1, 15, oz + 1, AIR);
        c.put(ox + 1, 14, oz + 1, AIR);
        c.put(ox + 1, 13, oz + 1, POLISHED_BLACK_CRACKED);
        c.put(ox - 1, 15, oz - 1, AIR);
        c.put(ox, 16, oz, AMETHYST);
        c.put(ox, 17, oz, CRYING_OBSIDIAN);
        c.put(ox, 18, oz, PURPLE_GLASS);
        c.put(ox + 1, 16, oz, PURPLE_GLASS);
        c.put(ox, 16, oz + 1, PURPLE_GLASS);
    }

    // ================================================== тронный зал + донжон

    private void keep(Ctx c) {
        final int x0 = -14, x1 = 14, z0 = 9, z1 = 30, wallTop = 21, roofY = 22;
        if (!c.touches(x0 - 2, x1 + 2, z0 - 2, z1 + 4)) return;

        if (c.containsY(0)) {
        // пол с узором разлома
        for (int x = c.minX(-13); x <= c.maxX(13); x++) {
            for (int z = c.minZ(10); z <= c.maxZ(29); z++) {
                BlockState st = (((x + z) & 1) == 0) ? DEEP_TILE : POLISHED_DEEP;
                double d = Math.sqrt(x * x + (z - 18) * (z - 18));
                if (d > 5.2 && d < 6.4) st = Util.getRandom(CRACK, c.rng);
                if (Math.abs(x) + Math.abs(z - 18) <= 2) st = Util.getRandom(CRACK, c.rng);
                if (x == 0 && z == 18) st = LAMP;
                c.put(x, 0, z, st);
            }
        }

        }

        // стены + проём входа + дыра в небо за троном
        for (int x = c.minX(x0); x <= c.maxX(x1); x++) {
            for (int z = c.minZ(z0); z <= c.maxZ(z1); z++) {
                boolean edge = (x == x0 || x == x1 || z == z0 || z == z1);
                if (!edge) continue;
                for (int y = c.minY(0); y <= c.maxY(wallTop); y++) {
                    if (z == z0 && isDoorway(x, y)) continue;
                    if (z == z1 && isSkyHole(x, y, 6)) continue;
                    BlockState st = (z == z1 && isSkyHole(x, y, 7)) ? OBSIDIAN : Util.getRandom(WALL, c.rng);
                    c.put(x, y, z, st);
                }
            }
        }

        if (c.containsY(roofY)) {
        // крыша с круглым проёмом над троном
        for (int x = c.minX(x0); x <= c.maxX(x1); x++) {
            for (int z = c.minZ(z0); z <= c.maxZ(z1); z++) {
                if (isRoofHole(x, z, 6)) continue;
                c.put(x, roofY, z, Util.getRandom(WALL, c.rng));
            }
        }

        }

        if (c.containsY(roofY + 1)) {
        // парапет
        for (int x = c.minX(x0); x <= c.maxX(x1); x++) {
            for (int z = c.minZ(z0); z <= c.maxZ(z1); z++) {
                boolean edge = (x == x0 || x == x1 || z == z0 || z == z1);
                if (edge && ((x + z) & 1) == 0) c.put(x, roofY + 1, z, POLISHED_BLACK);
            }
        }

        }

        // колонны
        int[] cz = {13, 18, 23, 28};
        for (int z : cz) {
            if (z < c.lz0 || z > c.lz1) continue;
            for (int side = -1; side <= 1; side += 2) {
                int x = side * 9;
                c.put(x, 0, z, POLISHED_BLACK_CRACKED);
                for (int y = c.minY(1); y <= c.maxY(wallTop); y++) {
                    c.put(x, y, z, (y == 5 || y == 15) ? CRYING_OBSIDIAN : POLISHED_BLACK);
                }
            }
        }

        // балконы по бокам
        for (int side = -1; side <= 1; side += 2) {
            for (int x = Math.max(10, side > 0 ? c.lx0 : -c.lx1); x <= Math.min(13, side > 0 ? c.lx1 : -c.lx0); x++) {
                for (int z = c.minZ(11); z <= c.maxZ(28); z++) c.put(side * x, 9, z, DEEP_TILE);
            }
            for (int z = c.minZ(11); z <= c.maxZ(28); z++) {
                c.put(side * 10, 10, z, ((z & 3) == 0) ? POLISHED_BLACK : BARS);
                c.put(side * 10, 11, z, ((z & 3) == 0) ? POLISHED_BLACK : BARS);
            }
        }

        // подиум
        for (int x = -6; x <= 6; x++) {
            for (int z = 23; z <= 29; z++) c.put(x, 1, z, POLISHED_BLACK);
        }
        for (int x = -4; x <= 4; x++) {
            for (int z = 25; z <= 29; z++) c.put(x, 2, z, POLISHED_BLACK_CRACKED);
        }
        for (int x = -2; x <= 2; x++) {
            for (int z = 26; z <= 29; z++) c.put(x, 3, z, POLISHED_BLACK);
        }

        // трон из обсидиана и кристалла
        for (int x = -1; x <= 1; x++) {
            for (int z = 26; z <= 28; z++) c.put(x, 4, z, OBSIDIAN);
        }
        for (int x = -2; x <= 2; x++) {
            for (int y = c.minY(4); y <= c.maxY(12); y++) {
                if (Math.abs(x) == 2 && y > 9) continue;
                BlockState st = OBSIDIAN;
                if (y >= 11) st = AMETHYST;
                else if (y >= 9) st = c.rng.nextBoolean() ? CRYING_OBSIDIAN : PURPLE_GLASS;
                c.put(x, y, 29, st);
            }
        }
        for (int side = -1; side <= 1; side += 2) {
            for (int z = 26; z <= 28; z++) c.put(side, 5, z, OBSIDIAN);
            c.put(side * 3, 4, 29, CRYING_OBSIDIAN);
            c.put(side * 3, 5, 29, AMETHYST);
        }

        // главный шпиль и малые шпили по углам крыши
        spire(c, 0, 16, roofY + 1, 5, 36);
        spire(c, -13, 10, roofY + 1, 2, 12);
        spire(c, 13, 10, roofY + 1, 2, 12);
        spire(c, -13, 29, roofY + 1, 2, 12);
        spire(c, 13, 29, roofY + 1, 2, 12);
    }

    private static boolean isDoorway(int x, int y) {
        int ax = Math.abs(x);
        if (ax <= 3 && y <= 7) return true;
        if (ax <= 2 && y == 8) return true;
        return ax == 0 && y == 9;
    }

    private static boolean isSkyHole(int x, int y, int r) {
        return x * x + (y - 10) * (y - 10) < r * r;
    }

    private static boolean isRoofHole(int x, int z, int r) {
        return x * x + (z - 27) * (z - 27) < r * r;
    }

    // ============================================================== утилиты

    private static BlockState stair(Direction facing) {
        return Blocks.DEEPSLATE_TILE_STAIRS.defaultBlockState().setValue(StairBlock.FACING, facing);
    }

    /**
     * Контекст генерации: текущий чанк (box) + детерминированный рандом структуры.
     * Всё, что вне box, молча отбрасывается, поэтому каждый чанк строит только свою часть.
     */
    private final class Ctx {
        final WorldGenLevel level;
        final BoundingBox box;
        final RandomSource rng;
        final int ox, oy, oz;
        final int lx0, lx1, ly0, ly1, lz0, lz1;

        Ctx(WorldGenLevel level, BoundingBox box, RandomSource rng, int ox, int oy, int oz) {
            this.level = level;
            this.box = box;
            this.rng = rng;
            this.ox = ox;
            this.oy = oy;
            this.oz = oz;
            this.lx0 = box.minX() - ox;
            this.lx1 = box.maxX() - ox;
            this.ly0 = box.minY() - oy;
            this.ly1 = box.maxY() - oy;
            this.lz0 = box.minZ() - oz;
            this.lz1 = box.maxZ() - oz;
        }

        int minX(int value) { return Math.max(value, lx0); }
        int maxX(int value) { return Math.min(value, lx1); }
        int minZ(int value) { return Math.max(value, lz0); }
        int maxZ(int value) { return Math.min(value, lz1); }
        int minY(int value) { return Math.max(value, ly0); }
        int maxY(int value) { return Math.min(value, ly1); }
        boolean containsY(int value) { return value >= ly0 && value <= ly1; }

        boolean covers(int x, int y, int z) {
            return x >= lx0 && x <= lx1 && y >= ly0 && y <= ly1 && z >= lz0 && z <= lz1;
        }

        boolean touches(int x0, int x1, int z0, int z1) {
            return x1 >= lx0 && x0 <= lx1 && z1 >= lz0 && z0 <= lz1;
        }

        void put(int x, int y, int z, BlockState state) {
            if (!covers(x, y, z)) return;
            int wx = ox + x;
            int wy = oy + y;
            int wz = oz + z;
            if (wy < level.getMinBuildHeight() || wy >= level.getMaxBuildHeight()) return;
            RiftCitadelPiece.this.placeBlock(level, state, wx, wy, wz, box);
        }
    }
}

## Citadel / worldgen source: RiftWorldgen.java

### java/com/example/riftlord/RiftWorldgen.java (2828 bytes)

package com.example.riftlord;

import com.example.riftlord.worldgen.RiftCitadelPiece;
import com.example.riftlord.worldgen.RiftCitadelStructure;
import net.minecraft.core.registries.Registries;
import net.minecraft.world.level.levelgen.structure.pieces.StructurePieceType;
import net.minecraft.world.level.levelgen.structure.StructureType;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.registries.DeferredHolder;
import net.neoforged.neoforge.registries.DeferredRegister;

/**
 * Регистрация ворлдген-части мода.
 * Вызвать в конструкторе главного класса мода:  RiftWorldgen.register(modEventBus);
 */
public final class RiftWorldgen {

    public static final String MODID = "riftlord";

    public static final DeferredRegister<StructureType<?>> STRUCTURE_TYPES =
            DeferredRegister.create(Registries.STRUCTURE_TYPE, MODID);

    public static final DeferredRegister<StructurePieceType> PIECE_TYPES =
            DeferredRegister.create(Registries.STRUCTURE_PIECE, MODID);

    /** Тип структуры -> совпадает с "type": "riftlord:rift_citadel" в JSON. */
    public static final DeferredHolder<StructureType<?>, StructureType<?>> RIFT_CITADEL =
            STRUCTURE_TYPES.register("rift_citadel", () -> RiftCitadelStructure.TYPE);

    /** Сериализуемый кусок структуры. */
    public static final DeferredHolder<StructurePieceType, StructurePieceType> RIFT_CITADEL_PIECE =
            PIECE_TYPES.register("rift_citadel",
                    () -> (StructurePieceType) (context, tag) -> new RiftCitadelPiece(context, tag));

    public static final DeferredHolder<StructurePieceType, StructurePieceType> RIFT_CITADEL_GRAND =
            PIECE_TYPES.register("rift_citadel_grand", () -> (StructurePieceType) (context, tag) ->
                    new com.example.riftlord.worldgen.GrandCitadelPiece(context, tag));
    private static final DeferredRegister<net.minecraft.world.level.block.Block> BLOCKS =
            DeferredRegister.create(Registries.BLOCK, MODID);
    public static final DeferredHolder<net.minecraft.world.level.block.Block, net.minecraft.world.level.block.Block> CITADEL_VEIN =
            BLOCKS.register("citadel_vein", () -> new net.minecraft.world.level.block.Block(
                    net.minecraft.world.level.block.state.BlockBehaviour.Properties.of()
                            .strength(5.0F, 30.0F).lightLevel(state -> 12)
                            .sound(net.minecraft.world.level.block.SoundType.DEEPSLATE)));

    private RiftWorldgen() {
    }

    public static void register(IEventBus modEventBus) {
        BLOCKS.register(modEventBus);
        STRUCTURE_TYPES.register(modEventBus);
        PIECE_TYPES.register(modEventBus);
    }
}

## Worldgen JSON: resources/data/riftlord/worldgen/structure/rift_citadel.json

{
  "type": "riftlord:rift_citadel",
  "biomes": "#minecraft:is_overworld",
  "spawn_overrides": {},
  "step": "surface_structures",
  "terrain_adaptation": "none"
}

## Worldgen JSON: resources/data/riftlord/worldgen/structure_set/rift_citadel.json

{
  "placement": {
    "type": "minecraft:random_spread",
    "salt": 1428571428,
    "spacing": 72,
    "separation": 64
  },
  "structures": [
    {
      "structure": "riftlord:rift_citadel",
      "weight": 1
    }
  ]
}

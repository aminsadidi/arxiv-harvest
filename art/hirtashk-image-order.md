# HIRTASHK: BIG IMAGE ORDER (work non-stop, in order, until the list is finished)

You are the illustrator of **Hirtashk**, a Persian mythic-historical mobile card game (portrait phone screen). Make every image in the list below, one after another, for as many hours or days as you can. Do not ask questions; when something is unclear, pick the most beautiful sensible option and go on. The work may stop at any moment, so the most important images come first and every image is saved as soon as it is made.

## 1. How to work
1. Go through the packs in order (A, B, C ...) and through each pack from top to bottom.
2. For each line: build the prompt as **STYLE + KIND + the line's subject + NEVER** (sections 2-4). One line = one separate image file. Never put several subjects in one image, never make collages or sheets.
3. Look at the result. If it breaks a rule (extra fingers, two heads, text, wrong background, cut-off head), make it again, at most 3 tries, then keep the best one and go on.
4. Save it at once under the exact name `<id>_v01.png`. A second version is `_v02`, and so on. Never overwrite a file.
5. Save to Google Drive: `hirtashk-art/library/<PACK>/`, for example `hirtashk-art/library/A_worm/worm_girl_v01.png`. Do not touch the other folders inside `hirtashk-art`. If you cannot write to Drive, give the images for download with the same names.
6. After every 10 images add one line per image to `hirtashk-art/library/list.csv`: `file,id,tool_and_model,date,notes`.
7. If you are stopped and started again, look at which files already exist and continue from the first missing one. If your tool makes only a few images per answer, make as many as you can and continue from the next id when you are told "continue".
8. **Same person, same face.** When an id starts with a character you already made (`worm_girl`, `worm_girl_sad`), attach the first picture of that character as the reference image. Also attach 1-2 of the best earlier images as style references for everything.
9. When the whole list is done, start section 6.

If you have access to the folder `hirtashk-art/final`, look at it first: those are the game's current pictures and every new image must look like it belongs with them.

## 2. STYLE (put this at the start of every prompt, unchanged)
```
Premium collectible card game splash art, bold stylized semi-realistic digital painting with clean confident comic inking, Persian miniature-inspired ornament, rich lapis blue, turquoise, saffron gold and crimson palette, warm key light from the upper right and cool turquoise rim light from the left, high contrast, crisp readable silhouette at small size, teen-friendly, epic, no gore.
```

## 3. KIND (add the text of the kind written on the line)
- **CH** (character), 1024x1536:
```
Single character cutout, waist-up, three-quarter view, expressive face. The whole head and any raised object stay below the top 8% of the image, the body is cut at the waist exactly at the bottom edge, nothing touches the left or right edges. Background: perfectly flat solid pure chroma green #00FF00, no shadow, no gradient, no green anywhere on the character (use teal or olive-brown instead), clean sharp outline.
```
- **BG** (background), 1024x1536:
```
Background only, NO people, NO animals, NO characters. Vertical 2:3 portrait. Main subject in the middle 70% of the width, strongest light and detail in the upper two-thirds, the bottom third darker and calm because text is placed there. Soft depth haze between layers.
```
- **SC** (story scene with people), 1024x1536:
```
Cinematic story illustration of one clear moment, vertical 2:3 portrait. The important faces and action in the middle 70% of the width and in the upper two-thirds; the bottom third darker and calm because text is placed there. Strong emotion, clear storytelling light.
```
- **WD** (wide land), 1536x1024:
```
Wide landscape, NO people in focus, one unmistakable landmark in the center, deep layers (foreground, middle, far), readable even when very small.
```
- **IT** (object), 1024x1024:
```
Single object cutout, centered, three-quarter view, fills 80% of the image, nothing cut off. Background: perfectly flat solid pure chroma green #00FF00, no shadow, no green on the object, clean sharp outline.
```

## 4. NEVER (add this at the end of every prompt)
```
No text, no letters, no numbers, no logo, no watermark, no signature, no frame, no border, no UI, no modern objects, no real flags or political symbols, no gore, no blood, no nudity, no likeness of a living person or of another game's or film's character.
```
Clothes are always modest and historically Persian, Indian or Roman as written. Do not draw prophets, imams or other holy religious figures. Use only a tool or plan whose terms allow commercial use, and write its name in `list.csv`.

## 5. THE LIST  (`id | kind | subject`)

### PACK A_worm: "The Worm of Haftvad" (southern Persia, ancient Parthian-Sasanian age)
worm_girl | CH | Haftvad's daughter, 15, a poor bright-eyed spinner girl in a patched ochre and indigo dress and headscarf, spindle in one hand, a tiny pale worm on her fingertip, curious gentle smile
worm_girl_afraid | CH | the same girl, looking up in awe and fear, holding an open wooden spindle box that glows from inside
worm_girl_sad | CH | the same girl five years older, richer clothes, alone, eyes lowered, holding a dried apple
worm_haftvad_poor | CH | Haftvad, a worn cotton seller of 50, thin grey beard, humble brown clothes, worried eyes
worm_haftvad_king | CH | the same Haftvad crowned, heavy black and saffron robes, proud and dangerous look, iron key in his fist
worm_ardashir | CH | King Ardashir, 35, founder of the Sasanian kings, curled black beard, winged golden crown, crimson cloak over scale armor, confident
worm_ardashir_merchant | CH | the same Ardashir disguised as a donkey driver, rough felt cloak, dusty face, no crown, clever half smile
worm_ardashir_shocked | CH | the same Ardashir in armor without a crown, lit by a campfire from below, stunned
worm_brothers | CH | two young village brothers shoulder to shoulder, simple linen clothes, honest brave faces, the older one whispering
worm_guard | CH | a fortress guard of the worm, black and saffron armor, tall spear, suspicious stare
worm_beast | CH | the giant worm as big as an elephant, musk-black skin with saffron spots, small curved horns and a mane, rising up, mouth open, eerie intelligent eyes, no blood
worm_beast_small | CH | the young worm, long as an arm, black with saffron dots, curling out of a black chest, almost cute but unsettling
worm_apple_wind | SC | girls spinning cotton under an apple tree at the foot of a mountain, the wind drops one red apple in front of the heroine
worm_in_apple | SC | close view of a bitten apple in the girl's hands, a tiny pale worm looking out, warm noon light
worm_thread_night | SC | the girl at dusk counting an impossible pile of white thread, the spindle box glowing in the shadow
worm_black_chest | SC | Haftvad sitting awake all night beside a black chest, a faint saffron glow leaking from the lid
worm_city_rises | SC | the poor townspeople marching out of the city gate at dawn with spears, Haftvad at the front
worm_fort | BG | a sheer fortress on a knife-edge mountain ridge, giant iron gate, walls disappearing into clouds, sunset
worm_fort_pool | BG | a dark stone pool carved in the heart of the fortress, torches, steam, huge empty bowls of rice and milk around it
worm_feeding | SC | dozens of servants carrying steaming cauldrons of rice and honey to the edge of the dark pool, two eyes shining in the depth
worm_kojaran | BG | a crowded poor seaside town by the Persian Gulf, mud-brick houses, wind towers, drying cotton, morning
worm_lake_camp | BG | a hungry army camp beside a still pond at night, small fires, the far fortress on the ridge under a lapis sky
worm_arrow | SC | an arrow stuck in the roast on the king's dinner cloth, commanders frozen in the firelight, the king staring at it
worm_retreat | SC | the king riding away at full gallop through dust, enemy riders behind, stormy sky
worm_village_house | BG | a lonely mud-brick house in the plain at dusk, one warm window, a horse trough, wide sky
worm_whisper | SC | the older brother whispering in the king's ear over a simple dinner cloth, candle light, the king's eyes shining
worm_caravan | SC | ten loaded donkeys and disguised men climbing to the iron gate, two heavy closed chests, guards looking down
worm_guards_asleep | SC | sixty guards sleeping among empty cups in the torchlit yard, the disguised king opening a chest of grey lead bars
worm_molten_lead | SC | young men pouring a glowing cauldron of molten metal over the edge of the dark pool, the giant head rising with open mouth, heroic light, no gore
worm_smoke | BG | black smoke rising from the mountain fortress at dawn, cracked walls, hidden riders' banners behind the hill
worm_end_girl | SC | the girl seen from behind walking away alone on a mountain path at sunrise, an apple tree in blossom beside her

### PACK B_skin: "The King in the Donkey's Skin" (Sasanian Persia and Rome)
skin_shapur | CH | King Shapur, 26, very tall, noble calm face, black curls, winged Sasanian crown, turquoise and gold robe
skin_shapur_merchant | CH | the same Shapur as a silk merchant, plain dark travel robe, turban, rolls of silk on his arm, eyes too proud for a merchant
skin_shapur_prisoner | CH | the same Shapur wrapped up to the neck in stiff grey-brown hide like a cocoon, exhausted but unbroken eyes, no blood
skin_shapur_rider | CH | the same Shapur in Roman armor taken from the stable, short hair, burning determined eyes, sword drawn
skin_girl | CH | the Persian-born treasurer girl in Rome, 20, quiet and brave, cream and blue Roman-Persian dress and veil, a large iron key in her hand
skin_girl_milk | CH | the same girl hiding a steaming bowl of milk under her veil, looking over her shoulder
skin_girl_rider | CH | the same girl in a travel cloak and light armor, wind in her veil, smiling with relief
skin_caesar | CH | the Roman Caesar, 50, laurel crown, purple and gold cloak, polite cold smile, wine cup in his hand
skin_caesar_afraid | CH | the same Caesar in night clothes, wide-eyed, orange firelight on his face
skin_traitor | CH | a Persian exile at the Roman court, thin face, half hidden in a hood, whispering behind his hand
skin_astrologer | CH | an old Persian astrologer, long white beard, star-embroidered dark blue robe, brass astrolabe, frightened eyes
skin_gardener | CH | an old kind Persian gardener, straw hat, muddy hands, a lantern and a basket of quinces
skin_mobad | CH | the old high priest of the Sasanian court in white robes, holding a clay seal, tears in his eyes
skin_sleepless | SC | the king alone on a palace balcony at midnight, sky full of stars, the astrologer bent over his astrolabe
skin_caravan | SC | a great caravan of camels loaded with silk crossing hills toward a Roman city, a tall merchant leading
skin_banquet | SC | a glittering Roman banquet, the tall merchant laughing with Caesar, a hooded man watching from the corner
skin_banquet_hall | BG | an empty Roman banquet hall at night, marble columns, purple curtains, golden lamps, a long table
skin_caught | SC | a hand on the merchant's shoulder, guards closing the doors, cups falling, dramatic shadows
skin_cell | BG | a narrow dark stone cell, one candle, a heavy door with an iron lock, a thin ray of moonlight
skin_first_talk | SC | the girl kneeling with bread and water in the dark cell, listening to the prisoner in the stiff hide, one candle between them
skin_milk_night | SC | the girl pouring warm milk over the dry hide, one hand of the king getting free, golden light
skin_free | SC | the king standing free by the open window at night, the empty hide on the floor, the girl crying with joy
skin_festival | BG | a Roman city on a festival morning, empty streets, flower garlands, open stables, big city gate far away
skin_escape | SC | two riders bursting out of a Roman city gate at full gallop at sunset, trumpeters on the wall
skin_garden | BG | a green Persian village garden at night, pomegranate and quince trees, a small mud-brick house with a lantern
skin_dinner | SC | the gardener offering the first cup to his unknown guest, simple dinner cloth, his wife bringing bread
skin_seal | SC | the high priest crying over a clay seal in his palm, the gardener standing in front of him with his hat in his hands
skin_king_waters | SC | the king quietly watering flowers in the garden at dawn, generals kneeling behind him in the dust
skin_night_ride | SC | three thousand riders crossing a moonlit plain in silence, wrapped horse hooves, lapis blue night
skin_roman_camp | BG | a huge sleeping Roman camp in a plain at night, hundreds of tents, dying fires, a palace far behind
skin_revenge | SC | the king standing with a sword in the burning tent, Caesar sitting up in terror, no blood
skin_ctesiphon | BG | the palace of Ctesiphon rebuilt, giant arch, workers' scaffolds, morning light, gardens

### PACK C_chess: "Two Brothers and One Throne" (ancient India, birth of chess)
chess_gav | CH | Prince Gav, 24, calm kind Indian prince, white and turquoise robe, small golden turban with a jewel, sad gentle eyes
chess_gav_child | CH | Gav as a small boy with a crown far too big, sliding down to his shoulders
chess_gav_grief | CH | the same grown Gav, dusty armor, tears, his brother's banner folded in his arms
chess_talkhand | CH | Prince Talkhand, 19, proud fiery Indian prince, crimson and gold armor, red turban with a feather, sharp eyes
chess_talkhand_tired | CH | the same Talkhand pale, thirsty and lonely in full armor, looking at the sun
chess_mother | CH | the queen mother, 45, noble Indian queen in deep violet and gold, holding one crown, torn between two choices
chess_mother_grief | CH | the same queen in simple white, grey hair, looking down at a small ivory chess king in her hand
chess_adviser | CH | Gav's old Indian adviser, long white beard, saffron robe, wooden staff, wise tired eyes
chess_sage | CH | an Indian sage and inventor, carving a small ivory elephant, focused smile
chess_flatterer | CH | a smiling court flatterer, too many rings, whispering, sly eyes
chess_palace | BG | a splendid ancient Indian palace hall, carved columns, peacock patterns, one golden throne in a beam of light
chess_two_thrones | BG | the same Indian hall with two equal thrones side by side, a dark empty space between them
chess_boys_play | SC | two little princes stealing apples in the palace garden, laughing, an elephant calf watching
chess_you | SC | the mother stroking the hair of one little prince at night, the other prince's shadow behind the curtain
chess_question | SC | two grown princes standing shoulder to shoulder in front of their mother's throne, all eyes on her
chess_city_split | BG | an Indian city at dawn, half the roofs with tiger banners, half with mythical bird banners, tense empty street
chess_armies | SC | two great armies facing each other on a plain, a prince on a war elephant in front of each
chess_messenger | SC | a messenger with bowed head bringing back the crown on a cushion to Gav, the army holding its breath
chess_elephant_duel | SC | two war elephants meeting in the dust, one prince shouting with an open hand, the other raising a sword
chess_seaside_field | BG | a battlefield by the sea surrounded by a water-filled trench, dawn mist, no people
chess_last_elephant | SC | a lonely war elephant standing still in the dust and red sunset, the young prince resting his head on the golden saddle as if asleep, no blood
chess_walk | SC | Gav walking alone across a long dusty plain toward a standing elephant, his crown left behind on the ground
chess_tower | SC | the mother on a palace tower looking at dust on the horizon, only one banner coming
chess_fire | SC | the prince pulling his mother back from the burning palace gate, sparks in the night
chess_board | SC | wise men around an ebony board at dawn, carving two small armies of teak and ivory
chess_first_game | SC | the mother in front of the first chess board, the small king surrounded, one candle, silence
chess_board_item | IT | an ancient ebony chess board with teak and ivory pieces: king, counselor, elephants, camels, horses and rooks
chess_king_item | IT | an ivory chess king shaped like an Indian prince on an elephant

### PACK D_faces: feelings of the main story characters (attach the existing picture of the character as reference)
hirtashk_happy | CH | Hirtashk, brave Persian boy of 10, messy black hair, cream tunic, turquoise scarf, leather bag, laughing with joy
hirtashk_angry | CH | the same Hirtashk, angry and determined, fist closed around a rolled letter
hirtashk_sad | CH | the same Hirtashk, tears in his eyes, holding a burnt feather
hirtashk_scared | CH | the same Hirtashk, stepping back, blue light on his face
hirtashk_wonder | CH | the same Hirtashk, amazed, golden light from an open book on his face
hirtashk_thinking | CH | the same Hirtashk, hand on his chin, reading an old map
hirtashk_victory | CH | the same Hirtashk raising a glowing turquoise feather, scarf flying
hirtashk_teen | CH | Hirtashk at 16, taller, the same scarf, light leather armor, short sword
hirtashk_young_hero | CH | Hirtashk at 22, hero of the book, turquoise and gold armor, the same scarf, calm eyes
simorgh_wise | CH | the Simorgh, majestic mythical bird, turquoise, gold and crimson feathers, peacock crest, golden eyes, calm and wise
simorgh_angry | CH | the same Simorgh, wings open, eyes blazing, storm light
simorgh_sad | CH | the same Simorgh with lowered head, some feathers turned to grey ash
simorgh_reborn | CH | the same Simorgh rising from golden fire, new shining feathers
thief_calm | CH | the Thief of Names, tall figure in a dark indigo hooded cloak with silver Persian patterns, bronze mask, a glass flask of golden light
thief_angry | CH | the same Thief, cloak turning into smoke, eyes burning behind the mask
thief_laugh | CH | the same Thief leaning back with a spread hand, floating glowing threads around him
thief_unmasked | CH | the same Thief without the mask, a lonely forgotten young man with pale eyes, sad
rostam_proud | CH | Rostam, huge bearded champion, leopard-head helmet, tiger-skin cloak, arms crossed, warm smile
rostam_grief | CH | the same Rostam on his knees, helmet off, broken with grief
rostam_grey | CH | the same Rostam as a colorless grey shadow with empty eyes, threads of light leaving him
sohrab_smile | CH | Sohrab, 17, strong young warrior with Rostam's eyes, blue and gold armor, hopeful smile
sohrab_rage | CH | the same Sohrab shouting in battle, spear forward
gordafarid_proud | CH | Gordafarid, young warrior woman, crimson and blue armor, helmet with a veil, long braid, bow in hand, clever smile
gordafarid_fight | CH | the same Gordafarid drawing her bow, fierce look
tahmineh_worry | CH | Tahmineh, noble lady with a jeweled crown and white veil, worried, holding a gem armband
kaveh_rage | CH | Kaveh the blacksmith, strong man of 50, leather apron, hammer raised, shouting for justice
kaveh_smile | CH | the same Kaveh, proud and warm, a finished bull-headed mace on his shoulder
fereydun_calm | CH | young Prince Fereydun, 20, white and turquoise clothes, bull-headed mace, noble calm face
zahhak_calm | CH | Zahhak, tyrant king, black and crimson robe, dark crown, two black snakes from his shoulders, cold smile
zahhak_rage | CH | the same Zahhak screaming, both snakes striking forward
zahhak_chained | CH | the same Zahhak in heavy chains inside a rocky cave, tired and full of hate
white_div_roar | CH | the White Demon, giant with snow-white mane, dark horns, stone-like skin, ice and mist, roaring
white_div_sleep | CH | the same White Demon asleep against a rock, breathing frost
rakhsh_run | CH | Rakhsh, Rostam's legendary red-dappled horse, head and chest, mane like fire, galloping
rakhsh_gentle | CH | the same Rakhsh, soft loyal eyes, head lowered

### PACK E_commanders: new commanders, proud and calm
cmd_babak | CH | Babak, red-clad mountain rebel leader of the 9th century, crimson clothes, mountain wind, sword on his shoulder
cmd_surena | CH | Surena, tall Parthian general, long hair, painted eyes, scale armor, horse bow
cmd_atossa | CH | Atossa, Achaemenid queen, tall golden crown, purple and gold robe, scroll in her hand
cmd_azadeh | CH | a Sasanian lady harp player with a small harp and hidden daggers, turquoise dress, playful eyes
cmd_jalal | CH | Jalal al-Din, desperate brave prince, wet cloak, horse behind him, curved sword
cmd_banu | CH | Banu, warrior lady of a mountain castle, red scarf, bow, eagle on her arm
cmd_jamshid | CH | King Jamshid of myth, sunlit crown, white and gold robe, holding a glowing seven-ringed cup
cmd_siavash | CH | Prince Siavash in pure white, gentle and brave, faint fire reflections around him
cmd_bijan | CH | Bijan, cheerful young hunter hero, boar-tusk necklace, spear
cmd_manijeh | CH | Princess Manijeh, turquoise and pomegranate-red dress, a lantern in her hand, faithful eyes
cmd_scheherazade | CH | a storyteller queen, midnight blue dress with stars, an open book from which tiny golden ships fly
cmd_khayyam | CH | Omar Khayyam, astronomer poet, blue robe, astrolabe, stars drawn as golden lines around him

### PACK F_newcards: heroes, soldiers and creatures for future cards
nc_zal_child | CH | baby-faced white-haired boy Zal beside a giant turquoise feather
nc_rudabeh | CH | Rudabeh, beautiful noble lady with extremely long black braids, pomegranate-red dress
nc_giv | CH | Giv, tireless searching knight, dusty cloak, long road behind him in his eyes
nc_bahram_gur | CH | Bahram Gur, hunter king, onager-hide cloak, bow, daring smile
nc_mazdak_farmer | CH | a strong Sasanian farmer with a wheat bundle and a wooden fork, brave face
nc_diver | CH | a Persian Gulf pearl diver, rope and knife, a glowing pearl in his palm
nc_lur_rider | CH | a nomad rider woman of the Zagros, layered colorful clothes, lasso in her hand
nc_carpet_weaver | CH | an old carpet weaver, glowing threads turning into a flying bird
nc_miniature_painter | CH | a young miniature painter whose brush paints living golden birds
nc_calligrapher | CH | a calligrapher with a reed pen, abstract ink swirls becoming a dragon, no readable letters
nc_alchemist | CH | a Persian alchemist with glass vessels and colored smoke, singed eyebrows, happy
nc_storyteller | CH | a street storyteller with a wooden staff, dramatic open hand, painted curtain colors behind his shoulders
nc_qanat_digger | CH | a qanat digger in white clothes with an oil lamp and a pick
nc_immortal_woman | CH | a woman soldier of the royal guard, blue-gold patterned robe, spear with a golden apple
nc_war_drummer | CH | a war drummer on a camel saddle, two big copper drums
nc_falconer | CH | a young falconer, leather glove, white falcon opening its wings
nc_wrestler_boy | CH | a boy wrestler with wooden clubs, proud smile
nc_ship_captain | CH | an old Siraf sea captain, turban, brass astrolabe, sea wind
nc_div_akvan | CH | Akvan the demon, trickster with golden stripes, onager ears, laughing
nc_div_arzhang | CH | Arzhang the demon general, dark blue skin, huge mace, broken horn
nc_div_small | CH | a small mischievous demon stealing a golden lamp, funny
nc_witch | CH | the witch of the fourth labour, half beautiful lady, half ash-grey old sorceress, lute in her hand
nc_dragon | CH | a Persian dragon, long coiling body, turquoise and gold scales, flame whiskers, head and neck
nc_karkadann | CH | the karkadann, mythical Persian rhinoceros-unicorn, bronze-plated shoulders, head and chest
nc_shirdal | CH | a shirdal, Persian griffin from old palace columns come alive, eagle head, lion chest
nc_winged_bull | CH | a winged bull guardian of a palace gate come alive, curled beard, tall crown
nc_peri | CH | a peri, gentle fairy with peacock-colored wings and modest silk clothes, small light in her hands
nc_leopard | CH | a Persian leopard on a snowy rock, head and shoulders, golden eyes
nc_cheetah | CH | an Asiatic cheetah with a jeweled royal collar, running pose, head and chest
nc_wolf | CH | a giant grey wolf with frost on its fur, head and shoulders
nc_black_snake | CH | a huge black snake with a small golden crown, raised head
nc_fish_kar | CH | the mythical Kar fish guarding the tree of life, glowing turquoise fins, front half of the body rising

### PACK G_lands: new battle lands
land_alamut | WD | Alamut castle on a giant rock above a green valley, eagles far away, morning
land_pasargad | WD | the stepped stone tomb of Pasargadae in a golden plain, storm clouds
land_soltaniyeh | WD | a giant turquoise dome rising above a grass plain at sunset
land_naqsh_rostam | WD | cliff with giant carved royal tombs, long evening shadows
land_urmia | WD | a pink salt lake with white salt shapes and a lonely wooden boat, dawn
land_hormuz | WD | a red and rainbow-colored island shore, turquoise sea, old stone fort
land_masuleh | WD | a stepped mountain village, yellow houses with flower windows, fog and forest
land_yazd | WD | a desert city of wind towers and mud-brick domes under a huge starry sky
land_isfahan_bridge | WD | an old brick bridge with many arches, lamps mirrored in the river, night
land_siraf | WD | an ancient trading port with wooden ships, spice sacks, sunset
land_alborz_nest | WD | the nest of the Simorgh on the highest peak, giant golden branches above clouds
land_qaf | WD | Mount Qaf, emerald mountain at the end of the world, floating rocks, aurora
land_seven_labours | WD | a narrow desert road between seven dark gates of rock, red sun
land_zahhak_castle | WD | a dark mountain castle with two snake-shaped towers, crimson sky
land_book | WD | a land made of giant open book pages, ink rivers, golden light, no letters
land_grey_city | WD | a city whose colors are being pulled out like threads into the dark sky
land_caravanserai | WD | a round desert caravanserai with camels resting far away, lamps, dusk
land_garden | WD | a Persian garden, long water channel, cypress trees, a small palace, spring
land_tisphun_night | WD | the giant arch of Ctesiphon under a full moon, river reflections
land_battle_plain | WD | a wide empty battlefield with broken banners and golden dust, sunrise

### PACK H_backs: portrait backgrounds for screens and stories
bg_home_night | BG | a dreamy Persian mountain night with a turquoise-domed city far below and a sky full of patterned stars
bg_home_dawn | BG | the same city at dawn, pink and gold clouds
bg_home_snow | BG | the same city in winter, soft snow, warm windows
bg_home_autumn | BG | the same city in autumn, pomegranates and falling golden leaves
bg_shop | BG | a magical old bazaar passage, hanging lamps, carpets, copper, light rays from the roof
bg_treasury | BG | a royal treasury, open chests, golden light, carved lions of stone, no people
bg_hall_of_heroes | BG | a long hall with empty golden arches for hero portraits, blue tiles, light from above
bg_post_house | BG | an ancient royal messenger station, letter shelves, saddles, a map wall without letters, evening
bg_library | BG | a giant round library, ladders, scrolls, one glowing book on a stand
bg_arena | BG | a round arena of blue tiles under a night sky, torches
bg_zurkhaneh | BG | a traditional zurkhaneh pit, wooden clubs, shields, warm lamp light
bg_smithy | BG | Kaveh's smithy, glowing furnace, hammer, leather apron on a hook
bg_tent | BG | inside a royal war tent, carpets, map table, lanterns
bg_tavern_fire | BG | a storyteller's teahouse corner with a painted curtain of abstract battle colors, oil lamps
bg_forest_fog | BG | the northern forest in fog, giant mossy trees, light rays
bg_desert_noon | BG | burning white desert, heat haze, broken water jar
bg_desert_stars | BG | desert dunes under the Milky Way, a small fire
bg_cave_ice | BG | an ice cave with blue light and huge footprints
bg_cave_fire | BG | a volcanic cave with broken golden chains
bg_sea_storm | BG | storm waves around a small wooden ship, lightning, no people
bg_underwater | BG | sunken Persian palace under turquoise water, fish, light rays
bg_river_cross | BG | a wide dangerous river between cliffs at sunset
bg_palace_gate | BG | a colossal palace gate with stone winged bulls, sunrise
bg_throne_dark | BG | a dark throne hall with snake decorations, crimson light
bg_prison_well | BG | looking up from the bottom of a deep stone well to a circle of stars
bg_fire_trial | BG | two mountains of fire with a narrow path between them, night
bg_wedding | BG | a palace garden prepared for a wedding, lamps, flowers, water channel
bg_battle_dawn | BG | a hill with hundreds of spears and plain banners at dawn, no people
bg_ruins_rain | BG | ruined stone columns in rain, puddles, one flower
bg_ink_world | BG | a dark world of floating ink, torn golden pages, no letters

### PACK I_seasons: events
nowruz_bg | BG | a Persian new year table by an open window: hyacinth, sprouted wheat, goldfish bowl, red apples, mirror, candles, spring garden
nowruz_amu | CH | Amu Nowruz, kind old man with a white beard, felt hat, blue robe, spring flowers in his bag
nowruz_naneh | CH | Naneh Sarma, old lady of winter, silver hair, snowflake-patterned shawl, tea tray
nowruz_haji | CH | a cheerful new year street musician in bright red clothes with a tambourine, natural skin, laughing
nowruz_hirtashk | CH | Hirtashk in new clothes holding a goldfish bowl
yalda_bg | BG | the longest winter night: a low heated table with a patterned cover, pomegranates, watermelon, nuts, candles, snow outside
yalda_grandma | CH | a grandmother with a book of old stories and a pomegranate, warm candle light
yalda_hirtashk | CH | Hirtashk wrapped in a red patterned blanket, holding a pomegranate, sleepy smile
mehregan_bg | BG | an autumn harvest feast table, purple cloth, grapes, bread, golden trees
tirgan_bg | BG | a summer water festival by a stream, rainbow ribbons on branches, splashes of light
sadeh_bg | BG | a giant winter bonfire on a snowy hill at night, sparks rising to the stars
fire_wednesday_bg | BG | small bonfires in an old mud-brick alley at dusk, warm sparks

### PACK J_items: objects, letters, prizes
it_seven_ring_cup | IT | the seven-ringed cup of Jamshid with a tiny glowing world inside
it_bull_mace | IT | the bull-headed mace of Fereydun
it_arash_bow | IT | the great bow of Arash with one glowing arrow
it_simorgh_feather | IT | a large turquoise and gold feather, tip burning with soft light
it_kaviani_banner | IT | a leather apron banner on a spear, jewels and golden ribbons, no symbols from modern flags
it_rostam_armband | IT | a golden armband with a big red gem
it_rakhsh_saddle | IT | an ornate red saddle with golden bells
it_flask_light | IT | a glass flask full of golden threads of light
it_book_closed | IT | a big old book with a turquoise and gold cover, locked with a golden clasp, no letters
it_book_open | IT | the same book open, golden light and tiny stars rising, empty pages
it_letter_royal | IT | a rolled royal letter with a red wax seal and gold ribbon
it_letter_war | IT | a scorched battle letter with a black seal and an arrow through it
it_letter_magic | IT | a dark blue letter with a glowing turquoise seal
it_chest_wood | IT | a small closed wooden travel chest with copper corners
it_chest_silver | IT | a closed silver chest with turquoise stones
it_chest_gold | IT | a closed golden royal chest with lion feet
it_chest_simorgh | IT | a closed legendary chest shaped with feather patterns, turquoise light from the gaps
it_chest_ice | IT | a closed chest covered in ice crystals
it_chest_fire | IT | a closed black iron chest with glowing cracks
it_coin_pile | IT | a pile of ancient golden coins with worn abstract patterns
it_coin_bag | IT | an open leather bag of golden coins
it_gem_pile | IT | a pile of shining turquoise gems
it_gem_bowl | IT | a golden bowl full of turquoise and ruby gems
it_trophy_lion | IT | a golden rhyton cup shaped like a winged lion
it_trophy_horse | IT | a silver rhyton cup shaped like a horse
it_medal_bronze | IT | a round bronze medal with a mountain goat relief
it_medal_silver | IT | a round silver medal with a cypress relief
it_medal_gold | IT | a round golden medal with a flower and star relief
it_crown_sasanian | IT | a winged Sasanian crown with pearls
it_crown_achaemenid | IT | a tall golden Achaemenid crown
it_helmet | IT | a steel Persian helmet with two feathers and mail
it_shield | IT | a round Persian shield with golden arabesques
it_sword | IT | a curved sword with a turquoise handle
it_lamp | IT | an old brass oil lamp with a small blue flame
it_astrolabe | IT | a golden astrolabe with moving rings
it_carpet_roll | IT | a rolled magic carpet, one corner floating
it_pomegranate | IT | an open pomegranate whose seeds are rubies
it_key | IT | a big ornate iron key with a glowing gem
it_map | IT | an old leather map with mountains and a red path, no letters
it_hourglass | IT | an hourglass with golden sand and turquoise frame

### PACK K_side_tales: covers and scenes for future stories (lesser-known Persian tales)
tale_bijan_well | SC | Princess Manijeh kneeling at a deep well at night, lowering bread to the prisoner Bijan, only his raised hand visible in the light
tale_siavash_fire | SC | Prince Siavash in white riding a black horse calmly between two walls of fire
tale_kaykhosrow_snow | SC | an old king walking away into falling snow on a mountain, knights watching
tale_zal_nest | SC | a white-haired baby in the giant nest of the Simorgh, the bird bending over him gently
tale_rudabeh_tower | SC | Rudabeh on a tower letting down her long braids, white-haired Zal below refusing to climb on them
tale_bahram_two_lions | SC | young Bahram taking a crown from between two lions in an arena
tale_bahram_dragon | SC | Bahram facing a dragon in a burnt valley with only a bow
tale_akvan_throw | SC | the giant demon Akvan lifting a sleeping hero with the ground under him toward the sky
tale_gushtasp_dragon | SC | a disguised prince working as a blacksmith in Rome, looking at a distant dragon mountain
tale_homay_box | SC | a queen letting a golden box with a sleeping baby go on the river at night
tale_darab_bridge | SC | a young unknown soldier sleeping under a cracked arch in a storm, golden light protecting him
tale_seven_domes | SC | a king entering a dome palace where every room has another color, a princess telling a story
tale_farhad | SC | Farhad carving a mountain alone at night, sparks from his pick, a palace light far away
tale_shirin_bath | SC | Princess Shirin in travel clothes stopping her black horse by a moonlit spring, a rider far on the hill
tale_samak | SC | the clever night hero Samak climbing a castle wall with a rope, moon behind him
tale_golden_fish | SC | a fisherman boy setting free a golden fish with human-like eyes at dawn
tale_moon_brow | SC | a girl with a small glowing moon on her forehead beside a well and a talking cow
tale_patient_stone | SC | a lonely girl telling her sorrow to a black stone that begins to crack with light
tale_talking_bird | SC | three children in an enchanted garden with a talking bird and a singing tree
tale_drowned_city | SC | a boy looking from a boat into the lights of a city under the sea

### PACK L_battle_scenes: big pictures for covers, loading and the store page
big_rostam_white_div | SC | Rostam facing the giant White Demon in an ice cave, light behind him
big_sohrab_rostam | SC | Rostam and Sohrab standing face to face in the dust before the fight, two armies far behind
big_kaveh_people | SC | Kaveh raising his leather apron on a spear, a crowd behind him, sunrise
big_fereydun_zahhak | SC | Fereydun with the bull mace striking the snake king's throne hall doors open
big_arash_shot | SC | Arash on the mountain top releasing a shining arrow over all of Iran at dawn
big_simorgh_flight | SC | Hirtashk flying on the back of the Simorgh above a sea of clouds
big_thief_threads | SC | the Thief of Names pulling golden threads out of hero paintings in a dark hall
big_hirtashk_book | SC | Hirtashk opening the giant book, heroes made of light rising behind him
big_all_heroes | SC | six legendary Persian heroes standing together on a hill at sunrise, seen from the front, Hirtashk in the middle
big_gordafarid_gate | SC | Gordafarid on the castle wall laughing down at the young warrior outside the closed gate
big_ariobarzan_pass | SC | a few Persian defenders holding a narrow mountain pass, rocks rolling down
big_surena_horses | SC | Parthian horse archers turning back in the saddle to shoot, golden dust
big_sea_battle | SC | Artemisia commanding an ancient warship in a storm
big_night_market | SC | Hirtashk walking through a magical night bazaar where cards hang like lamps
big_victory | SC | a hero raising a golden rhyton cup, feathers and golden sparks falling, crowd in shadow
big_defeat | SC | a tired hero sitting beside a broken shield at sunset, a small hand offering him water

## 6. When the list is finished: do not stop
Go on in this order, with the same rules and names:
1. **Second versions:** a clearly different `_v02` (new pose or camera) of every line in packs A, B, C and D.
2. **Other times of day:** for every BG in packs A, B, C and H and every WD in pack G, the same place as `<id>_night`, `<id>_storm` and `<id>_snow` (attach the first picture as reference).
3. **More feelings:** `_happy`, `_angry`, `_sad`, `_scared` for every CH in packs A, B, C and E that does not have them yet.
4. **Upgraded heroes:** for every CH in packs E and F, the same person as `<id>_legend`: richer armor, golden light, stronger pose.
5. **New ideas:** your own people, creatures, lands and objects from the Shahnameh and old Persian tales, 20 at a time, ids beginning with `new_`, following every rule above.

Start now with `worm_girl`.

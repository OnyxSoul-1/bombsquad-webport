# Workshop · Build Lantern Bridge

**After Hours / maker’s sheet 01** · [Playbook](PLAY.md) · [Sample pack](lantern.pack.json) · [Source map](SOURCE.md)

The sample fits an entire arena and a wearable suit in one text file. Importing it changes your **custom pack**, not the stock catalogue. Choose **Save my pack file** before trying someone else’s design. Built-ins stay available.

## 01 / Lay the floor

The importer reads **five rows of seven tiles**. `0` means air, not ground; `1`, `2` and `3` are increasing heights. At least eight ground tiles must connect along shared edges, and the whole floor must be connected. Corners alone don’t join islands.

```text
0110110
1220221
1222221
1220221
0110110
```

These 27 tiles are the floor on the README cover. In **Workshop → Tile arena**, lay tiles with **Gap**, **Floor**, **Step** and **High**. Add a name and tint; choose **Add to my pack**. The loader makes both the visible mesh and its collision surface. A remix is different: it reuses a playable stock arena’s geometry and varies the tint, layout and optional crates.

## 02 / Paint the suit

Choose **Painted suit**. Paint an **8 × 8** stencil using Main, Accent, Mix and Cream. You can also sample a local PNG (up to 2 MiB and 2048 × 2048) into those four colors. It paints a Spaz-based suit; it doesn’t import a new character model. Name it, add it to your pack, then choose it in a **Player roster** slot. Team colors can change the body color.

## 03 / Test one round

1. For the ready-made version, use **Try Lantern Bridge** or import [lantern.pack.json](lantern.pack.json). Your current custom entries are replaced only after validation and, if nonempty, confirmation.
2. Set **Free-for-all → Beacon Dash → Tiles / Lantern Bridge → Add round**. Move it up to position 1 and turn shuffle off. Equip **Lantern Suit** for Player 1.
3. Launch, press **Play**, then Jump to join and Jump to ready. Chase the glowing checkpoints. Back in Workshop, **Save my pack file** makes a small JSON you can share.

## Data contract

- `format`: `onyx-party-v1`. Optional arrays: `maps`, `skins`, `games` (up to 18 custom entries per kind). Names are 1–24 ASCII letters, digits, spaces, `_` or `-`, beginning with a letter or digit.
- Tile map: `name`, `tint`, `tiles`. Remix: `name`, `base`, `tint`, `layout`, `crates`. Use a playable base, `#rrggbb` colors and 0–4 crates.
- Suit: `name`, `color`, `accent`, `motif`; optional `paint` is eight strings of eight digits `0`–`3`. Motifs: `plain`, `ring`, `pulse`, `halo`.
- Rule preset: `name`, `base`, `seconds` (15–300), `target` (1–15) and `epic` (boolean). Beacon target applies to Beacon Dash. Try [the older compatible remix example](example.pack.json).

This format is **data, not code**. No URLs, Python scripts, arbitrary models or account unlocks. Native map authors can study [`bascenev1.Map` registration in the port](../game/onyxstudio.py); the JSON importer is intentionally a smaller interface. Share only designs you have rights to.

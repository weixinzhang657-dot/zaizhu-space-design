# Architect Cube Codex Pet

Minimalist architectural assistant pet package for Codex-style pet loaders.

## Files

- `pet.json` defines metadata, sprite grid dimensions, animation states, and state mappings.
- `sprites/sprite-sheet.png` is the exact-grid runtime sprite sheet, `4` columns by `5` rows.
- `sprites/idle.png`, `sprites/thinking.png`, `sprites/working.png`, `sprites/success.png`, and `sprites/error.png` are row strips for loaders that prefer state-specific assets.
- `sprites/concept-source.png` is the generated visual concept reference.

## Sprite Grid

- Frame size: `64x64`
- Sheet size: `256x320`
- Rows: `idle`, `thinking`, `working`, `success`, `error`
- Frames per state: `4`
- Recommended display scale: `3x`

## Integration Notes

Use `pet.json` as the manifest entry point. If your Codex pet runtime uses different event names, keep the `states` block and update only `behavior.stateMap`.

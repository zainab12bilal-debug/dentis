# dentis

Demo websites for made-up businesses. Plain HTML, CSS and JavaScript, no build step.

- `pepperwhite/`: whitening clinic, mint green
- `oakberry/`: everyday family dentist, sky blue
- `knisper/`: Dutch snack bar with an order builder, ketchup red
- `knisper-pop/`: the same snack bar, one snack per screen between giant letters
- `knisper-lagen/`: the same snack bar, a burger that stacks while you scroll and a burger builder
- `knisper-nacht/`: the same snack bar at night, blue with string lights
- `lijnlak/`: Dutch house painter; a giant roller recolours the site and visitors try colours on a 3D house
- `render/`: Blender scripts that made the 3D images

Open `index.html` in any of these folders to view a site.

Names, prices, opening hours and contact details are samples. The booking and order forms do not send or save anything yet.
The advice in Oakberry's "What is wrong?" section must be checked by a dentist before real use.

## Rendering the images again

Needs Python 3.11 with `bpy==4.5.11`, `scikit-image` and `numpy<2`.

```
python render/hero.py OUT_DIR 20 1100 36    # Pepperwhite first screen, 20 frames
python render/room.py OUT_DIR 16 1040 28    # Oakberry first screen, 16 frames
python render/snack.py hero OUT_DIR 18 1040 28  # Knisper first screen, 18 frames
python render/snack.py burger OUT.png 760 48    # one snack
python render/snack.py lagen OUT_DIR 900 40     # the burger, one image per layer
python render/snack.py kapsalon OUT.png 1200 48 night  # one snack in evening light
python render/paint.py house OUT_PREFIX 1200 48  # painter site: house, roller or can, plus a mask of the paintable parts
python render/items.py brush OUT.png 760 48 # one object or portrait
```

The scripts write PNG files. For the three extra Knisper sites the shadow edges were also faded out. The sites use them converted to WebP.

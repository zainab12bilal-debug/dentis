# dentis

Demo websites for made-up businesses. Plain HTML, CSS and JavaScript, no build step.

- `pepperwhite/`: whitening clinic, mint green
- `oakberry/`: everyday family dentist, sky blue
- `knisper/`: Dutch snack bar with an order builder, ketchup red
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
python render/items.py brush OUT.png 760 48 # one object or portrait
```

The scripts write PNG files. The sites use them converted to WebP.

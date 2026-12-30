# dentis

Two demo websites for made-up dental clinics. Plain HTML, CSS and JavaScript, no build step.

- `pepperwhite/`: whitening clinic, mint green
- `oakberry/`: everyday family dentist, sky blue
- `render/`: Blender scripts that made the 3D images

Open `index.html` in either folder to view a site.

Names, prices, opening hours and contact details are samples. The booking forms do not send or save anything yet.
The advice in Oakberry's "What is wrong?" section must be checked by a dentist before real use.

## Rendering the images again

Needs Python 3.11 with `bpy==4.5.11`, `scikit-image` and `numpy<2`.

```
python render/hero.py OUT_DIR 20 1100 36    # Pepperwhite first screen, 20 frames
python render/room.py OUT_DIR 16 1040 28    # Oakberry first screen, 16 frames
python render/items.py brush OUT.png 760 48 # one object or portrait
```

The scripts write PNG files. The sites use them converted to WebP.

# race

Vibe coded Pico-8 game for fun.

Endless top-down racer. Arrows accelerate the car in that direction (it drifts, it does not
steer like a normal car). Stay on the asphalt: grass slows you down and shakes the screen, and an
arrow points back to the road. Knock over the orange cones — they cost you a bit of speed.

## Run

Open PICO-8 and from its prompt:

```
cd race
load race
run
```

`Ctrl+R` restarts. The cart also runs headless for a quick error check:

```
C:\Util\pico-8\pico8.exe -x race.p8
```

## Files

- `race.p8` — the whole game (Lua + sprites). No build step.

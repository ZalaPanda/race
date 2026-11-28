# race

Vibe coded Pico-8 game for fun.

Endless top-down racer. Arrows accelerate the car in that direction (it drifts, it does not
steer like a normal car). Stay on the asphalt: grass slows you down and shakes the screen, and an
arrow points back to the road. Knock over the orange cones — they cost you a bit of speed.

Player 2 drives the yellow car with `S D F E` (default PICO-8 player-2 keys). The camera follows
player 1 alone until player 2 touches a key; from then on it frames both cars and the trailing car
is pulled along so the pair cannot leave the screen.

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

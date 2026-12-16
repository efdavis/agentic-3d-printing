# Purchased hardware

Measured dimensions for parts Eric owns and reuses across projects. Design against
these numbers instead of re-measuring. All values are mm.

"Measured" means Eric took it off the real part. "Inferred" means it came from a photo
and needs confirming.

## Gold LED capsule light

Small battery-style gold cylinder with one SMD LED. First used for the devil horns.

Photos: [side](photos/gold_led_light_side.jpg), [LED end](photos/gold_led_light_end.jpg)

| Dimension | Value | Source |
|---|---|---|
| Overall height | 14.0 | measured |
| Largest diameter | 10.3 | measured |
| Fixed body diameter | 10.1 | measured |
| Screw mechanism (must stay reachable) | 3.4 | measured |

- The body is smooth with a knurled ring at one end. The LED sits recessed behind a thin
  stepped rim at the other end.
- **The 3.4 is taken as the axial length of the knurled ring.** Inferred: in the side
  photo the ring is about 24% of the length, and 24% of 14 is 3.4.
- **The 10.3 is taken as the diameter across the knurl.** Inferred: the knurl stands
  slightly proud of the 10.1 body in the side photo.
- **Twist the knurled ring one way for on, the other way for off.** The ring's end face is
  flat, with no driver slot, so it has to be gripped by hand.

### Designing around it

- Grip the 10.1 body, and leave the knurled ring exposed with room for fingers to turn it.
- A bore has to pass 10.3 if the light goes in knurl-first.
- **Printed bores run well under size.** On the devil horn test print (PETG, 0.2 mm layers,
  bore leaning about 10°), bores of 10.3 and 10.5 were both too tight for the light to go
  through. Printed tip up at 0.24 mm layers (bore 19° to 39° off vertical), 10.9 and 11.2 were a
  little too loose. **10.8 fits best** at 0.16 mm layers, tested on a coupon at both 19° and 39°
  (2026-11-02). The coupon's 10.6 and 10.7 were tighter.

### Still unknown

- How far the ring travels between on and off
- What battery it takes, and the product name

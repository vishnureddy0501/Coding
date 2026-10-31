# 3. Display and Position

## `display`

```text
block        → starts on a new line and can take full width
inline       → stays in the text line; width and height do not work normally
inline-block → stays inline but accepts width and height
none         → removed from the page layout
flex         → lays out children in one direction
grid         → lays out children in rows and columns
```

## `position`

```text
static   → normal position
relative → stays in normal layout and becomes a reference for absolute children
absolute → positioned relative to the nearest positioned parent
fixed    → positioned relative to the screen
sticky   → scrolls normally, then sticks at a given point
```

```css
.card {
  position: relative;
}

.close-button {
  position: absolute;
  top: 8px;
  right: 8px;
}
```

`z-index` controls which positioned element appears on top. It works within stacking contexts, so a very large value does not always beat every element on the page.

**Interview answer:** “Display controls how an element participates in layout. Position controls where it is placed.”

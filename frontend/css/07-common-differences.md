# 7. Common CSS Property Differences

## `margin` vs `padding`

```text
margin  = space outside the border
padding = space inside the border
```

## `display: none` vs `visibility: hidden`

```text
display: none       = hidden and removed from layout
visibility: hidden  = hidden but its space remains
```

## `opacity: 0`

The element is transparent, but it still takes space and may still receive clicks.

## `width: 100%` vs `max-width: 100%`

```text
width: 100%     = always fill the parent width
max-width: 100% = shrink when needed, but do not grow beyond the limit
```

## `overflow`

```text
visible → content can leave the box
hidden  → extra content is clipped
auto    → scrollbar appears when needed
scroll  → scrollbar is always shown
```

## Pseudo-class vs pseudo-element

```css
button:hover { color: blue; }       /* state of an element */
p::first-line { font-weight: bold; } /* part of an element */
```

```text
:hover  = pseudo-class
::before = pseudo-element
```

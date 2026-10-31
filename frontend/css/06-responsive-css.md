# 6. Responsive CSS and Units

## Common units

```text
px  → fixed CSS size
%   → relative to another size, often the parent
rem → relative to the root font size
em  → relative to the current element's font size
vw  → percentage of viewport width
vh  → percentage of viewport height
```

Use `rem` for scalable spacing and text. Use `%` and `max-width` for flexible containers.

## Media query

```css
.sidebar {
  display: block;
}

@media (max-width: 600px) {
  .sidebar {
    display: none;
  }
}
```

The sidebar is hidden when the viewport is `600px` wide or smaller.

## Responsive image

```css
img {
  max-width: 100%;
  height: auto;
}
```

The image becomes smaller when needed but does not grow beyond its natural width.

**Interview answer:** “Responsive CSS uses flexible sizes and media queries to adapt the layout to different screens.”

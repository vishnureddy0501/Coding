# 4. Flexbox

Use Flexbox to arrange items in one direction: a row or a column.

```css
.container {
  display: flex;
  flex-direction: row;
  justify-content: center;
  align-items: center;
  gap: 16px;
}
```

## Axes

```text
flex-direction: row
main axis  = horizontal
cross axis = vertical

flex-direction: column
main axis  = vertical
cross axis = horizontal
```

- `justify-content` aligns items on the main axis.
- `align-items` aligns items on the cross axis.
- `gap` adds space between items.
- `flex-wrap: wrap` moves items onto another line when needed.

## Child sizing

```css
.item {
  flex: 1 1 200px;
}
```

```text
flex-grow: 1   → may use extra space
flex-shrink: 1 → may become smaller
flex-basis: 200px → starting size
```

`align-content` controls multiple wrapped rows. It has no visible effect when there is only one row.

**Interview answer:** “Flexbox is a one-dimensional layout. `justify-content` works on the main axis and `align-items` works on the cross axis.”

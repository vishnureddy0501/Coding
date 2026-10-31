# 5. Grid

Use Grid to arrange items in rows and columns.

```css
.cards {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 16px;
}
```

This creates three equal columns.

## Responsive grid

```css
.cards {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
  gap: 16px;
}
```

The browser creates as many columns as fit. Each column is at least `250px` and can grow.

## Flexbox vs Grid

```text
Flexbox → one direction: row or column
Grid    → two directions: rows and columns
```

**Interview answer:** “I use Flexbox for one-dimensional alignment and Grid for row-and-column layouts.”

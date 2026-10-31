# 1. Cascade and Specificity

When multiple rules target the same element, CSS decides which rule wins.

## Specificity order

```text
Inline style > ID > class > element
```

```css
p { color: blue; }          /* element */
.message { color: green; }  /* class wins */
#error { color: red; }      /* ID wins */
```

If specificity is equal, the rule written later wins.

```css
.message { color: blue; }
.message { color: green; } /* wins */
```

`!important` overrides normal rules, but avoid it because it makes CSS difficult to change.

## Inheritance

Some properties, such as `color` and `font-family`, pass from parent to child. Properties such as `margin` and `border` normally do not.

**Interview answer:** “Specificity decides which matching CSS rule wins. Inline styles have higher priority than IDs, classes, and elements. If specificity is equal, the later rule wins.”

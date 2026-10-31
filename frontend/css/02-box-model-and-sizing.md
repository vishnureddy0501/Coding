# 2. Box Model and Sizing

Every HTML element is a box:

```text
margin
  border
    padding
      content
```

- `content` is the text or image.
- `padding` is space inside the border.
- `border` surrounds the padding.
- `margin` is space outside the border.

## `box-sizing`

```css
* {
  box-sizing: border-box;
}
```

With `border-box`, the declared width includes content, padding, and border.

```css
.card {
  width: 300px;
  padding: 20px;
  border: 2px solid;
}
```

Using `border-box`, the final width remains `300px`.

## Useful sizing properties

```css
.container {
  width: 100%;
  max-width: 1200px;
  margin: 0 auto;
}
```

- `width: 100%` uses available parent width.
- `max-width` prevents the element from growing too wide.
- `margin: 0 auto` centers a block with a set or maximum width.

**Interview answer:** “The box model contains content, padding, border, and margin. `border-box` keeps padding and border inside the declared width.”

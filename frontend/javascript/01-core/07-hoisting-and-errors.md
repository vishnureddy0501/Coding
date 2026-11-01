# Hoisting and Error Handling

## Hoisting

Hoisting means JavaScript processes declarations before executing the code.

### Function declarations

Function declarations are fully available before their source line.

```javascript
greet(); // Works

function greet() {
  console.log('Hello');
}
```

### `var`

`var` is hoisted and initialized with `undefined`.

```javascript
console.log(value); // undefined
var value = 10;
```

This behaves approximately like:

```javascript
var value;
console.log(value);
value = 10;
```

### `let` and `const`

They are hoisted but cannot be accessed before their declaration.

```javascript
console.log(name); // ReferenceError
let name = 'Vishnu';
```

The period before declaration is called the temporal dead zone.

### Function expressions

Only the variable declaration follows its normal hoisting rule.

```javascript
sayHello(); // ReferenceError

const sayHello = () => {
  console.log('Hello');
};
```

## Error handling

### `try`, `catch`, and `finally`

```javascript
try {
  processData();
} catch (error) {
  console.error(error.message);
} finally {
  cleanup();
}
```

- `try`: code that may fail
- `catch`: handles the error
- `finally`: runs whether the operation succeeds or fails

### `throw`

`throw` stops the current flow and passes an error to the nearest handler.

```javascript
function divide(a, b) {
  if (b === 0) {
    throw new Error('Cannot divide by zero');
  }

  return a / b;
}
```

Throw `Error` objects instead of plain strings because they include a message and stack trace.

### Custom errors

```javascript
class ValidationError extends Error {
  constructor(message, field) {
    super(message);
    this.name = 'ValidationError';
    this.field = field;
  }
}
```

Custom error types help callers handle expected failures differently.

### Async errors

```javascript
async function saveUser(user) {
  try {
    return await api.save(user);
  } catch (error) {
    console.error('Save failed', error);
    throw error;
  }
}
```

### Good practices

- Show users a safe, useful message.
- Log technical details with context.
- Do not expose tokens or sensitive data.
- Retry only temporary failures.
- Preserve the original error when adding context.
- Do not silently ignore errors.

## Quick comparison

| Topic | Behavior |
|---|---|
| Function declaration | Fully hoisted |
| `var` | Hoisted as `undefined` |
| `let` / `const` | Temporal dead zone |
| `throw` | Creates or forwards a failure |
| `catch` | Handles a failure |
| `finally` | Always runs |

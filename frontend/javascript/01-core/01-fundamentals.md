# JavaScript Fundamentals

## 1. Data types

### Primitive values

Primitive values are immutable values stored directly.

- `string`
- `number`
- `bigint`
- `boolean`
- `undefined`
- `symbol`
- `null` — `typeof null` is historically `"object"`

### Reference values

Objects are stored and passed by reference.

- Objects
- Arrays
- Functions
- Dates
- Maps and Sets

## 2. `var`, `let`, and `const`

| Keyword | Scope | Reassignment | Redeclaration |
|---|---|---:|---:|
| `var` | Function | Yes | Yes |
| `let` | Block | Yes | No |
| `const` | Block | No | No |

Prefer `const`. Use `let` only when the variable must be reassigned. Avoid `var` in modern code.

## 3. Arrays

```javascript
const values = [1, 2, 3];

values.push(4);       // Add at end
values.pop();         // Remove from end
values.unshift(0);    // Add at start
values.shift();       // Remove from start
```

### Common non-mutating methods

```javascript
values.map(value => value * 2);
values.filter(value => value > 1);
values.find(value => value === 2);
values.some(value => value > 2);
values.every(value => value > 0);
values.slice(0, 2);
```

### `map` versus `forEach`

- `map` returns a new array.
- `forEach` performs an action and returns `undefined`.

### `slice` versus `splice`

- `slice` returns a portion without changing the original array.
- `splice` adds, removes, or replaces items in the original array.

### `reduce`

`reduce` combines an array into one result.

```javascript
const total = [1, 2, 3].reduce((sum, value) => sum + value, 0);
```

## 4. Objects

```javascript
const user = { name: 'Vishnu', role: 'developer' };

user.name;
user['role'];
Object.keys(user);
Object.values(user);
Object.entries(user);
delete user.role;
```

## 5. Shallow and deep copies

Spread syntax creates a shallow copy. Nested objects remain shared.

```javascript
const copy = { ...original };
const arrayCopy = [...items];
```

Use `structuredClone` for supported deep-copy use cases:

```javascript
const deepCopy = structuredClone(original);
```

## 6. Strings

```javascript
const text = 'JavaScript';

text.length;
text.toLowerCase();
text.toUpperCase();
text.includes('Script');
text.slice(0, 4);
text.split('');
['Hello', 'world'].join(' ');
```

Prefer `slice` over the deprecated `substr` method.

## 7. Set

A `Set` stores unique values.

```javascript
const set = new Set([1, 1, 2]);
set.add(3);
set.has(2);
set.delete(1);

const unique = [...new Set([1, 1, 2])];
```

## 8. Map

A `Map` stores key-value pairs. Keys can have any data type.

```javascript
const map = new Map();
map.set('name', 'Vishnu');
map.get('name');
map.has('name');
map.delete('name');
```

Use `Map` for dynamic keyed collections. Use an object for simple records with known fields.

## 9. Equality

- `===` compares value and type without coercion.
- `==` performs type coercion.

Prefer strict equality:

```javascript
0 === false; // false
0 == false;  // true
```

## 10. Useful modern syntax

### Logical OR: `||`

Returns the fallback when the left value is falsy: `false`, `0`, `""`, `null`, `undefined`, or `NaN`.

```javascript
0 || 10;       // 10
'Vishnu' || ''; // 'Vishnu'
```

### Nullish coalescing: `??`

Returns the fallback only when the left value is `null` or `undefined`.

```javascript
0 ?? 10;            // 0
null ?? 'Default';  // 'Default'
```


### Other syntax

```javascript
const name = user?.profile?.name;        // Optional chaining
const { id, role } = user;               // Destructuring
const merged = { ...defaults, ...user }; // Spread
```


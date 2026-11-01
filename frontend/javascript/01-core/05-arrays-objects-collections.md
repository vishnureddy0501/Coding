# Arrays, Objects, and Collections

## Arrays

### Add and remove items

```javascript
const items = [1, 2, 3];

items.push(4);       // Add at end
items.pop();         // Remove from end
items.unshift(0);    // Add at start
items.shift();       // Remove from start
```

These methods mutate the original array.

### Read or change a portion

```javascript
items.slice(1, 3);     // Returns a copy; does not mutate
items.splice(1, 1);    // Removes one item; mutates
items.splice(1, 0, 5); // Inserts 5 at index 1
```

### Transform and search

```javascript
items.map(value => value * 2);
items.filter(value => value > 1);
items.find(value => value === 2);
items.findIndex(value => value === 2);
items.includes(2);
```

### Test values

```javascript
items.some(value => value > 2);  // At least one
items.every(value => value > 0); // Every item
```

### Sort correctly

`sort` converts values to strings by default and mutates the array.

```javascript
const numbers = [10, 2, 30];

[...numbers].sort((a, b) => a - b); // Ascending
[...numbers].sort((a, b) => b - a); // Descending
```

### Flatten arrays

```javascript
[1, [2, [3]]].flat(2); // [1, 2, 3]
```

### Reduce

Use `reduce` to create one result from an array.

```javascript
const total = [1, 2, 3].reduce((sum, value) => sum + value, 0);
```

Group items:

```javascript
const users = [
  { name: 'A', role: 'admin' },
  { name: 'B', role: 'user' }
];

const byRole = users.reduce((result, user) => {
  result[user.role] ??= [];
  result[user.role].push(user);
  return result;
}, {});
```

## Objects

### Read and update

```javascript
const user = { name: 'Vishnu', role: 'developer' };

user.name;
user['role'];
user.active = true;
delete user.role;
```

### Iterate

```javascript
Object.keys(user);
Object.values(user);
Object.entries(user);

for (const [key, value] of Object.entries(user)) {
  console.log(key, value);
}
```

### Merge objects

```javascript
const merged = { ...defaults, ...settings };
```

Later properties overwrite earlier properties.

## Shallow and deep copies

Spread creates only a shallow copy.

```javascript
const original = {
  name: 'Vishnu',
  address: { city: 'Hyderabad' }
};

const copy = { ...original };
copy.address.city = 'Bengaluru';

console.log(original.address.city); // Bengaluru
```

Use `structuredClone` for supported deep-copy cases:

```javascript
const deepCopy = structuredClone(original);
```

## Set

A `Set` stores unique values.

```javascript
const unique = [...new Set([1, 1, 2, 3])];
```

Main methods:

```javascript
set.add(value);
set.has(value);
set.delete(value);
set.clear();
```

## Map

A `Map` stores key-value pairs and allows any value as a key.

```javascript
const map = new Map();

map.set(userObject, permissions);
map.get(userObject);
map.has(userObject);
map.delete(userObject);
```

Use `Map` for dynamic collections. Use an object for a record with known fields.

## WeakMap and WeakSet

- Store only object keys or values.
- Do not prevent those objects from being garbage-collected.
- Are not directly iterable.

Use them for private metadata or object-based caches.

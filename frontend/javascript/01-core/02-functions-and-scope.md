# Functions and Scope

## 1. Function forms

```javascript
function add(a, b) {
  return a + b;
}

const subtract = function (a, b) {
  return a - b;
};

const multiply = (a, b) => a * b;
```

Arrow functions do not have their own `this`, `arguments`, or `prototype`.

## 2. Higher-order functions

A higher-order function accepts a function or returns a function.

```javascript
function calculate(a, b, operation) {
  return operation(a, b);
}

calculate(2, 3, (a, b) => a + b);
```

## 3. Callback functions

A callback is a function passed to another function to be called later.

```javascript
setTimeout(() => {
  console.log('Finished');
}, 1000);
```

Callbacks may be synchronous or asynchronous.

## 4. Lexical scope

Variable access is decided by where a function is written.

```javascript
const globalValue = 1;

function outer() {
  const outerValue = 2;

  function inner() {
    console.log(globalValue, outerValue);
  }

  inner();
}
```

## 5. Scope chain

JavaScript searches for a variable in this order:

```text
Current scope → Parent scope → Global scope → ReferenceError
```

It never searches inside child functions.

## 6. Closure

A closure is a function together with the variables from its lexical environment.

```javascript
function createCounter() {
  let count = 0;

  return function () {
    count += 1;
    return count;
  };
}

const counter = createCounter();
counter(); // 1
counter(); // 2
```

Uses:

- Private state
- Factory functions
- Event handlers
- Memoization
- Currying

## 7. Hoisting and temporal dead zone

Declarations are processed before execution, but initialization rules differ.

- Function declarations can be called before their declaration.
- `var` is initialized with `undefined`.
- `let` and `const` remain in the temporal dead zone until declaration.

```javascript
console.log(value); // undefined
var value = 10;

console.log(name);  // ReferenceError
let name = 'Vishnu';
```

## 8. `this`

For normal functions, `this` depends on how the function is called.

```javascript
const user = {
  name: 'Vishnu',
  greet() {
    return this.name;
  }
};
```

Arrow functions capture `this` from their surrounding scope.

## 9. `call`, `apply`, and `bind`

```javascript
function greet(message) {
  return `${message}, ${this.name}`;
}

greet.call(user, 'Hello');
greet.apply(user, ['Hello']);
const boundGreet = greet.bind(user);
```

- `call` invokes immediately with separate arguments.
- `apply` invokes immediately with an array of arguments.
- `bind` returns a new function.

## 10. Currying

Currying converts a multi-argument function into chained single-argument functions.

```javascript
const logger = level => message => {
  console.log(`[${level}] ${message}`);
};

const logError = logger('ERROR');
logError('Request failed');
```

Currying helps create reusable, preconfigured functions.

## 11. Rest parameters

```javascript
function sum(...numbers) {
  return numbers.reduce((total, number) => total + number, 0);
}
```

Rest collects multiple arguments into an array.

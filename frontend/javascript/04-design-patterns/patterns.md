# JavaScript Design Patterns

Patterns are reusable approaches to common design problems. Use them when they simplify the code; do not force them into every feature.

## 1. Module pattern

Groups related logic and exposes a small public API.

```javascript
let token = null;

export function setToken(value) {
  token = value;
}

export function getToken() {
  return token;
}
```

Use for API clients, authentication, utilities, and feature boundaries.

## 2. Singleton pattern

Provides one shared instance.

```javascript
const config = Object.freeze({
  apiBaseUrl: '/api'
});

export default config;
```

Use for configuration, logging, or a shared service. Avoid hidden global mutable state.

`Object.freeze` is shallow. Nested values require separate freezing when true immutability is needed.

## 3. Factory pattern

Creates objects without exposing creation details.

```javascript
function createNotification(type, message) {
  if (type === 'email') return new EmailNotification(message);
  if (type === 'sms') return new SmsNotification(message);
  throw new Error('Unsupported notification type');
}
```

Use when object creation varies by type or configuration.

## 4. Prototype pattern

Creates objects that share behavior through a prototype.

```javascript
const userPrototype = {
  canEdit() {
    return this.role === 'admin';
  }
};

const user = Object.create(userPrototype);
user.role = 'admin';
```

JavaScript classes also use prototypes internally.

## 5. Observer pattern

Notifies subscribers when state changes.

```javascript
class EventBus {
  listeners = new Map();

  subscribe(event, listener) {
    const listeners = this.listeners.get(event) || [];
    listeners.push(listener);
    this.listeners.set(event, listeners);
  }

  publish(event, data) {
    this.listeners.get(event)?.forEach(listener => listener(data));
  }
}
```

Use for events, state subscriptions, and notifications. Always unsubscribe during cleanup.

## 6. Mediator pattern

A mediator coordinates communication between components so they do not depend directly on each other.

```text
Component A ─┐
Component B ─┼→ Mediator → Coordinated action
Component C ─┘
```

Event buses, form coordinators, and application stores can act as mediators.

## 7. Command pattern

Wraps an action in an object.

```javascript
class UpdateNameCommand {
  constructor(user, newName) {
    this.user = user;
    this.newName = newName;
    this.previousName = user.name;
  }

  execute() {
    this.user.name = this.newName;
  }

  undo() {
    this.user.name = this.previousName;
  }
}
```

Use for undo/redo, queues, history, and deferred actions.

## 8. Facade pattern

Provides a simple interface over multiple complex services.

```javascript
async function placeOrder(order) {
  await inventory.reserve(order.items);
  const payment = await payments.charge(order.total);
  await shipping.create(order, payment);
}
```

The caller uses one method instead of coordinating every service.

## 9. Decorator pattern

Adds behavior without changing the original object or function.

```javascript
function withLogging(fn) {
  return async (...args) => {
    console.log('Starting');
    const result = await fn(...args);
    console.log('Finished');
    return result;
  };
}
```

Use for logging, caching, authorization, retries, and instrumentation.

## 10. Common React patterns

### Composition

Build complex UI by combining smaller components.

### Container and presentational components

- Container: data and business logic
- Presentational: UI rendering

### Custom hooks

Move reusable stateful logic into a hook.

```javascript
function useUsers() {
  const [users, setUsers] = useState([]);
  // Load and manage users.
  return users;
}
```

### Controlled components

React state controls form values.

### Context

Shares stable cross-cutting data such as theme or authenticated user. Avoid using one large context for frequently changing application state.

### Reducer

Uses actions and a reducer for predictable complex state transitions.

## 11. Choosing a pattern

| Problem | Useful pattern |
|---|---|
| Group related logic | Module |
| One shared service | Singleton |
| Vary object creation | Factory |
| Notify many consumers | Observer |
| Coordinate components | Mediator |
| Undo or queue actions | Command |
| Simplify complex services | Facade |
| Add behavior around logic | Decorator |
| Reuse stateful React logic | Custom hook |

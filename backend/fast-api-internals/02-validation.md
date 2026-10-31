# Validation with Pydantic

## Type hints vs Pydantic

```text
Type hint = says what type you expect
Pydantic  = checks the actual value
```

Python does not enforce a type hint by itself:

```python
def show_age(age: int):
    return age


show_age("hello")  # Python allows this.
```

Pydantic checks it:

```python
class User(BaseModel):
    age: int


User(age="hello")  # Validation error
```

FastAPI uses Pydantic to check request data before running your endpoint.

**Interview answer:** “Type hints describe the expected type. Pydantic checks the real value.”

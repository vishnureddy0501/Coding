# FastAPI Layers — Very Simple

Imagine ordering food from a restaurant.

```text
You
 ↓
Uvicorn   = waiter
 ↓
ASGI      = language/rules used by waiter and kitchen
 ↓
Starlette = kitchen setup
 ↓
FastAPI   = head chef
 ↓
Pydantic  = quality checker
 ↓
Your code = food recipe
```

## Uvicorn

Uvicorn receives requests from users and sends responses back.

It is the program that runs your FastAPI application.

```bash
uvicorn main:app
```

**Interview definition:** Uvicorn is an ASGI server that runs FastAPI.

## ASGI

Your Python code is written inside the FastAPI application:

```python
# main.py
from fastapi import FastAPI

app = FastAPI()


@app.get("/hello")
def hello():
    return {"message": "Hello"}
```

Uvicorn loads and runs this application:

```bash
uvicorn main:app
```

```text
main = main.py
app  = FastAPI object inside main.py
```

When a request comes in:

```text
1. Uvicorn receives the request.
2. Uvicorn gives it to your FastAPI app.
3. FastAPI runs your Python function.
4. FastAPI gives the response to Uvicorn.
5. Uvicorn sends it to the user.
```

ASGI is simply the agreed format Uvicorn and FastAPI use when passing the request and response.

Remember:

```text
Uvicorn = server that runs the app
FastAPI = application containing your Python code
ASGI    = rules they use to communicate
```

## Starlette

Starlette is a web toolbox used by FastAPI.

It gives FastAPI basic features such as:

- finding the correct URL;
- reading a request;
- sending a response;
- running middleware;
- handling WebSockets.

You normally write FastAPI code. FastAPI uses Starlette internally to do this basic web work.

```text
Your code uses FastAPI
FastAPI uses Starlette
```

Remember: **Starlette provides the basic web features that FastAPI needs.**

## FastAPI

**Interview definition:** FastAPI is a Python framework used to build APIs.

## Pydantic

Pydantic checks whether incoming and outgoing data has the correct shape and type.

```python
class User(BaseModel):
    name: str
    age: int
```

Here, `name` must be text and `age` must be a number.

**Interview definition:** Pydantic validates and converts data using Python type hints.

## One answer to remember

“Uvicorn runs the app. ASGI connects Uvicorn and FastAPI. Starlette provides web features. FastAPI handles the API. Pydantic checks the data.”

# 4. Docker for React

A React build produces static HTML, CSS, and JavaScript files.

Node.js builds the application. The small `serve` package serves the built files.

```dockerfile
# Build the React application
FROM node:22-alpine AS build

WORKDIR /app

COPY package.json package-lock.json ./
RUN npm ci

COPY . .
RUN npm run build

# Serve the built application
FROM node:22-alpine

WORKDIR /app

RUN npm install --global serve@14

COPY --from=build --chown=node:node /app/dist ./dist

USER node

EXPOSE 3000

CMD ["serve", "-s", "dist", "-l", "3000"]
```

## How it works

```text
React source code
      -> Node.js creates the production build
      -> serve returns the built files to the browser
```

- `npm ci`: installs the exact dependencies from `package-lock.json`.
- `npm run build`: creates the production files in `dist`.
- `serve -s`: serves the files and supports React Router page refreshes.
- `USER node`: runs the application without root access.

## Build and run

```bash
docker build -t my-frontend:1.0 .
docker run -d --name my-frontend -p 3000:3000 my-frontend:1.0
```

Open `http://localhost:3000`.

## Backend API

The React application runs in the user's browser, so configure it with a backend URL that the browser can reach:

```text
Local:      http://localhost:8000
Production: https://api.example.com
```

Frontend environment values are visible in the browser. Never place passwords or private API keys in them.
